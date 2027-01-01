# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Retain finished host evidence and complete logs in bounded compressed files."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
LIMIT = 450 * 1024


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and sha(source) != sha(destination):
        raise ValueError('refusing to replace retained evidence: ' + str(destination))
    shutil.copyfile(source, destination)


def archive_log(source, destination, name):
    records, pending = [], b''
    compressor = lzma.LZMACompressor()
    raw_digest, packed_digest = hashlib.sha256(), hashlib.sha256()
    raw_size, packed_size = 0, 0
    before = source.stat()

    def write_part(payload):
        nonlocal packed_size
        filename = name + f'.xz.part{len(records):03}'
        path = destination / filename
        digest = hashlib.sha256(payload).hexdigest()
        if path.exists() and sha(path) != digest:
            raise ValueError('refusing to replace a retained log: ' + str(path))
        path.write_bytes(payload)
        records.append({'file': filename, 'sha256': digest, 'bytes': len(payload)})
        packed_digest.update(payload)
        packed_size += len(payload)

    with source.open('rb') as stream:
        while block := stream.read(256 * 1024):
            raw_digest.update(block)
            raw_size += len(block)
            pending += compressor.compress(block)
            while len(pending) >= LIMIT:
                write_part(pending[:LIMIT])
                pending = pending[LIMIT:]
    pending += compressor.flush()
    while pending:
        write_part(pending[:LIMIT])
        pending = pending[LIMIT:]
    after = source.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError('source log changed during retention: ' + str(source))
    decoder, restored = lzma.LZMADecompressor(), hashlib.sha256()
    for record in records:
        restored.update(decoder.decompress((destination / record['file']).read_bytes()))
    if not decoder.eof or restored.digest() != raw_digest.digest():
        raise ValueError('retained log failed round-trip verification')
    return {'parts': records, 'sha256': raw_digest.hexdigest(), 'bytes': raw_size,
        'compressed_sha256': packed_digest.hexdigest(), 'compressed_bytes': packed_size,
        'encoding': 'Concatenate parts in order, then decompress the single XZ stream'}


def retain(source, destination, machine):
    for suffix in ('complete.json', 'confirmations-complete.json'):
        marker = source / (machine + '-' + suffix)
        if not marker.exists() or json.loads(marker.read_text()).get('complete') is not True:
            raise ValueError('host timings are not finished: ' + machine + '-' + suffix)
    for directory in ('captures', 'codegen'):
        for path in sorted((source / directory).iterdir()):
            if path.suffix == '.log' or path.suffix == '.json' and not (
                    directory == 'codegen' or path.name.endswith('.provenance.json')):
                continue
            stage(path, destination / directory / path.name)
    for pattern in ('verify-*.json', 'build-*.json', machine + '-*.json'):
        for path in source.glob(pattern):
            stage(path, destination / 'proofs' / path.name)
    runners = destination / 'runners'
    runners.mkdir(parents=True, exist_ok=True)
    logs = {}
    patterns = ('*campaign.log', '*confirmations.log', 'capture-*.runner.log',
        'verify-*.runner.log', 'build-*.runner.log', 'codegen-*.log')
    measurement_logs = {path for pattern in patterns for path in source.glob(pattern)}
    measurement_logs.update((source / 'captures').glob('*.log'))
    for path in sorted(measurement_logs):
        relative = str(path.relative_to(source))
        name = machine + '-' + relative.replace('/', '-')
        logs[relative] = archive_log(path, runners, name)
    index = runners / (machine + '-logs.json')
    text = json.dumps(logs, indent=2, sort_keys=True) + '\n'
    if index.exists() and index.read_text() != text:
        raise ValueError('refusing to change retained log manifest')
    index.write_text(text)
    print(json.dumps({'machine': machine, 'logs': len(logs),
        'raw_bytes': sum(record['bytes'] for record in logs.values()),
        'compressed_bytes': sum(record['compressed_bytes'] for record in logs.values())}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT)
    parser.add_argument('--machine', choices=('macos', 'linux'), required=True)
    args = parser.parse_args()
    retain(args.source.resolve(), args.output.resolve(), args.machine)
