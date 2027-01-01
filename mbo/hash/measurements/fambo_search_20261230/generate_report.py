# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate candidate analysis and the subsequent cross-algorithm comparison."""

import argparse
import csv
import hashlib
import importlib.util
import io
import json
import lzma
import math
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent
SPEC = importlib.util.spec_from_file_location('hash_report', MEASUREMENTS / 'hash_benchmark_report.py')
REPORT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REPORT)
CANDIDATES = ('fambo_next6', 'fambo_next7', 'fambo_next7_add', 'fambo_next7_scale')
MBO_ALGORITHMS = ('fambo', 'fambo_inline', 'tembo4_inline', 'tembo5_inline', 'tembo7_inline', *CANDIDATES)
ALGORITHMS = (*MBO_ALGORITHMS, 'rapidhash', 'rapid_inline')
BASELINE = 'rapid_inline'
PROFILES = {
    'macos-generic': 'M5 Pro / Clang 23.1.5 / generic',
    'macos-m5': 'M5 Pro / Clang 23.1.5 / apple-m5',
    'macos-runtime': 'M5 Pro / Clang 23.1.5 / runtime seed',
    'linux-gcc-generic': 'Zen5 / GCC 15.2 / generic',
    'linux-gcc-zen5': 'Zen5 / GCC 15.2 / znver5',
    'linux-gcc-runtime': 'Zen5 / GCC 15.2 / runtime seed',
    'linux-clang-generic': 'Zen5 / Clang 23.1.7 / generic',
    'linux-clang-zen5': 'Zen5 / Clang 23.1.7 / znver5',
    'linux-clang-runtime': 'Zen5 / Clang 23.1.7 / runtime seed',
}
PATTERN = re.compile(r'BmHash(?P<bits>64|128)(?P<mixed>Throughput)?<(?P<name>[^>]+)>/(?P<kind>\w+:)?(?P<size>\d+)')
RANGES = ((1, 16), (17, 32), (33, 64), (65, 128), (129, 256), (257, 512), (513, 1024), (1025, 4096))
COLORS = ('#245bd6', '#bf3e33', '#14806b', '#bd7800', '#7e4ec4', '#00879c', '#b83a81', '#516079', '#111827')


