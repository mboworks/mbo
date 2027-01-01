# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Rebuild the bounded Fambo decision study from retained observations."""

import argparse
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / 'fambo_search_20261230'
spec = importlib.util.spec_from_file_location('previous_fambo_report', PREVIOUS / 'generate_report.py')
previous_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous_report)

ALGORITHMS = tuple(json.loads((ROOT / 'confirmation_benchmark.algorithms.json').read_text()))
CANDIDATES = ('fambo_next6', 'fambo_next7', 'fambo6_u1', 'fambo6_dispatch', 'fambo8_bulk', 'fambo12_bulk')
PRIMARY = ('macos-generic', 'linux-gcc-generic', 'linux-clang-generic')
MACHINES = {'macos': 'M5 Pro / Clang 23.1.5', 'linux-gcc': 'Zen5 / GCC 15.2',
            'linux-clang': 'Zen5 / Clang 23.1.7'}
MODES = {'generic': 'constant seed 5381', 'zero': 'constant seed 0',
         'runtime': 'opaque seed 5381', 'reverse': 'independent reversed registration'}
PROFILES = {machine + '-' + mode: label + ' / ' + mode_label
            for machine, label in MACHINES.items() for mode, mode_label in MODES.items()}
RANGES = ((1, 16), (17, 32), (33, 64), (65, 512), (513, 4096), (8192, 1048576))


def percentage(value):
    return f'{100 * (value - 1):+.2f}%'


def ratio(profile, name, baseline, workload='exact', lower=1, upper=1048576, metric='cpu_ns'):
    reference = {point['bytes']: point[metric] for point in profile['algorithms'][baseline][workload]}
    return statistics.geometric_mean(point[metric] / reference[point['bytes']]
        for point in profile['algorithms'][name][workload] if lower <= point['bytes'] <= upper)


def score(profile, name, baseline='rapid_inline', metric='cpu_ns'):
    return statistics.geometric_mean(ratio(profile, name, baseline, workload, metric=metric)
                                     for workload in ('exact', 'short', 'web'))


def machine_weighted(values):
    return (values[0] * (values[1] * values[2])**0.5)**0.5


def decision(profiles):
    table = previous_report.table
    rows = []
    for name in sorted(CANDIDATES):
        cpu = [score(profiles[key], name, 'fambo_inline') for key in PRIMARY]
        bulk = [ratio(profiles[key], name, 'fambo_inline', lower=8192) for key in PRIMARY]
        rows.append([f'`{name}`', percentage(cpu[0]), percentage((cpu[1] * cpu[2])**0.5),
                     percentage(machine_weighted(cpu)), percentage(machine_weighted(bulk))])
    return ['## Decision summary', '',
        'The six-lane hash remains the general-purpose direction. Its output-equivalent unroll-one backend',
        'is the stronger Zen5 choice; four-window scheduling retains the better M5 balance. FamboNext7',
        'remains the strongest fixed M5 balanced candidate. The primary common-build difference between',
        'FamboNext6 and FamboNext7 is small; repeat and median tables are part of the decision.', '',
        'A second algorithm would serve large buffers, rather than the mixed Web distribution. Eight lanes',
        'provide the portable bulk compromise; twelve lanes give the larger M5 bulk gain with a larger',
        'Zen5 penalty. Adding a separate public short-key name is not supported by a distinct measured',
        'latency contract here. Public names and promotion remain a subsequent API decision.', '',
        table(['Candidate', 'M5 CPU vs inline Fambo', 'Zen5 CPU vs inline Fambo',
               'Overall CPU vs inline Fambo', 'Overall bulk CPU vs inline Fambo'], rows), '',
        'Overall weights M5 and Zen5 equally; Zen5 weights GCC and Clang equally. CPU combines Exact,',
        'Short and Web equally. Bulk uses only the eight exact lengths from 8 KiB through 1 MiB.',
        'Every row uses one fixed kernel across all input lengths. Negative values use less CPU.', '',
        '### One hash identity with scheduling per target', '',
        table(['Target', 'Six-lane backend', 'Primary CPU vs inline Fambo', 'Repeat CPU vs inline Fambo'],
            [[MACHINES[machine], f'`{backend}`',
              percentage(score(profiles[machine + '-generic'], backend, 'fambo_inline')),
              percentage(score(profiles[machine + '-reverse'], backend, 'fambo_inline'))]
             for machine, backend in (('macos', 'fambo_next6'), ('linux-gcc', 'fambo6_u1'), ('linux-clang', 'fambo6_u1'))]), '',
        'These are the measured complete-kernel choices for the same six-lane hash values. This table',
        'describes a possible target selector, not a separately benchmarked selector facade. Both backends',
        'are checked for output equivalence. Any promoted facade should retain that identity and confirm',
        'its generated call sites. A per-length mixture of the fastest algorithms is not reported.', '',
        '[Detailed cross-algorithm comparison, losing size bands and sensitivity checks](COMPARISON.md).', '']


