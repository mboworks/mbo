# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Retain standard errors; the viewer calculates confidence intervals on demand."""

import argparse
import base64
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
ENCODING = 'standard-error-v1'
REPETITIONS = 11
SCALE = 1000000


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


ranges = module('statistics_ranges', ROOT / 'sample_ranges.py')
means = module('statistics_means', ROOT.parent / 'hash_remeasure_20261231/sample_payload.py')


def standard_error(samples):
    """Unbiased sample standard deviation divided by sqrt(repetition count)."""
    if len(samples) != REPETITIONS or any(not math.isfinite(value) or value <= 0 for value in samples):
        raise ValueError('standard errors require eleven valid repetitions')
    return statistics.stdev(samples) / math.sqrt(len(samples))


def pack(rows, centers):
    if len(rows) != len(centers):
        raise ValueError('standard errors and means have different coordinates')
    output = bytearray()
    for column in range(2):
        previous = 0
        for row, center in zip(rows, centers):
            value = row[column] / center[column]
            if not math.isfinite(value) or value < 0:
                raise ValueError('invalid standard error')
            rounded = math.ceil(value * SCALE)
            delta = rounded - previous
            previous = rounded
            integer = 2 * delta if delta >= 0 else -2 * delta - 1
            if integer > 2**52 - 1:
                raise ValueError('standard error exceeds viewer range')
            while integer >= 128:
                output.append((integer & 127) | 128)
                integer >>= 7
            output.append(integer)
    return base64.b64encode(output).decode('ascii')


def unpack(encoded, count):
    raw = iter(base64.b64decode(encoded, validate=True))
    columns = []
    for _ in range(2):
        column, previous = [], 0
        for _ in range(count):
            value, shift = 0, 0
            while True:
                try:
                    byte = next(raw)
                except StopIteration as error:
                    raise ValueError('truncated standard errors') from error
                value += (byte & 127) << shift
                if value > 2**53 - 1 or shift > 49:
                    raise ValueError('standard error exceeds viewer range')
                if not byte & 128:
                    break
                shift += 7
            previous += -(value + 1) // 2 if value & 1 else value // 2
            if previous < 0:
                raise ValueError('negative standard error')
            column.append(previous / SCALE)
        columns.append(column)
    if next(raw, None) is not None:
        raise ValueError('unexpected trailing standard errors')
    return list(zip(*columns))


def extract(bundle, observed, evidence):
    result = {'format': 'mbo-hash-statistics-v1', 'profiles': {}, 'receipts': {}}
    for name, original_receipt in observed['receipts'].items():
        profile = bundle['catalog']['profiles'][name]
        path = evidence / original_receipt['source']
        identity = hashlib.sha256(path.read_bytes()).hexdigest()
        if identity != original_receipt['capture_provenance_sha256'] or identity != profile['capture_provenance_sha256']:
            raise ValueError('statistics capture identity differs from measured profile')
        provenance = json.loads(path.read_bytes())
        if provenance['archives'] != original_receipt['archives'] or provenance['measurement_protocol']['repetitions'] != REPETITIONS:
            raise ValueError('statistics require the original eleven-repetition archives')
        samples = ranges.capture_samples(provenance, path.parent)
        decoded = means.unpack_profile(profile)
        encoded, points = {}, 0
        statistics_digest = hashlib.sha256()
        for algorithm, workloads in decoded['algorithms'].items():
            rows, centers = [], []
            for workload in ranges.WORKLOADS:
                for point in workloads[workload]:
                    values = samples[(algorithm, workload, point['bytes'])]
                    row = tuple(standard_error([values[index][column] for index in range(REPETITIONS)]) for column in range(2))
                    statistics_digest.update(json.dumps([algorithm, workload, point['bytes'], row], separators=(',', ':')).encode())
                    rows.append(row)
                    centers.append((point['cpu_ns'], point['gib_per_second']))
            encoded[algorithm] = pack(rows, centers)
            points += len(rows)
        metadata = {'method': 'student-t', 'repetitions': REPETITIONS,
                    'degrees_of_freedom': REPETITIONS - 1, 'mean': 'all', 'standard_error_relative_unit': 1 / SCALE}
        result['profiles'][name] = {'statistics_encoding': ENCODING, 'sample_statistics': encoded,
                                    'confidence_interval': metadata}
        result['receipts'][name] = {**original_receipt, 'statistics': metadata,
            'raw_standard_errors_sha256': statistics_digest.hexdigest(),
            'published_standard_errors_sha256': hashlib.sha256(json.dumps(encoded, sort_keys=True).encode()).hexdigest()}
        print(name, points, 'points', flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--evidence', type=Path, required=True)
    parser.add_argument('--bundle', type=Path, default=ROOT / 'measurements.json.gz')
    parser.add_argument('--ranges', type=Path, default=ROOT / 'ranges.json.gz')
    parser.add_argument('--output', type=Path, default=ROOT / 'statistics.json.gz')
    args = parser.parse_args()
    data = extract(json.loads(gzip.decompress(args.bundle.read_bytes())),
                   json.loads(gzip.decompress(args.ranges.read_bytes())), args.evidence)
    with args.output.open('wb') as output:
        with gzip.GzipFile(filename='', mode='wb', fileobj=output, mtime=0) as stream:
            stream.write(json.dumps(data, sort_keys=True, separators=(',', ':')).encode())
    print(args.output, args.output.stat().st_size, 'bytes', flush=True)