def load_profile(captures, name, algorithms=None, label=None, exact_count=64):
    algorithms = tuple(algorithms or ALGORITHMS)
    prefix = captures / name
    provenance = json.loads(prefix.with_suffix('.provenance.json').read_text())
    protocol = provenance.get('measurement_protocol')
    repetitions = protocol['repetitions'] if protocol else 9
    kept = protocol['kept'] if protocol else 3
    if not isinstance(repetitions, int) or not isinstance(kept, int) or not 1 <= kept <= repetitions:
        raise ValueError('invalid recorded sample policy')
    archives = provenance.get('archives') or [{'file': prefix.with_suffix('.json.xz').name}]
    raw = None
    for archive in archives:
        path = captures / archive['file']
        if archive.get('sha256') and hashlib.sha256(path.read_bytes()).hexdigest() != archive['sha256']:
            raise ValueError('raw capture archive changed')
        with lzma.open(path, 'rt') as stream:
            part = json.load(stream)
        if raw is None:
            raw = part
        else:
            if raw['context'] != part['context']:
                raise ValueError('incompatible capture chunks')
            raw['benchmarks'].extend(part['benchmarks'])
    with lzma.open(prefix.with_suffix('.sources.json.xz'), 'rt') as stream:
        sources = json.load(stream)
    if provenance['sources'] != {key: hashlib.sha256(value.encode()).hexdigest() for key, value in sources.items()}:
        raise ValueError(f'{name}: source archive does not match capture hashes')
    samples = {}
    for row in raw['benchmarks']:
        if row.get('run_type') != 'iteration':
            continue
        match = PATTERN.fullmatch(row['run_name'])
        if match is None or row.get('error_occurred') or row['time_unit'] != 'ns':
            raise ValueError(f'{name}: invalid observation')
        if match['name'] not in algorithms or not all(
                math.isfinite(row[key]) and row[key] > 0 for key in ('cpu_time', 'bytes_per_second')):
            raise ValueError(f'{name}: invalid algorithm or timing')
        key = (match['name'], match['kind'][:-1].lower() if match['kind'] else 'exact', int(match['size']))
        case = samples.setdefault(key, {})
        if row['repetition_index'] in case:
            raise ValueError('duplicate repetition')
        case[row['repetition_index']] = (row['cpu_time'], row['bytes_per_second'])
    algorithms = {algorithm: {'exact': [], 'short': [], 'web': []} for algorithm in algorithms}
    for (algorithm, workload, size), values in samples.items():
        if sorted(values) != list(range(repetitions)):
            description = str(repetitions) if protocol else 'nine'
            raise ValueError(f'expected {description} complete repetitions')
        times = [value[0] for value in values.values()]
        speeds = [value[1] for value in values.values()]
        # Centered, compensated variance avoids exact rational accumulation
        # while preserving the report's nine-decimal precision.
        mean = statistics.fmean(times)
        variance = math.fsum((value - mean)**2 for value in times) / (len(times) - 1) if len(times) > 1 else 0
        algorithms[algorithm][workload].append({
            'bytes': size, 'cpu_ns': round(statistics.fmean(sorted(times)[:kept]), 9),
            'gib_per_second': round(statistics.fmean(sorted(speeds, reverse=True)[:kept]) / 1024**3, 9),
            'median_cpu_ns': round(statistics.median(times), 9), 'cpu_cv': round(math.sqrt(variance) / mean, 9),
        })
        if protocol:
            algorithms[algorithm][workload][-1].update({
                'mean_cpu_ns': round(mean, 9),
                'median_gib_per_second': round(statistics.median(speeds) / 1024**3, 9),
                'mean_gib_per_second': round(statistics.fmean(speeds) / 1024**3, 9),
            })
            for count in (3, 5, 7, 9):
                if count <= repetitions:
                    algorithms[algorithm][workload][-1].update({
                        f'cpu_best{count}_ns': round(statistics.fmean(sorted(times)[:count]), 9),
                        f'gib_best{count}_per_second': round(statistics.fmean(sorted(speeds, reverse=True)[:count]) / 1024**3, 9),
                    })
    for algorithm, workloads in algorithms.items():
        for workload, expected in (('exact', exact_count), ('short', 9), ('web', 9)):
            workloads[workload].sort(key=lambda point: point['bytes'])
            if len(workloads[workload]) != expected:
                raise ValueError(f'{name}/{algorithm}/{workload}: incomplete matrix')
    profile = {'label': label or PROFILES[name], 'revision': provenance['base_revision'], 'measured': provenance['started'],
               'binary_sha256': provenance['binary_sha256'], 'context': raw['context'], 'algorithms': algorithms}
    if protocol:
        profile['aggregation'] = protocol
    return profile


def evidence_text(path):
    if path.exists():
        return path.read_text()
    with lzma.open(str(path) + '.xz', 'rt') as stream:
        return stream.read()


def quality(directory):
    result = {}
    entries = json.loads((directory / 'full-results.json').read_text())
    verification = json.loads((directory / 'verification.json').read_text())
    for entry in entries:
        text = evidence_text(directory / entry['log'])
        match = re.search(r'Overall result: (\w+)\s+\(\s*(\d+) / (\d+) passed\)', text)
        if entry['returncode'] != 0 or not match or match.groups() != ('pass', '188', '188'):
            raise ValueError(f"candidate is not qualified: {entry['candidate']}")
        result[entry['candidate']] = {'passed': 188, 'total': 188, 'verification': verification[entry['candidate']],
                                      'log': entry['log']}
    if set(result) != set(CANDIDATES):
        raise ValueError('incomplete final qualification')
    return result


def ratio(profile, name, baseline, workload='exact', lower=1, upper=4096):
    reference = {point['bytes']: point['cpu_ns'] for point in profile['algorithms'][baseline][workload]}
    return statistics.geometric_mean(point['cpu_ns'] / reference[point['bytes']]
        for point in profile['algorithms'][name][workload] if lower <= point['bytes'] <= upper)


def median_score(machine, algorithm, profiles):
    names = ['macos-generic'] if machine == 'macos' else ['linux-gcc-generic', 'linux-clang-generic']
    ratios = []
    for name in names:
        for workload in ('exact', 'short', 'web'):
            reference = {point['bytes']: point['median_cpu_ns']
                         for point in profiles[name]['algorithms'][BASELINE][workload]}
            ratios.append(statistics.geometric_mean(point['median_cpu_ns'] / reference[point['bytes']]
                          for point in profiles[name]['algorithms'][algorithm][workload]))
    return statistics.geometric_mean(ratios)