def quality():
    result = {}
    for directory in (PREVIOUS / 'quality-current', ROOT / 'quality', ROOT / 'quality-backends'):
        verification = json.loads((directory / 'verification.json').read_text())
        for entry in json.loads((directory / 'full-results.json').read_text()):
            text = previous_report.evidence_text(directory / entry['log'])
            parsed = previous_report.REPORT._parse_smhasher(text, entry['returncode'])
            result[entry['candidate']] = {**parsed, 'verification': verification[entry['candidate']],
                                          'log': str(directory.relative_to(ROOT.parent) / (entry['log'] + '.xz'))}
    for name in ('fambo_next6', 'fambo_next7'):
        if (result[name].get('passed'), result[name].get('total'), result[name].get('verdict')) != (188, 188, 'PASS'):
            raise ValueError('missing qualified six/seven-lane baseline')
    for name in ('fambo6_u1', 'fambo6_dispatch'):
        result[name]['equivalent_to'] = 'fambo_next6'
    return result


def validate_current_sources(qualified, keys):
    repo = ROOT.parents[3]
    current_sources = {key: hashlib.sha256((repo / key).read_bytes()).hexdigest() for key in keys}
    qualified_sources = {key: qualified[key] for key in keys}
    if current_sources == qualified_sources:
        return
    previous = json.loads((ROOT / 'proofs/index.json').read_text())
    current = json.loads((ROOT / 'proofs/current-index.json').read_text())
    probe_sha = hashlib.sha256(lzma.decompress((ROOT / 'proofs/verify-layouts.cc.xz').read_bytes())).hexdigest()
    if set(current) != set(MACHINES) or set(previous) != set(MACHINES):
        raise ValueError('incomplete current-source equivalence evidence')
    for name, evidence in current.items():
        original = previous[name]
        if (evidence['candidate_sources'] != current_sources or original['candidate_sources'] != qualified_sources
                or evidence['source_sha256'] != probe_sha or original['source_sha256'] != probe_sha
                or any(evidence[key] != original[key] for key in
                       ('comparisons', 'checksum', 'bulk8_checksum', 'bulk12_checksum',
                        'compiler_sha256', 'binary_sha256'))):
            raise ValueError('current candidate differs from verified measured and qualified source')


def load_profiles():
    profiles = {}
    for name, label in PROFILES.items():
        profile = previous_report.load_profile(ROOT / 'captures', name, ALGORITHMS, label, exact_count=72)
        profile['maximum_bytes'] = 1048576
        profiles[name] = profile
    qualifications = [json.loads((ROOT / directory / 'provenance.json').read_text())['candidate_sources']
                      for directory in ('quality', 'quality-backends')]
    keys = ('mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h',
            'mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h',
            'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h')
    for name in profiles:
        sources = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())['sources']
        if any(sources.get(key) != qualification.get(key) for qualification in qualifications for key in keys):
            raise ValueError('measured and qualified implementations differ')
    validate_current_sources(qualifications[0], keys)
    return profiles


