# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Compare equal-precision viewer payloads with SQLite and cached zstd.

Run outside hash timing intervals. Databases and compressed payloads stay in the
explicit private output directory; the retained report records sizes and inputs.
This does not add a browser runtime or change the published viewer format.
"""

import argparse
import base64
import copy
import ctypes
import ctypes.util
import gzip
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sqlite3
import struct
import time

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('format_target_report', ROOT / 'generate_report.py')
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)

CPU_KEYS = ('cpu_best3_ns', 'cpu_best5_ns', 'cpu_ns', 'cpu_best9_ns', 'mean_cpu_ns')
RATE_KEYS = ('gib_best3_per_second', 'gib_best5_per_second', 'gib_per_second',
             'gib_best9_per_second', 'mean_gib_per_second')


class Zstd:
    def __init__(self, path):
        self.library = ctypes.CDLL(path)
        self.library.ZSTD_compressBound.argtypes = [ctypes.c_size_t]
        self.library.ZSTD_compressBound.restype = ctypes.c_size_t
        self.library.ZSTD_compress.argtypes = [ctypes.c_void_p, ctypes.c_size_t,
            ctypes.c_void_p, ctypes.c_size_t, ctypes.c_int]
        self.library.ZSTD_compress.restype = ctypes.c_size_t
        self.library.ZSTD_decompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
        self.library.ZSTD_decompress.restype = ctypes.c_size_t
        self.library.ZSTD_isError.argtypes = [ctypes.c_size_t]
        self.library.ZSTD_isError.restype = ctypes.c_uint
        self.library.ZSTD_getErrorName.argtypes = [ctypes.c_size_t]
        self.library.ZSTD_getErrorName.restype = ctypes.c_char_p
        self.library.ZSTD_versionString.restype = ctypes.c_char_p

    def compress(self, raw, level):
        output = ctypes.create_string_buffer(self.library.ZSTD_compressBound(len(raw)))
        size = self.library.ZSTD_compress(output, len(output), raw, len(raw), level)
        self.check(size)
        return output.raw[:size]

    def decompress(self, packed, expected):
        output = ctypes.create_string_buffer(expected)
        size = self.library.ZSTD_decompress(output, expected, packed, len(packed))
        self.check(size)
        if size != expected:
            raise ValueError('incorrect decompressed size')
        return output.raw[:size]

    def check(self, code):
        if self.library.ZSTD_isError(code):
            raise ValueError(self.library.ZSTD_getErrorName(code).decode())


def clean_payload(profiles):
    data = copy.deepcopy(report.viewer_data(profiles))
    for profile in data['profiles'].values():
        profile.pop('context', None)
        profile.pop('binary_sha256', None)
    return data


def quantized(point):
    cpu_exp = max(0, math.floor(math.log10(point['mean_cpu_ns'])))
    rate_exp = max(0, math.floor(math.log10(point['gib_best3_per_second'])))
    return (cpu_exp, rate_exp,
        *(round(point[key] * 10000 / 10**cpu_exp) for key in CPU_KEYS),
        *(round(point[key] * 10000 / 10**rate_exp) for key in RATE_KEYS))


def database(profiles, payload, path):
    if path.exists():
        raise ValueError('refusing to overwrite the comparison database')
    connection = sqlite3.connect(path)
    connection.executescript('''
        PRAGMA page_size = 4096;
        PRAGMA journal_mode = OFF;
        PRAGMA synchronous = OFF;
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
        CREATE TABLE profiles (id INTEGER PRIMARY KEY, name TEXT NOT NULL, metadata TEXT NOT NULL);
        CREATE TABLE algorithms (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE points (
            profile INTEGER NOT NULL, algorithm INTEGER NOT NULL, workload INTEGER NOT NULL, bytes INTEGER NOT NULL,
            cpu_exp INTEGER NOT NULL, rate_exp INTEGER NOT NULL,
            cpu3 INTEGER NOT NULL, cpu5 INTEGER NOT NULL, cpu7 INTEGER NOT NULL, cpu9 INTEGER NOT NULL, cpu11 INTEGER NOT NULL,
            rate3 INTEGER NOT NULL, rate5 INTEGER NOT NULL, rate7 INTEGER NOT NULL, rate9 INTEGER NOT NULL, rate11 INTEGER NOT NULL,
            PRIMARY KEY (profile, algorithm, workload, bytes)
        ) WITHOUT ROWID;
    ''')
    metadata = {key: value for key, value in payload.items() if key != 'profiles'}
    connection.execute('INSERT INTO metadata VALUES (?, ?)', ('viewer', json.dumps(metadata, sort_keys=True, separators=(',', ':'))))
    algorithms = sorted(payload['algorithms'])
    connection.executemany('INSERT INTO algorithms VALUES (?, ?)', enumerate(algorithms))
    rows = []
    for profile_id, (name, profile) in enumerate(sorted(profiles.items())):
        meta = {key: value for key, value in payload['profiles'][name].items()
                if key not in ('algorithms', 'sample_encoding', 'point_sizes', 'rate_predictors')}
        connection.execute('INSERT INTO profiles VALUES (?, ?, ?)',
            (profile_id, name, json.dumps(meta, sort_keys=True, separators=(',', ':'))))
        for algorithm_id, algorithm in enumerate(algorithms):
            for workload_id, workload in enumerate(('exact', 'short', 'web')):
                for point in profile['algorithms'][algorithm][workload]:
                    rows.append((profile_id, algorithm_id, workload_id, point['bytes'], *quantized(point)))
    connection.executemany('INSERT INTO points VALUES (' + ','.join('?' for _ in range(16)) + ')', rows)
    connection.commit()
    connection.execute('VACUUM')
    actual = connection.execute('SELECT * FROM points ORDER BY profile, algorithm, workload, bytes').fetchall()
    if actual != sorted(rows):
        raise ValueError('SQLite round trip changed a sample mean')
    connection.close()
    return len(rows)


def packed_database(payload, path):
    """Isolate SQLite container overhead using the existing numeric encoding."""
    if path.exists():
        raise ValueError('refusing to overwrite the packed comparison database')
    connection = sqlite3.connect(path)
    connection.executescript('''
        PRAGMA page_size = 4096;
        PRAGMA journal_mode = OFF;
        PRAGMA synchronous = OFF;
        CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL) WITHOUT ROWID;
        CREATE TABLE profiles (id INTEGER PRIMARY KEY, name TEXT NOT NULL, metadata TEXT NOT NULL);
        CREATE TABLE algorithms (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
        CREATE TABLE series (
            profile INTEGER NOT NULL, algorithm INTEGER NOT NULL, payload BLOB NOT NULL,
            PRIMARY KEY (profile, algorithm)
        ) WITHOUT ROWID;
    ''')
    metadata = {key: value for key, value in payload.items() if key != 'profiles'}
    connection.execute('INSERT INTO metadata VALUES (?, ?)',
        ('viewer', json.dumps(metadata, sort_keys=True, separators=(',', ':'))))
    algorithms = sorted(payload['algorithms'])
    connection.executemany('INSERT INTO algorithms VALUES (?, ?)', enumerate(algorithms))
    rows = []
    for profile_id, (name, profile) in enumerate(sorted(payload['profiles'].items())):
        metadata = {key: value for key, value in profile.items() if key != 'algorithms'}
        connection.execute('INSERT INTO profiles VALUES (?, ?, ?)',
            (profile_id, name, json.dumps(metadata, sort_keys=True, separators=(',', ':'))))
        for algorithm_id, algorithm in enumerate(algorithms):
            rows.append((profile_id, algorithm_id, base64.b64decode(profile['algorithms'][algorithm])))
    connection.executemany('INSERT INTO series VALUES (?, ?, ?)', rows)
    connection.commit()
    connection.execute('VACUUM')
    if connection.execute('SELECT * FROM series ORDER BY profile, algorithm').fetchall() != rows:
        raise ValueError('SQLite packed-series round trip changed encoded values')
    connection.close()
    return len(rows)


def binary_columns(payload):
    """Isolate base64 removal without adding a database container."""
    metadata = copy.deepcopy(payload)
    for profile in metadata['profiles'].values():
        profile.pop('algorithms')
    text = json.dumps(metadata, sort_keys=True, separators=(',', ':')).encode()
    magic = b'MBO-COLUMNS-1\0'
    encoded = bytearray(magic + struct.pack('<I', len(text)) + text)
    for name, profile in sorted(payload['profiles'].items()):
        for algorithm in payload['algorithms']:
            blob = base64.b64decode(profile['algorithms'][algorithm])
            encoded.extend(struct.pack('<I', len(blob)))
            encoded.extend(blob)
    raw = bytes(encoded)
    position = len(magic)

    def read_record():
        nonlocal position
        size = struct.unpack_from('<I', raw, position)[0]
        position += 4
        result = raw[position:position + size]
        if len(result) != size:
            raise ValueError('truncated binary column record')
        position += size
        return result

    decoded = json.loads(read_record())
    for name, profile in sorted(decoded['profiles'].items()):
        profile['algorithms'] = {algorithm: base64.b64encode(read_record()).decode()
                                 for algorithm in decoded['algorithms']}
    if decoded != payload or position != len(raw):
        raise ValueError('binary column round trip changed the payload')
    return raw


def generate(output, library):
    output.mkdir(parents=True, exist_ok=True)
    profiles = report.load_profiles()
    payload = clean_payload(profiles)
    column_bytes = json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()
    database_file = output / 'measurements.sqlite'
    rows = database(profiles, payload, database_file)
    database_bytes = database_file.read_bytes()
    series_file = output / 'packed-series.sqlite'
    series = packed_database(payload, series_file)
    zstd = Zstd(library)
    records = []
    for name, raw in (('columns', column_bytes), ('binary-columns', binary_columns(payload)),
                      ('sqlite-points', database_bytes),
                      ('sqlite-series', series_file.read_bytes())):
        records.append({'format': name + ' / uncompressed', 'bytes': len(raw)})
        packed = io.BytesIO()
        with gzip.GzipFile(filename='', mode='wb', fileobj=packed, mtime=0) as stream:
            stream.write(raw)
        blob = packed.getvalue()
        if gzip.decompress(blob) != raw:
            raise ValueError('gzip round trip changed the payload')
        records.append({'format': name + ' / gzip', 'bytes': len(blob)})
        (output / (name + '.gz')).write_bytes(blob)
        for level in (3, 9, 19):
            start = time.perf_counter()
            blob = zstd.compress(raw, level)
            seconds = time.perf_counter() - start
            if zstd.decompress(blob, len(raw)) != raw:
                raise ValueError('zstd round trip changed the payload')
            records.append({'format': name + ' / zstd ' + str(level), 'bytes': len(blob), 'compression_seconds': seconds})
            (output / (name + f'-{level}.zst')).write_bytes(blob)
    record = {'profiles': len(profiles), 'algorithms': len(payload['algorithms']), 'points': rows,
        'means_per_point': 10, 'packed_series': series, 'precision': 'same quantized values as the viewer',
        'input_sha256': hashlib.sha256(column_bytes).hexdigest(), 'sqlite_version': sqlite3.sqlite_version,
        'zstd_version': zstd.library.ZSTD_versionString().decode(), 'zstd_library': library,
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'results': records}
    (output / 'format-sizes.json').write_text(json.dumps(record, indent=2) + '\n')
    baseline = next(row['bytes'] for row in records if row['format'] == 'columns / gzip')
    text = ['# Viewer data-format size comparison', '',
        '[Machine-readable results](format-sizes.json)', '',
        f"{len(profiles)} profiles, {len(payload['algorithms'])} algorithms, {rows:,} points and ten selectable means per point. "
        'Every format preserves the same quantized means. Raw observations remain in the separate measurement archives. '
        'Sizes below cover the data payload; HTML/JavaScript, a SQLite WASM runtime, a zstd decoder and base64 embedding overhead are excluded.', '',
        'Viewer storage remains packed columns with gzip. SQLite and binary-column containers are '
        'size-comparison controls. The viewer uses the browser\'s native gzip decompression and '
        'retains its standalone offline operation.', '',
        report.support.table(['Format', 'Data bytes', 'Relative to current gzip columns'], [[
            row['format'], f"{row['bytes']:,}", f"{100 * row['bytes'] / baseline:.1f}%"] for row in records]), '',
        'The SQLite point-row comparison uses integer mantissas, shared CPU/rate exponents, normalized algorithm/profile '
        'identifiers and a `WITHOUT ROWID` table ordered by profile, algorithm, workload and length. '
        'It receives the same display precision as the compact columns; it is not a larger full-precision control. '
        'SQLite retrieval and gzip/zstd decompression are checked byte-for-byte or value-for-value.', '',
        'The packed-series SQLite comparison stores the current delta/varint byte streams as BLOBs, '
        'removing their base64 wrapper while retaining the same metadata and numeric decoder. '
        'It supports selecting a profile or algorithm through SQL; individual measurement values remain encoded '
        'inside each BLOB. This distinguishes database-container overhead from the effect of numeric encoding.', '',
        'The binary-columns control removes base64 without SQLite. It stores the same JSON metadata '
        'and raw varint streams with a fixed signature and little-endian 32-bit record lengths. '
        'Profile and algorithm order come from the metadata. Its complete reconstructed payload is '
        'checked against the column payload before compression. This isolates the effect of removing '
        'base64 from any database-container effect; it is a size experiment, not a new viewer format.', '',
        'Whole-file compression requires decompression before a browser SQLite runtime can query these rows. '
        'This experiment measures storage, not browser startup, memory or query speed. '
        'The comparison databases and compressed files stay outside the repository.', '',
        f"SQLite {sqlite3.sqlite_version}; zstd {record['zstd_version']}. Input SHA-256: `{record['input_sha256']}`.", '',
        'Reproduce outside hash timing intervals with `python3 mbo/hash/measurements/hash_targets_20261231/compare_formats.py '
        '--output /tmp/mbo-format-comparison --zstd-library /path/to/libzstd`.', '']
    (output / 'DATA_FORMATS.md').write_text('\n'.join(text))
    print(json.dumps(record, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--zstd-library', default=ctypes.util.find_library('zstd'))
    args = parser.parse_args()
    if not args.zstd_library:
        parser.error('a cached libzstd is required; no dependency is downloaded')
    generate(args.output.resolve(), args.zstd_library)