def table(headers, rows):
    # Measure raw text, including Markdown backticks, so pipes align in source.
    strings = [[str(value) for value in row] for row in [headers, *rows]]
    widths = [max(3, *(len(row[column]) for row in strings)) for column in range(len(headers))]

    def render(row):
        return '| ' + ' | '.join(value.ljust(widths[index]) if index == 0 else value.rjust(widths[index])
                                 for index, value in enumerate(row)) + ' |'

    delimiter = ['-' * widths[0], *('-' * (width - 1) + ':' for width in widths[1:])]
    return '\n'.join([render(strings[0]), '| ' + ' | '.join(delimiter) + ' |',
                      *(render(row) for row in strings[1:])])


def metric_rows(profile, baseline, names):
    return [[f'`{name}`', *(f'{100 * (ratio(profile, name, baseline, workload) - 1):+.2f}%'
              for workload in ('exact', 'short', 'web'))] for name in names]


def csv_text(profile):
    out = io.StringIO(newline='')
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(['algorithm', 'workload', 'bytes', 'cpu_ns', 'gib_per_second', 'median_cpu_ns', 'cpu_cv'])
    for name, workloads in profile['algorithms'].items():
        for workload, points in workloads.items():
            for point in points:
                writer.writerow([name, workload, *(point[key] for key in
                    ('bytes', 'cpu_ns', 'gib_per_second', 'median_cpu_ns', 'cpu_cv'))])
    return out.getvalue()


def visualizer(data):
    source = MEASUREMENTS / 'visualizer'
    text = (source / 'template.html').read_text()
    style = (source / 'style.css').read_text().strip()
    style += '\nfieldset.wide .choices { grid-template-columns: 1fr; }'
    text = text.replace('/*__STYLE__*/', style)
    import copy
    compact = copy.deepcopy(data)
    for profile in compact['profiles'].values():
        profile.pop('context', None)
        profile.pop('binary_sha256', None)
        for workloads in profile['algorithms'].values():
            for points in workloads.values():
                for point in points:
                    point.pop('median_cpu_ns')
                    point.pop('cpu_cv')
                    point['cpu_ns'] = round(point['cpu_ns'], 4)
                    point['gib_per_second'] = round(point['gib_per_second'], 4)
    text = text.replace('"__DATA__"', json.dumps(compact, separators=(',', ':')).replace('<', '\\u003c'))
    script = (source / 'viewer.mjs').read_text().strip()
    script = script.replace('(name === \"fambo\" || name.startsWith(\"tembo_\"))', 'data.mbo_algorithms.includes(name)')
    script = script.replace('!name.startsWith(\"tembo_\")', '!name.startsWith(\"tembo\")')
    return text.replace('/*__SCRIPT__*/', script.replace('</script', '<\\/script'))


def charts(destination, name, profile, comparison, highlight):
    names = list(ALGORITHMS) if comparison else list(MBO_ALGORITHMS)
    baseline = BASELINE if comparison else 'fambo_inline'
    prefix = 'comparison' if comparison else 'candidates'
    for chart, workload, metric in (('cpu', 'exact', 'cpu_ns'), ('relative', 'exact', 'cpu_ns'),
                                    ('short', 'short', 'gib_per_second'), ('web', 'web', 'gib_per_second')):
        reference = {point['bytes']: point[metric] for point in profile['algorithms'][baseline][workload]}
        points = {algorithm: {str(point['bytes']): {'best': 100 * point[metric] / reference[point['bytes']]
                    if chart == 'relative' else point[metric]} for point in profile['algorithms'][algorithm][workload]}
                  for algorithm in names}
        REPORT._svg_plot(path=str(destination / f'{prefix}-{name}-{chart}.svg'), data=points, algos=names,
            title=f'{"Algorithm comparison" if comparison else "Fambo/Tembo candidates"}: {profile["label"]}',
            subtitle=f'{baseline} = 100%; lower uses less CPU' if chart == 'relative' else
                     'Higher is more bytes per second' if metric == 'gib_per_second' else 'Lower uses less CPU',
            y_label='Relative CPU (%)' if chart == 'relative' else 'GiB / second' if metric == 'gib_per_second' else 'CPU ns / hash',
            x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)',
            linear_y=chart != 'cpu', palette=COLORS, highlight=highlight)