def screen_report(destination):
    rows = []
    for path in sorted((ROOT / 'screens').glob('*.provenance.json')):
        name = path.name.removesuffix('.provenance.json')
        with lzma.open(ROOT / 'screens' / (name + '.sources.json.xz'), 'rt') as stream:
            sources = json.load(stream)
        registry = next(text for key, text in sources.items() if key.endswith('_benchmark.algorithms.json'))
        names = json.loads(registry)
        large = name.startswith('bulk-')
        profile = previous_report.load_profile(ROOT / 'screens', name, names, name, exact_count=72 if large else 64)
        for algorithm in sorted(names):
            if algorithm in ('rapid_inline', 'rapidhash'):
                continue
            rows.append([name, f'`{algorithm}`',
                         *(percentage(ratio(profile, algorithm, 'fambo_inline', workload,
                             upper=1048576 if large else 4096)) for workload in ('exact', 'short', 'web'))])
    text = ['# Bounded layout screens', '',
        'These screens selected the confirmation set; they are not the longer final measurements.',
        'Each screen uses nine randomized repetitions and a 0.005-second minimum sample time.',
        'The first screen measures 18 entries at 64 exact sizes plus 18 mixed workloads. The extended',
        'screen measures 13 entries at 72 exact sizes plus 18 mixed workloads. Comparisons below use',
        'the unchanged directly inlined Fambo kernel in the same executable.', '',
        'Considered: unroll factors one, two, and four; a separated long kernel; explicit medium-prefix',
        'dispatch; a small/medium/large split at 512 bytes; six/seven-lane output-preserving backends;',
        'and eight/twelve-lane bulk algorithms. Separate kernels and split dispatch were not retained',
        'for confirmation because they did not show a consistent workload advantage. Loop layout and',
        'medium dispatch remain compiler-sensitive; the independent confirmation checks that sensitivity.', '',
        previous_report.table(['Screen', 'Algorithm', 'Exact CPU vs inline Fambo',
                               'Short CPU vs inline Fambo', 'Web CPU vs inline Fambo'], rows), '',
        'Each retained source archive includes the exact registry, generator, headers and workload code.',
        'Provenance contains all nine repetitions, archive hashes, build/run commands and compiler/binary hashes.', '']
    (destination / 'SCREENS.md').write_text('\n'.join(text))


def extend_viewer(data):
    """Add generated finalist profiles without reprocessing raw timing archives."""
    manifest = json.loads((ROOT / 'data.json').read_text())
    profiles = {}
    for name, filename in manifest['profiles'].items():
        with lzma.open(ROOT / filename, 'rt') as stream:
            profiles['finalists-' + name] = json.load(stream)
    data['maximum_bytes'] = 1048576
    data['profiles'].update(profiles)
    data['profile_groups'].insert(0, {'label': 'Fambo finalists · 1 byte–1 MiB', 'profiles': list(profiles)})
    metadata = data['algorithm_metadata']
    extra = []
    for name in ALGORITHMS:
        if name in metadata:
            continue
        extra.append(name)
        if name in ('fambo_api', 'fambo_facade_control'):
            metadata[name] = {**metadata['fambo_inline'], 'group': 'inlining'}
        else:
            row = manifest['quality'][name]
            metadata[name] = {**metadata['fambo_next6'], 'group': 'finalists',
                              'quality': row['verdict'].lower(),
                              'quality_label': f"{row['verdict']} {row.get('passed', '?')}/{row.get('total', '?')}"}
    data['algorithms'] = [*data['algorithms'], *extra]
    controls = ('fambo_api', 'fambo_facade_control')
    data['groups'].insert(0, {'id': 'finalists', 'label': 'Fambo finalist layouts and bulk candidates',
                             'algorithms': sorted(name for name in extra if name not in controls)})
    next(group for group in data['groups'] if group['id'] == 'inlining')['algorithms'] += list(controls)
    data['selection_groups']['references'] += extra
    data['selection_groups']['tembo'] += [name for name in extra if name not in ('fambo_api', 'fambo_facade_control')]
    data['quality_note'] += ' Finalist profiles extend exact lengths to 1 MiB; see the decision report for qualification and output-equivalent layouts.'
    files = [ROOT / 'data.json']
    for directory in (ROOT / 'quality', ROOT / 'quality-backends'):
        files += [*sorted(directory.glob('*.json')), *sorted(directory.glob('full*.log.xz'))]
    data['finalist_metadata_sources'] = {str(path.relative_to(ROOT.parent)): hashlib.sha256(path.read_bytes()).hexdigest()
                                         for path in files}
    return data


