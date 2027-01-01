# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Retain observed sample bounds without distributing individual repetitions."""

import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
import lzma
import math
from pathlib import Path
import re

WORKLOADS = ('exact', 'short', 'web')
KEYS = ('cpu_min_ns', 'cpu_max_ns', 'gib_min_per_second', 'gib_max_per_second')
ENCODING = 'min-max-v1'
CASE = re.compile(r'BmHash(?:64|128)(?:Throughput)?<(?P<name>[^>]+)>/(?P<kind>\w+:)?(?P<size>\d+)')


def pack(rows, centers):
    """Bounds relative to the published primary mean, rounded outward by 0.01%."""
    if len(rows) != len(centers):
        raise ValueError('observed bounds and means have different coordinates')
    output = bytearray()
    for column in range(4):
        previous = 0
        for row, center in zip(rows, centers):
            value = row[column] / center[column // 2]
            if not math.isfinite(value) or value <= 0:
                raise ValueError('invalid observed bound')
            rounded = (math.floor if column % 2 == 0 else math.ceil)(value * 10000)
            delta = rounded - previous
            previous = rounded
            integer = 2 * delta if delta >= 0 else -2 * delta - 1
            if integer > 2**52 - 1:
                raise ValueError('observed bound exceeds viewer range')
            while integer >= 128:
                output.append((integer & 127) | 128)
                integer >>= 7
            output.append(integer)
    return base64.b64encode(output).decode('ascii')


def unpack(encoded, count):
    raw = iter(base64.b64decode(encoded, validate=True))
    columns = []
    for _ in KEYS:
        column, previous = [], 0
        for _ in range(count):
            value, shift = 0, 0
            while True:
                try:
                    byte = next(raw)
                except StopIteration as error:
                    raise ValueError('truncated observed bounds') from error
                value += (byte & 127) << shift
                if value > 2**53 - 1 or shift > 49:
                    raise ValueError('observed bound exceeds viewer range')
                if not byte & 128:
                    break
                shift += 7
            previous += -(value + 1) // 2 if value & 1 else value // 2
            column.append(previous / 10000)
        columns.append(column)
    if next(raw, None) is not None:
        raise ValueError('unexpected trailing observed bounds')
    rows = list(zip(*columns))
    if any(not 0 < row[0] <= row[1] or not 0 < row[2] <= row[3] for row in rows):
        raise ValueError('invalid observed bound ordering')
    return rows


def capture_samples(provenance, directory):
    """Verify archived bytes and retain every recorded repetition."""
    expected = provenance.get('measurement_protocol', {}).get('repetitions', 9)
    cases = {}
    for archive in provenance['archives']:
        path = directory / archive['file']
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != archive['sha256']:
            raise ValueError('capture archive differs from provenance')
        document = json.loads(lzma.decompress(raw))
        for row in document['benchmarks']:
            if row.get('run_type') != 'iteration':
                continue
            case = CASE.fullmatch(row['run_name'])
            if case is None or row.get('error_occurred') or row['time_unit'] != 'ns':
                raise ValueError('invalid benchmark observation')
            key = (case['name'], case['kind'][:-1].lower() if case['kind'] else 'exact', int(case['size']))
            samples = cases.setdefault(key, {})
            repetition = row['repetition_index']
            values = (row['cpu_time'], row['bytes_per_second'] / 1024**3)
            if repetition in samples or not all(math.isfinite(v) and v > 0 for v in values):
                raise ValueError('duplicate or invalid repetition')
            samples[repetition] = values
    if not cases or any(set(samples) != set(range(expected)) for samples in cases.values()):
        raise ValueError('incomplete captured repetitions')
    return cases


def capture_ranges(provenance, directory):
    """Compute extrema only after verifying all archived repetitions."""
    cases = capture_samples(provenance, directory)
    return {key: (min(v[0] for v in values.values()), max(v[0] for v in values.values()),
                  min(v[1] for v in values.values()), max(v[1] for v in values.values()))
            for key, values in cases.items()}


def extract(bundle, evidence):
    """Use exact provenance identities; never infer ranges from published means."""
    candidates = {}
    for path in evidence.glob('*/captures/*.provenance.json'):
        candidates[hashlib.sha256(path.read_bytes()).hexdigest()] = path
    spec = importlib.util.spec_from_file_location('range_means', Path(__file__).parent.parent / 'hash_remeasure_20261231/sample_payload.py')
    means = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(means)
    result = {'format': 'mbo-hash-ranges-v1', 'profiles': {}, 'receipts': {}}
    for name, profile in bundle['catalog']['profiles'].items():
        identity = profile.get('capture_provenance_sha256')
        if not identity or identity not in candidates:
            continue
        path = candidates[identity]
        provenance = json.loads(path.read_bytes())
        observed = capture_ranges(provenance, path.parent)
        ranges = {}
        decoded = means.unpack_profile(profile)
        points = 0
        for algorithm in profile['algorithms']:
            coordinates = profile.get('point_sizes') or {
                workload: [p['bytes'] for p in profile['algorithms'][algorithm][workload]] for workload in WORKLOADS}
            rows = [observed[(algorithm, workload, size)]
                    for workload in WORKLOADS for size in coordinates[workload]]
            points += len(rows)
            centers = [(point["cpu_ns"], point["gib_per_second"]) for workload in WORKLOADS
                       for point in decoded["algorithms"][algorithm][workload]]
            ranges[algorithm] = pack(rows, centers)
        result['profiles'][name] = {'range_encoding': ENCODING, 'sample_ranges': ranges}
        result['receipts'][name] = {
            'capture_provenance_sha256': identity, 'archives': provenance['archives'],
            'repetitions': provenance.get('measurement_protocol', {}).get('repetitions', 9),
            'points': points, 'source': path.relative_to(evidence).as_posix(),
            'published_ranges_sha256': hashlib.sha256(json.dumps(ranges, sort_keys=True).encode()).hexdigest(),
        }
        print(name, points, 'points', flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, default=Path(__file__).with_name('measurements.json.gz'))
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('ranges.json.gz'))
    args = parser.parse_args()
    data = extract(json.loads(gzip.decompress(args.bundle.read_bytes())), args.evidence)
    with args.output.open('wb') as output:
        with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as stream:
            stream.write(json.dumps(data, sort_keys=True, separators=(',', ':')).encode())
    print(args.output, args.output.stat().st_size, 'bytes')