def pretty_json(value):
    text = json.dumps(value, indent=2)
    pattern = re.compile(r'\[\n\s*(?:"(?:[^"\\]|\\.)*"|[0-9.]+)(?:,\n\s*(?:"(?:[^"\\]|\\.)*"|[0-9.]+))*\n\s*\]')

    def compact(match):
        candidate = json.dumps(json.loads(match[0]))
        prefix = text[text.rfind("\n", 0, match.start()) + 1:match.start()]
        return candidate if len(prefix) + len(candidate) <= 80 else match[0]

    return pattern.sub(compact, text) + "\n"


def generate(captures, quality_dir, destination):
    destination.mkdir(parents=True, exist_ok=True)
    qualified = quality(quality_dir)
    profiles = {name: load_profile(captures, name) for name in PROFILES}
    source_sets = [json.loads((captures / f'{name}.provenance.json').read_text())['sources'] for name in PROFILES]
    if any(sources != source_sets[0] for sources in source_sets):
        raise ValueError('profiles used different sources')
    quality_sources = json.loads((quality_dir / 'provenance.json').read_text())['candidate_sources']
    candidate_path = 'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h'
    for name in PROFILES:
        provenance = json.loads((captures / f'{name}.provenance.json').read_text())
        if any(provenance['sources'].get(key) != value for key, value in quality_sources.items()):
            raise ValueError('timed and qualified candidate sources differ')
    current_sha = hashlib.sha256((ROOT / 'fambo_candidate.h').read_bytes()).hexdigest()
    if quality_sources[candidate_path] != current_sha:
        equivalence = json.loads((ROOT / 'source_equivalence.json').read_text())
        if equivalence['qualified_candidate_sha256'] != quality_sources[candidate_path] or equivalence['current_candidate_sha256'] != current_sha:
            raise ValueError('candidate changed after qualification')
        if equivalence['checksum'] != 'ff86025f93b713c1' or equivalence['runtime_cases'] != 2097664:
            raise ValueError('missing qualified-reference regression evidence')
    data = {'schema_version': 1, 'algorithms': list(ALGORITHMS), 'profiles': profiles,
            'quality_note': 'All four Fambo candidates pass 188/188; these are development candidates, not a released Fambo version.',
            'default_selected': list(MBO_ALGORITHMS), 'mbo_algorithms': list(MBO_ALGORITHMS),
            'groups': [{'label': 'Fambo candidates', 'algorithms': list(CANDIDATES)},
                       {'label': 'MBO references', 'algorithms': ['fambo', 'fambo_inline', 'tembo4_inline', 'tembo5_inline', 'tembo7_inline']},
                       {'label': 'Comparison reference', 'algorithms': ['rapidhash', 'rapid_inline']}]}
    manifest = {**data, 'profiles': {name: f'{name}-data.json.xz' for name in profiles}}
    (destination / 'data.json').write_text(pretty_json(manifest))
    for name, profile in profiles.items():
        with lzma.open(destination / f'{name}-data.json.xz', 'wt') as stream:
            stream.write(json.dumps(profile, sort_keys=True, separators=(',', ':')))
    (destination / 'quality.json').write_text(pretty_json(qualified))
    (destination / 'visualizer.html').write_text(visualizer(data))
    candidate_doc = ['# Fambo/Tembo candidates', '', '[Design and experiments](fambo_search_20261230/DESIGN.md).', '',
        '[Open the viewer](https://mboworks.github.io/mbo/hash/) to select profiles, algorithms, absolute CPU,',
        'relative CPU, throughput, size ranges, and a highlighted line. SVG and CSV exports are available.', '',
        '## Qualification', '', table(['Candidate', 'Passed', 'LE verification', 'BE verification'],
        [[f'`{name}`', '188/188', f"`{qualified[name]['verification']['LE']}`", f"`{qualified[name]['verification']['BE']}`"]
         for name in CANDIDATES]), '',
        'The number in each name is the bulk lane count. All four use distinct existing table entries per lane,',
        'four-window unrolling, parallel medium prefixes, and original-length injection before the final product.',
        'The Add and Scale suffixes select alternative medium-prefix reductions. Hash values are fixed across',
        'architectures. No released Fambo implementation or default changes.', '',
        '## Measurements', '',
        'Each profile measures 64 exact lengths from 1 to 4096 bytes and 18 bounded Short/Web workloads, with',
        'nine randomized repetitions. CPU time is the mean fastest three; throughput is the mean highest three.',
        'The CSV also retains median CPU time and variation. Range means weight sampled lengths equally.',
        "Mixed throughput uses the benchmark's integer average bytes per key; CPU time remains per key.",
        'M5 is the local Apple M5 Pro machine. Zen5 is the AMD Ryzen 9 9950X Linux virtual machine on drogon.',
        'Mac Clang uses libc++; Linux GCC and Clang use libstdc++. These are measurements of these machines,',
        'not isolated CPU-microarchitecture guarantees.',
        'Generic and CPU-targeted builds use `-O2`; runtime-seed profiles hide the value 5381 from constant folding.',
        'The fixed seed profiles pass 5381 as a constant. Builds and quality jobs run separately from timings.', '']
    comparison_doc = ['# Qualified Fambo candidate comparison', '',
        'This comparison follows [Fambo/Tembo candidate analysis](fambo_search_20261230.md).',
        'It compares qualified implementations in the same executables and workloads.', '',
        'Negative percentages mean less CPU than the equally inlined rapidhash reference. A fixed algorithm is used across all lengths;',
        'there is no per-length best-of selection. Size-range tables expose where a candidate loses.', '',
        'Both original API entries and wrappers that force the unchanged reference kernels to inline are measured.',
        'The primary baseline is `rapid_inline`. Input string metadata is escaped before timing for every algorithm.',
        'These controls prevent outlining and input specialization from creating a false algorithm speedup.', '']
    def score(profile_name, algorithm):
        return statistics.geometric_mean(ratio(profiles[profile_name], algorithm, BASELINE, workload)
                                         for workload in ('exact', 'short', 'web'))
    ranking = {}
    for algorithm in CANDIDATES:
        mac = score('macos-generic', algorithm)
        zen = math.sqrt(score('linux-gcc-generic', algorithm) * score('linux-clang-generic', algorithm))
        ranking[algorithm] = (mac, zen, math.sqrt(mac * zen))
    winner = min(CANDIDATES, key=lambda algorithm: ranking[algorithm][2])
    comparison_doc += ['## Primary aggregate', '',
        f'The lowest measured candidate aggregate is **`{winner}`** under the weighting below.', '',
        'Each machine has equal weight. Zen5 combines GCC and Clang equally. Exact, Short, and Web CPU ratios',
        'also have equal weight. This primary ranking uses generic fixed-seed builds; targeted and opaque-seed',
        'profiles are reported independently. It does not claim a win at every length.',
        'The small M5 margins are near ties; this aggregate is not a significance test or an application guarantee.', '',
        table(['Candidate', 'M5 CPU vs inline rapid', 'Zen5 CPU vs inline rapid', 'Overall CPU vs inline rapid'],
            [[f'`{algorithm}`', *(f'{100 * (value - 1):+.2f}%' for value in ranking[algorithm])]
             for algorithm in sorted(CANDIDATES, key=lambda algorithm: ranking[algorithm][2])]), '']
    comparison_doc += ['## Median sensitivity', '',
        'The same primary weighting applied to median CPU samples checks sensitivity to the fastest-three estimator.',
        'Small M5 margins should be read alongside this table and the per-case variation in the CSV.', '',
        table(['Candidate', 'M5 median CPU vs inline rapid', 'Zen5 median CPU vs inline rapid'],
              [[f'`{algorithm}`', *(f'{100 * (median_score(machine, algorithm, profiles) - 1):+.2f}%'
                for machine in ('macos', 'linux'))] for algorithm in CANDIDATES]), '']
    for name, profile in profiles.items():
        (destination / f'{name}.csv').write_text(csv_text(profile))
        candidate_doc += [f'### {profile["label"]}', '', table(['Algorithm', 'Exact CPU vs inline Fambo', 'Short CPU vs inline Fambo', 'Web CPU vs inline Fambo'],
                         metric_rows(profile, 'fambo_inline', sorted(MBO_ALGORITHMS))), '']
        comparison_doc += [f'## {profile["label"]}', '', table(['Algorithm', 'Exact CPU vs inline rapid', 'Short CPU vs inline rapid', 'Web CPU vs inline rapid'],
                          metric_rows(profile, BASELINE, sorted(ALGORITHMS))), '',
                          table(['Key bytes', *(name for name in CANDIDATES)],
                          [[f'{lower}-{upper}', *(f'{100 * (ratio(profile, algorithm, BASELINE, "exact", lower, upper) - 1):+.2f}%'
                              for algorithm in CANDIDATES)] for lower, upper in RANGES]), '']
        if name.endswith('generic'):
            charts(destination, name, profile, False, winner)
            charts(destination, name, profile, True, winner)
            for doc, prefix in ((candidate_doc, 'candidates'), (comparison_doc, 'comparison')):
                for chart, title in (('cpu', 'Exact CPU time'), ('relative', 'Relative CPU'),
                                     ('short', 'Short mixed throughput'), ('web', 'Web mixed throughput')):
                    doc += [f'![{title}](fambo_search_20261230/{prefix}-{name}-{chart}.svg)', '']
        candidate_doc += [f'[All cases as CSV](fambo_search_20261230/{name}.csv).', '']
    candidate_doc += ['## Reproduction', '',
        'The `captures/` files contain raw observations, exact compile/run commands, executable and compiler hashes,',
        'and compressed source snapshots. The `quality/` directory retains full logs, pinned verification values,',
        'the actual-source plugin, and harness provenance. `generate_report.py` verifies source hashes and rejects',
        'incomplete timing matrices or candidates that did not pass 188/188.', '',
        '```sh', 'python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py', '```', '',
        'Build the fixed-seed and opaque-seed benchmark executables with the repository configuration:', '',
        '```sh', 'bazel build --config=clang -c opt \\',
        '  //mbo/hash/measurements/fambo_search_20261230:fambo_candidate_benchmark \\',
        '  //mbo/hash/measurements/fambo_search_20261230:fambo_candidate_runtime_benchmark', '```', '',
        'For exact compiler/target replication, use each retained `*.provenance.json` compile command with local',
        'include/library paths. `capture_confirmation.py` takes `--binary`, `--compiler`, `--repo`, `--profile`,',
        '`--output`, and `--compile-command` (a JSON argv array). It refuses to overwrite completed captures.', '',
        'The pinned SMHasher3 harness and its local build-only patch are described in the experiment evidence.',
        'With that harness built, prepare actual-source registrations and repeat the complete battery:', '',
        '```sh',
        'python3 mbo/hash/measurements/fambo_search_20261230/quality.py --phase prepare \\',
        '  --repo . --smhasher /path/to/smhasher3 --output /tmp/fambo-quality',
        'python3 mbo/hash/measurements/fambo_search_20261230/quality.py --phase full \\',
        '  --repo . --output /tmp/fambo-quality \\',
        '  --candidates fambo_next6,fambo_next7,fambo_next7_add,fambo_next7_scale', '```', '']
    comparison_doc += ['## Implementation breakdown', '',
        'The implementation comparison is documented in [COMPARISON.md](fambo_search_20261230/COMPARISON.md).', '',
        '[Interactive comparison](https://mboworks.github.io/mbo/hash/). Full commands and raw measurements are',
        'retained with the [candidate analysis](fambo_search_20261230.md#reproduction).', '']
    (destination.parent / 'fambo_search_20261230.md').write_text('\n'.join(candidate_doc))
    (destination.parent / 'fambo_comparison_20261230.md').write_text('\n'.join(comparison_doc))
    if all((ROOT / 'captures-all' / f'{name}.provenance.json').exists()
           for name in ('macos-all', 'linux-gcc-all', 'linux-clang-all')):
        extension_spec = importlib.util.spec_from_file_location('all_hash_viewer', ROOT / 'viewer_report.py')
        extension = importlib.util.module_from_spec(extension_spec)
        extension_spec.loader.exec_module(extension)
        extension.generate(data, destination, load_profile, REPORT, table, pretty_json)



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', type=Path, default=ROOT / 'captures')
    parser.add_argument('--quality', type=Path, default=ROOT / 'quality')
    parser.add_argument('--output', type=Path, default=ROOT)
    args = parser.parse_args()
    generate(args.captures, args.quality, args.output)
