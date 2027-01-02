# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Validate dense captures and retain every selectable mean without loading all raw rows."""

import argparse
import hashlib
import json
import lzma
import math
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
CASE = re.compile(r'BmHash(?P<bits>64|128)(?:Throughput)?<(?P<name>[^>]+)>/(?P<kind>\w+:)?(?P<size>\d+)')
PROFILE = re.compile(r'(?P<phase>dense|confirmation|repeat)-(?P<machine>macos|linux-gcc|linux-clang)-'
                     r'(?P<target>apple-m[15]|x86-64-v[1-4])-(?P<optimization>o[23])')
MACHINES = {'macos': 'M5 Pro / Clang 23.1.5', 'linux-clang': 'Zen5 / Clang 23.1.7',
            'linux-gcc': 'Zen5 / GCC 15.2'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def statistics_for(values, kept=7):
    times = [row[0] for row in values]
    rates = [row[1] for row in values]
    times_sorted, rates_sorted = sorted(times), sorted(rates, reverse=True)
    mean = statistics.fmean(times)
    variance = math.fsum((value - mean) ** 2 for value in times) / (len(times) - 1)
    result = {
        'cpu_ns': round(statistics.fmean(times_sorted[:kept]), 9),
        'gib_per_second': round(statistics.fmean(rates_sorted[:kept]) / 1024 ** 3, 9),
        'mean_cpu_ns': round(mean, 9), 'median_cpu_ns': round(statistics.median(times), 9),
        'mean_gib_per_second': round(statistics.fmean(rates) / 1024 ** 3, 9),
        'median_gib_per_second': round(statistics.median(rates) / 1024 ** 3, 9),
        'cpu_cv': round(math.sqrt(variance) / mean, 9),
    }
    for count in (3, 5, 7, 9):
        result['cpu_best' + str(count) + '_ns'] = round(statistics.fmean(times_sorted[:count]), 9)
        result['gib_best' + str(count) + '_per_second'] = round(statistics.fmean(rates_sorted[:count]) / 1024 ** 3, 9)
    return result


def load_capture(captures, name):
    match = PROFILE.fullmatch(name)
    if match is None:
        raise ValueError('unknown capture profile: ' + name)
    phase, machine, target, optimization = match['phase'], match['machine'], match['target'], match['optimization'].upper()
    manifest = json.loads((ROOT / (phase + '_benchmark.manifest.json')).read_text())
    path = captures / (name + '.provenance.json')
    provenance = json.loads(path.read_text())
    if not provenance.get('completed'):
        raise ValueError('capture is incomplete: ' + name)
    command = provenance['compile_command']
    expected_target = '-mcpu=' + target if target.startswith('apple-') else '-march=' + ('x86-64' if target == 'x86-64-v1' else target)
    if [arg for arg in command if arg.startswith(('-mcpu=', '-march='))] != [expected_target]:
        raise ValueError('incorrect compiler target')
    if [arg for arg in command if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz', '-Ofast')] != ['-' + optimization]:
        raise ValueError('incorrect optimization')
    if any(arg in command for arg in ('-flto', '-Ofast', '-ffast-math')):
        raise ValueError('unmatched compilation policy')
    minimum = '0.001s' if phase == 'dense' else '0.005s'
    if '--benchmark_min_time=' + minimum not in provenance['benchmark_command']:
        raise ValueError('unexpected minimum sample time')
    policy = provenance['measurement_protocol']
    if (policy['repetitions'], policy['kept']) != (11, 7):
        raise ValueError('unexpected sample policy')
    with lzma.open(captures / provenance['source_archive'], 'rt') as stream:
        sources = json.load(stream)
    if {key: hashlib.sha256(value.encode()).hexdigest() for key, value in sources.items()} != provenance['sources']:
        raise ValueError('source archive differs from provenance')
    for relative, text in sources.items():
        if relative.endswith(('.h', '.cc', '.cc.in')) and (REPO / relative).read_text() != text:
            raise ValueError('measured C++ source changed: ' + relative)
    samples, context = {}, None
    for archive in provenance['archives']:
        path = captures / archive['file']
        if sha(path) != archive['sha256']:
            raise ValueError('raw archive checksum differs')
        with lzma.open(path, 'rt') as stream:
            part = json.load(stream)
        if context is not None and context != part['context']:
            raise ValueError('raw archive contexts differ')
        context = part['context']
        for row in part['benchmarks']:
            if row.get('run_type') != 'iteration':
                continue
            case = CASE.fullmatch(row['run_name'])
            if case is None or row.get('error_occurred') or row['time_unit'] != 'ns':
                raise ValueError('invalid benchmark observation')
            algorithm = case['name']
            if algorithm not in manifest['bits'] or int(case['bits']) != manifest['bits'][algorithm]:
                raise ValueError('algorithm or output width differs from manifest')
            values = (row['cpu_time'], row['bytes_per_second'])
            if not all(math.isfinite(value) and value > 0 for value in values):
                raise ValueError('invalid CPU time or byte rate')
            key = (algorithm, case['kind'][:-1].lower() if case['kind'] else 'exact', int(case['size']))
            case_samples = samples.setdefault(key, {})
            repetition = row['repetition_index']
            if repetition in case_samples:
                raise ValueError('duplicate repetition')
            case_samples[repetition] = values
    if len(samples) != manifest['cases']:
        raise ValueError('capture omits benchmark cases')
    algorithms = {name: {'exact': [], 'short': [], 'web': []} for name in manifest['algorithms']}
    for (algorithm, workload, size), values in samples.items():
        if sorted(values) != list(range(11)):
            raise ValueError('case does not contain eleven repetitions')
        algorithms[algorithm][workload].append({'bytes': size, **statistics_for(list(values.values()))})
    for workloads in algorithms.values():
        for workload, points in workloads.items():
            points.sort(key=lambda point: point['bytes'])
            if workload == 'exact':
                if [point['bytes'] for point in points] != manifest['exact_sizes']:
                    raise ValueError('exact-length matrix differs from manifest')
            elif len(points) != 9:
                raise ValueError('mixed workload matrix differs')
    first = next(iter(algorithms.values()))
    if any([point['bytes'] for point in workloads[kind]] != [point['bytes'] for point in first[kind]]
           for workloads in algorithms.values() for kind in ('short', 'web')):
        raise ValueError('mixed workloads differ between algorithms')
    if context.get('library_version') != '1.10.0' or context.get('library_build_type') != 'release':
        raise ValueError('incorrect benchmark library')
    representative = 'apple-m5' if machine == 'macos' else 'x86-64-v4'
    return {'label': MACHINES[machine] + ' / ' + target + ' / -' + optimization + ' / ' + phase,
        'revision': provenance['base_revision'], 'measured': provenance['started'],
        'binary_sha256': provenance['binary_sha256'], 'context': context,
        'aggregation': policy, 'architecture': target, 'optimization': optimization,
        'profile_family': 'dense-' + machine + '-' + representative + '-o2',
        'selector_label': MACHINES[machine], 'measurement_set': phase,
        'minimum_sample_seconds': float(minimum[:-1]), 'maximum_bytes': 1048576,
        'capture_provenance_sha256': sha(captures / (name + '.provenance.json')),
        'algorithms': algorithms}


def write_profile(destination, name, profile):
    destination.mkdir(parents=True, exist_ok=True)
    common = {key: value for key, value in profile.items() if key != 'algorithms'}
    records = []

    def write(algorithms):
        raw = json.dumps({**common, 'algorithms': dict(algorithms)}, sort_keys=True, separators=(',', ':')).encode()
        packed = lzma.compress(raw)
        if len(packed) >= 450 * 1024:
            if len(algorithms) < 2:
                raise ValueError('single summary algorithm exceeds artifact limit')
            middle = len(algorithms) // 2
            write(algorithms[:middle])
            write(algorithms[middle:])
            return
        filename = name + f'.summary{len(records):02}.json.xz'
        (destination / filename).write_bytes(packed)
        records.append({'file': filename, 'sha256': hashlib.sha256(packed).hexdigest()})

    items = list(profile['algorithms'].items())
    for offset in range(0, len(items), 12):
        write(items[offset:offset + 12])
    return records


def read_profile(directory, records):
    common, algorithms = {}, {}
    for record in records:
        path = directory / record['file']
        if sha(path) != record['sha256']:
            raise ValueError('summary checksum differs')
        with lzma.open(path, 'rt') as stream:
            part = json.load(stream)
        current = {key: value for key, value in part.items() if key != 'algorithms'}
        if common and current != common:
            raise ValueError('summary headers differ')
        common = current
        if algorithms.keys() & part['algorithms'].keys():
            raise ValueError('duplicate summary algorithm')
        algorithms.update(part['algorithms'])
    return {**common, 'algorithms': algorithms}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=ROOT / 'summaries')
    parser.add_argument('--profiles', help='comma-separated completed profiles; default all completed captures')
    args = parser.parse_args()
    index_path = args.output / 'index.json'
    index = json.loads(index_path.read_text()) if index_path.exists() else {}
    names = args.profiles.split(',') if args.profiles else [path.name.removesuffix('.provenance.json')
        for path in sorted(args.captures.glob('*.provenance.json')) if json.loads(path.read_text()).get('completed')]
    for name in names:
        if name in index:
            continue
        print('Summarizing ' + name, flush=True)
        profile = load_capture(args.captures, name)
        index[name] = write_profile(args.output, name, profile)
        index_path.write_text(json.dumps(index, indent=2, sort_keys=True) + '\n')