def charts(destination, name, profile, comparison):
    names = ['fambo_inline', 'tembo4_inline', 'tembo5_inline', *CANDIDATES]
    if comparison:
        names += ['rapid_inline']
    baseline = 'rapid_inline' if comparison else 'fambo_inline'
    prefix = 'comparison' if comparison else 'candidates'
    for kind, workload, metric, lower, upper in (
            ('relative', 'exact', 'cpu_ns', 1, 1048576),
            ('medium', 'exact', 'cpu_ns', 17, 64),
            ('bulk', 'exact', 'gib_per_second', 8192, 1048576),
            ('web', 'web', 'gib_per_second', 1, 4096)):
        reference = {point['bytes']: point[metric] for point in profile['algorithms'][baseline][workload]}
        points = {algorithm: {str(point['bytes']): {'best':
            100 * point[metric] / reference[point['bytes']] if kind == 'relative' else point[metric]}
            for point in profile['algorithms'][algorithm][workload] if lower <= point['bytes'] <= upper}
            for algorithm in names}
        previous_report.REPORT._svg_plot(
            path=str(destination / f'{prefix}-{name}-{kind}.svg'), data=points, algos=names,
            title=f'Fambo finalists: {profile["label"]}',
            subtitle=f'{baseline} = 100%; lower uses less CPU' if kind == 'relative' else
                     'Higher is more bytes per second' if metric == 'gib_per_second' else 'Lower uses less CPU',
            y_label='Relative CPU (%)' if kind == 'relative' else 'GiB / second' if metric == 'gib_per_second' else 'CPU ns / hash',
            x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)',
            linear_y=True, palette=previous_report.COLORS,
            highlight=min(CANDIDATES, key=lambda algorithm: ratio(
                profile, algorithm, baseline, workload, lower, upper)))


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    qualified = quality()
    profiles = load_profiles()
    screen_report(destination)
    for name, profile in profiles.items():
        with lzma.open(destination / (name + '-data.json.xz'), 'wt') as stream:
            stream.write(json.dumps(profile, sort_keys=True, separators=(',', ':')))
        (destination / (name + '.csv')).write_text(previous_report.csv_text(profile))
    manifest = {'algorithms': ALGORITHMS, 'profiles': {name: name + '-data.json.xz' for name in profiles},
                'quality': qualified, 'maximum_bytes': 1048576}
    (destination / 'data.json').write_text(previous_report.pretty_json(manifest))
    table = previous_report.table
    analysis = ['# Fambo finalist decision', '',
        '[Interactive profiles](https://mboworks.github.io/mbo/hash/#profile=finalists-macos-generic)',
        '([offline HTML](../hash_visualizer.html#profile=finalists-macos-generic)).', '',
        *decision(profiles),
        '## Candidate identities', '',
        table(['Name', 'Bulk lanes', 'Loop unroll', 'Hash identity'], [
            ['`fambo12_bulk`', 12, 4, 'new bulk output'],
            ['`fambo6_dispatch`', 6, 2, 'FamboNext6; fixed medium prefix counts'],
            ['`fambo6_u1`', 6, 1, 'FamboNext6; loop layout only'],
            ['`fambo8_bulk`', 8, 4, 'new bulk output'],
            ['`fambo_next6`', 6, 4, 'qualified six-lane candidate'],
            ['`fambo_next7`', 7, 4, 'qualified seven-lane candidate']]), '',
        'All candidates retain the MBO secret table, small-input packing, parallel medium-prefix products,',
        'length injection, and final consolidation. Eight- and twelve-lane candidates change bulk outputs.',
        'The twelve-lane candidate cycles eight table entries and salts the additional initial states with',
        'existing table entries multiplied by distinct odd integers. It does not add new secret constants.', '',
        'Unrolling, explicit medium dispatch, and a separated bulk function were screened as output-preserving',
        'backend choices. The independent confirmation retains the strongest medium and loop alternatives.',
        'A compiler-specific backend can preserve values; selecting a different lane count by CPU cannot.', '',
        '[All layout screens and rejected alternatives](SCREENS.md).', '',
        '## Qualification', '',
        table(['Candidate', 'SMHasher3', 'LE verification', 'BE verification'],
            [[f'`{name}`', f"{qualified[name]['verdict']} {qualified[name].get('passed', '?')}/{qualified[name].get('total', '?')}",
              qualified[name]['verification']['LE'], qualified[name]['verification']['BE']]
             for name in sorted(CANDIDATES)]), '',
        'Both six-lane layout variants also pass complete actual-source runs. Their outputs match FamboNext6',
        'in the retained cross-compiler differential comparisons and twenty compile-time/runtime standalone inputs.',
        'Full statistical campaigns remain offline. Source snapshots identify the exact measured and qualified code.', '',
        'The offline [layout proofs](proofs/index.json) compare 2,097,664 output-preserving cases per compiler:',
        'all lengths 0–4096, sixteen alignments, four seeds, and eight backend alternatives. They also retain',
        'identical fingerprints for eight- and twelve-lane outputs across all three compilers.',
        'These differential checks use one deterministic byte pattern; the full SMHasher battery is separate.',
        'The [probe](verify_layouts.py) retains exact compiler commands and source/binary hashes.', '',
        'The [current-source checks](proofs/current-index.json) retain the same layout and bulk fingerprints',
        'with bounds-safe constant-table access and explicit binary-load pointers. Captured timings and',
        'full qualification logs retain their original source hashes. Verification executables are byte-identical',
        'to the original builds on all three compilers.', '',
        '## Measurements', '',
        '`tembo4_inline` uses four lanes with XOR reduction; `tembo5_inline` uses five lanes with multiply',
        'reduction. Both call the existing Tembo kernels with forced inlining. Current Fambo is measured',
        'through the public API, the previous facade control and a direct inline control.', '',
        'Each profile measures 72 exact lengths from 1 byte to 1 MiB and 18 bounded Short/Web workloads.',
        'Nine repetitions are randomly interleaved. The main run uses a 0.02-second minimum; seed and',
        'independent registration-order checks use 0.01 seconds. Screens use 0.005 seconds.',
        'CPU is the mean fastest three repetitions; throughput is the mean highest three. CSVs retain medians',
        'and full-sample coefficients of variation. Size bands weight sampled lengths equally.',
        'All builds use generic `-O2`; no per-CPU output selection is used. Mac Clang uses libc++;',
        'Zen5 GCC/Clang use libstdc++. Builds and statistical tests run separately from timings on each host.',
        'Short/Web measurements are mixed-length throughput workloads. Web has median 45 bytes and p90 120 bytes;',
        'it is not a substitute for the separate 8 KiB–1 MiB hot-cache exact-size measurements.', '']
    comparison = ['# Fambo finalist comparison', '',
        'This comparison follows the independent [candidate study](README.md).', '',
        '## Primary aggregate', '',
        'Negative percentages use less CPU than equally inlined rapidhash. Each machine has equal weight;',
        'Zen5 GCC and Clang have equal weight, as do Exact, Short, and Web within each profile.',
        'This aggregate is a decision aid, not a significance test or a guarantee at every length.', '']
    ranking = {}
    for name in CANDIDATES:
        mac = score(profiles['macos-generic'], name)
        zen = statistics.geometric_mean(score(profiles[key], name) for key in PRIMARY[1:])
        ranking[name] = (mac, zen, (mac * zen)**0.5)
    comparison += [table(['Candidate', 'M5 CPU', 'Zen5 CPU', 'Overall CPU'],
        [[f'`{name}`', *(percentage(value) for value in ranking[name])] for name in sorted(CANDIDATES)]), '',
        '## Repeat and estimator sensitivity', '',
        table(['Candidate', 'M5 repeat', 'Zen5 repeat', 'M5 median', 'Zen5 median'],
            [[f'`{name}`', percentage(score(profiles['macos-reverse'], name)),
              percentage(statistics.geometric_mean(score(profiles[machine + '-reverse'], name)
                  for machine in ('linux-gcc', 'linux-clang'))),
              percentage(score(profiles['macos-generic'], name, metric='median_cpu_ns')),
              percentage(statistics.geometric_mean(score(profiles[key], name, metric='median_cpu_ns') for key in PRIMARY[1:]))]
             for name in sorted(CANDIDATES)]), '',
        'The independent run reverses benchmark registration order in a separate executable. Differences can',
        'include code layout and scheduling as well as timing variation. Common short-input arithmetic does',
        'not imply identical generated code; read narrow margins alongside this sensitivity table.', '',
        '## Structural comparison', '',
        'The earlier [comparison breakdown](../fambo_search_20261230/COMPARISON.md) describes seed preparation,',
        'short-byte packing, remainder dependencies and final products in the existing reference and MBO code.',
        'This study changes the MBO lane count or backend layout and keeps reference calls unchanged.', '',
        'Candidate code and constants retain the project Apache-2.0 license. The existing MIT reference',
        'retains its attribution in the root [NOTICE](../../../../NOTICE). Viewer license and notice filters',
        'continue to distinguish the two. All additional candidates are one-shot, 64-bit, constexpr-compatible',
        'seeded algorithms; their streaming and Starlark capabilities remain false.', '',
        table(['Component', 'Fambo finalists', 'Existing rapidhash reference'], [
            ['Bulk recurrence', 'one folded widening product per 16 bytes per lane', 'one folded widening product per 16 bytes per lane'],
            ['Bulk lanes', 'six, seven, eight or twelve', 'seven'],
            ['Bulk reduction', 'XOR', 'XOR'],
            ['Constants', 'documented MBO table; additional twelve-lane state salts', 'existing reference constants'],
            ['Loop layout', 'one, two or four windows; dispatch alternative uses two', 'existing two-window loop'],
            ['Medium dependency', 'parallel prefix products, then consolidation', 'existing serial remainder chain'],
            ['Output identity', 'fixed per algorithm across compilers and CPUs', 'unchanged reference output']]), '',
        'A wider lane count changes recurrence depth, remainder length and live state. It does not reduce',
        'the asymptotic one-product-per-16-byte work. Loop unrolling and dispatch can change scheduling,',
        'code size and register allocation without changing those products or the resulting hash values.',
        'No hardware-counter experiment attributes an exact runtime fraction to those mechanisms here.',
        'The medium dispatch variant also uses two-window unrolling; the screen retains the corresponding',
        'unroll-only controls. Its results should not be read as an isolated branch-cost measurement.', '',
        '## Facade inlining', '',
        '`fambo_api` is the production Algorithm facade after adding the force-inline annotation. The',
        '`fambo_facade_control` reproduces its previous unannotated entry, calling the unchanged kernel.',
        '`fambo_inline` forces the kernel directly inline. All three retain exactly the same hash values.', '',
        table(['Profile', 'API vs old facade', 'API vs direct inline', 'Old facade vs direct inline'],
            [[PROFILES[key], percentage(score(profiles[key], 'fambo_api', 'fambo_facade_control')),
              percentage(score(profiles[key], 'fambo_api', 'fambo_inline')),
              percentage(score(profiles[key], 'fambo_facade_control', 'fambo_inline'))] for key in PRIMARY]), '']
    comparison += ['The [M5](codegen/macos-generic.json), [Zen5 GCC](codegen/linux-gcc-generic.json), and',
        '[Zen5 Clang](codegen/linux-clang-generic.json) records bind disassembly to each timed binary hash.',
        'They retain exact benchmark-entry assembly and count calls to hash kernels. The annotated API and',
        'direct controls have no kernel calls. M5 still outlines the old facade. Different layouts of fully',
        'inlined code can still differ; zero calls does not imply identical instruction sequences.', '']
    for name, profile in profiles.items():
        rows = [[f'`{algorithm}`', *(percentage(ratio(profile, algorithm, 'fambo_inline', workload))
                  for workload in ('exact', 'short', 'web'))] for algorithm in sorted(CANDIDATES)]
        analysis += [f'## {profile["label"]}', '',
            table(['Candidate', 'Exact CPU vs inline Fambo', 'Short CPU vs inline Fambo', 'Web CPU vs inline Fambo'], rows), '']
        comparison += [f'## {profile["label"]}', '',
            table(['Algorithm', 'Exact CPU', 'Short CPU', 'Web CPU'],
                [[f'`{algorithm}`', *(percentage(ratio(profile, algorithm, 'rapid_inline', workload))
                     for workload in ('exact', 'short', 'web'))] for algorithm in sorted(ALGORITHMS)]), '',
            table(['Key bytes', *CANDIDATES],
                [[f'{lower}–{upper}', *(percentage(ratio(profile, algorithm, 'rapid_inline', lower=lower, upper=upper))
                    for algorithm in CANDIDATES)] for lower, upper in RANGES]), '',
            f'[Precise CSV]({name}.csv).', '']
        if name in PRIMARY:
            for is_comparison, document, prefix in ((False, analysis, 'candidates'), (True, comparison, 'comparison')):
                charts(destination, name, profile, is_comparison)
                for kind in ('relative', 'medium', 'bulk', 'web'):
                    document += [f'![{kind} measurements]({prefix}-{name}-{kind}.svg)', '']
    analysis += ['## Reproduction', '',
        '```sh', 'python3 mbo/hash/measurements/fambo_finalists_20261230/generate_report.py',
        'python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py', '```', '',
        'The first command rebuilds this study, charts, CSVs, and distilled profiles. The second incorporates',
        'the profiles into the existing complete-registry viewer. Raw captures, exact commands, compiler and',
        'binary hashes, immutable source snapshots, and qualification logs are retained alongside the reports.',
        'The benchmark generator reuses the existing benchmark template and size/workload definitions.',
        'Full 188-test qualification and performance campaigns are offline operations; standalone checks cover',
        'twenty representative inputs and validates existing evidence and generated artifacts.', '']
    (destination / 'README.md').write_text('\n'.join(analysis))
    (destination / 'COMPARISON.md').write_text('\n'.join(comparison))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output)
