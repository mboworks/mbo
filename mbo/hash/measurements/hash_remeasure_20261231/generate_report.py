# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate the eleven-sample registry, constant-placement and caller study."""

import argparse
import copy
import csv
from datetime import datetime
import hashlib
import importlib.util
import io
import json
import lzma
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
spec = importlib.util.spec_from_file_location('fresh_tembo5_report', ROOT.parent / 'tembo5_optimization_20261231/generate_report.py')
tembo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tembo)
payload_spec = importlib.util.spec_from_file_location('sample_payload', ROOT / 'sample_payload.py')
payload = importlib.util.module_from_spec(payload_spec)
payload_spec.loader.exec_module(payload)
layout, support, viewer = tembo.layout, tembo.support, tembo.layout.viewer
MACHINES = layout.MACHINES
STEMS = ('registry', 'constants', 'views')
OPTIMIZATIONS = ('O2', 'O3')
POLICIES = {'best3': 'cpu_best3_ns', 'best5': 'cpu_best5_ns', 'best7': 'cpu_best7_ns', 'best9': 'cpu_best9_ns',
            'mean11': 'mean_cpu_ns', 'median11': 'median_cpu_ns'}
FINALISTS = ('fambo_api', 'fambo_inline', 'fambo_next5_u1', 'fambo_next5_u4', 'fambo_next6',
             'fambo_next7', 'tembo5_inline', 'tembo5_lean_short')
CONSTANTS = ('f6_c_lit', 'f6_c_entry', 'f6_c_table', 'f6_c_table_entry',
             't5_c_lit', 't5_c_entry', 't5_c_table', 't5_c_table_entry')


def manifest(stem):
    return json.loads((ROOT / (stem + '_benchmark.manifest.json')).read_text())


def profile_id(stem, machine, optimization='O2'):
    return stem + '-' + machine + ('-o3' if optimization == 'O3' else '')


def configurations():
    for optimization in OPTIMIZATIONS:
        for machine, label in MACHINES.items():
            yield optimization, machine, label


def load_profiles():
    result = {}
    for stem in STEMS:
        matrix = manifest(stem)
        for optimization, machine, label in configurations():
            name = profile_id(stem, machine, optimization)
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            if not provenance.get('completed'):
                raise ValueError('capture has not completed: ' + name)
            profile = support.load_profile(ROOT / 'captures', name, matrix['algorithms'],
                label + ' / ' + stem + ' / -' + optimization, exact_count=len(matrix['exact_sizes']))
            if [arg for arg in provenance['compile_command'] if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz', '-Ofast')] != ['-' + optimization]:
                raise ValueError('optimization level differs from capture registry')
            if (profile['aggregation']['repetitions'], profile['aggregation']['kept']) != (11, 7):
                raise ValueError('unexpected measurement policy')
            with lzma.open(ROOT / 'captures' / (name + '.sources.json.xz'), 'rt') as stream:
                sources = json.load(stream)
            for key, text in sources.items():
                # Commands and all measured dependencies remain archived. Current
                # C++ sources must still be exactly the implementation measured.
                if key.endswith(('.h', '.cc', '.cc.in')) and (REPO / key).read_text() != text:
                    raise ValueError('measured C++ source changed: ' + key)
            for workloads in profile['algorithms'].values():
                if [p['bytes'] for p in workloads['exact']] != matrix['exact_sizes']:
                    raise ValueError('exact-length matrix differs from generator')
            if profile['context']['library_version'] != '1.10.0':
                raise ValueError('unexpected benchmark library')
            profile['maximum_bytes'] = 1048576
            profile['optimization'] = optimization
            profile['profile_family'] = profile_id(stem, machine)
            profile['selector_label'] = label
            result[name] = profile
    return result


def metadata(names):
    old = json.loads((ROOT.parent / 'fambo_search_20261230/algorithm_metadata.json').read_text())['algorithms']
    qualified = layout.qualification()
    fuse_quality = tembo.fuse.quality()
    result = {}
    for name in names:
        if name in old:
            row = copy.deepcopy(old[name])
        elif name.startswith('fambo_fuse_'):
            row = tembo.fuse.metadata([name], fuse_quality)[name]
        elif name.startswith('fambo_next5_') or name in ('fambo_api', 'fambo6_u1', 'fambo7_u1'):
            row = layout.metadata([name], qualified)[name]
        elif name.startswith('tembo5_'):
            row = tembo.metadata([name])[name]
        elif name.startswith(('f6_c_', 't5_c_')):
            identity = 'fambo_next6' if name.startswith('f6_') else 'tembo_5_4'
            row = copy.deepcopy(old[identity])
            row['group'] = 'constant_f6' if name.startswith('f6_') else 'constant_t5'
            row['quality_label'] += ' · identical ' + identity + ' outputs'
            row['starlark'] = False
        else:
            raise ValueError('missing measured identity: ' + name)
        result[name] = row
    return result


def viewer_data(profiles, stem):
    data = {name: profile for name, profile in profiles.items() if name.startswith(stem + '-')}
    names = sorted({name for profile in data.values() for name in profile['algorithms']})
    meta = metadata(names)
    labels = {**viewer.GROUPS, 'fambo': 'Fambo kernels and layouts', 'tembo': 'Tembo layouts',
              'controls': 'Shared controls', 'tembo5_opt': 'Tembo5 implementation variants',
              'fuse': 'Qualified FamboFuse finalizers', 'constant_f6': 'FamboNext6 · constant placement',
              'constant_t5': 'Tembo5 · constant placement'}
    selected = [n for n in ('fambo_api', 'fambo_inline', 'fambo_next6', 'fambo_next7',
                           'tembo5_inline', 'tembo5_lean_short', 'rapid_inline') if n in names]
    return {'title': 'Fresh eleven-sample hash comparisons · ' + stem,
        'profiles': {name: payload.pack_profile(profile) for name, profile in data.items()},
        'algorithms': names, 'algorithm_metadata': meta, 'sample_choices': ['3', '5', '7', '9', 'all'], 'default_best': 7,
        'maximum_bytes': 1048576, 'default_profile': stem + '-macos', 'default_bits': '64',
        'default_baseline': 'rapid_inline', 'default_highlight': 'fambo_next6', 'default_selected': selected,
        'groups': [{'id': group, 'label': labels.get(group, group),
                    'algorithms': [n for n in names if meta[n]['group'] == group]}
                   for group in dict.fromkeys(meta[n]['group'] for n in names)],
        'profile_groups': [{'label': stem.title() + ' · 11 samples', 'profiles': [profile_id(stem, machine) for machine in MACHINES]}],
        'selection_groups': {'tembo': [n for n in names if meta[n]['license'] == 'Apache-2.0'], 'references': names},
        'button_labels': {'tembo': 'MBO entries', 'references': 'All entries'},
        'complete_viewer_path': 'visualizer.html',
        'scope_note': f"Matched generic -O2 / -O3 measurements; constant seed 5381. Each profile has {len(names)} entries, "
            f"{len(manifest(stem)['exact_sizes'])} exact lengths through 1 MiB and 18 Short/Web mixtures. "
            'Eleven randomized interleaved repetitions, unchanged 0.005 s minimum per repetition. '
            'Select the average of best 3/5/7/9 or all 11. CPU selects the lowest observations; throughput selects the highest; all uses the untrimmed mean. '
            'All eleven observations and the median remain in the captures and CSVs. '
            + manifest(stem)['caller'] + '. Hover a curve or legend to temporarily highlight it.',
        'quality_note': 'Recorded quality, widths, streaming, Starlark, constexpr and license/notice requirements '
            'remain attached to each identity. Constant placements preserve outputs, checked over 787,008 inputs '
            'per implementation on all three compilers. No production default or algorithm identity changes.'}


def aggregate(profile, name, baseline='rapid_inline', metric='cpu_ns', lower=1, upper=1048576):
    return statistics.geometric_mean(layout.ratio(profile, name, baseline, workload,
        lower, upper, metric=metric) for workload in ('exact', 'short', 'web'))


def sensitivity_rows(profiles, stem, names, baseline='rapid_inline'):
    for optimization, machine, label in configurations():
        profile = profiles[profile_id(stem, machine, optimization)]
        for name in sorted(names):
            yield [label + ' / -' + optimization, f'`{name}`', *[layout.percent(aggregate(profile, name, baseline, metric))
                for metric in POLICIES.values()]]


def range_rows(profiles):
    for optimization, machine, label in configurations():
        profile = profiles[profile_id('registry', machine, optimization)]
        for name in sorted(FINALISTS):
            ranges = [layout.ratio(profile, name, 'rapid_inline', 'exact', low, high)
                      for low, high in ((1, 16), (17, 32), (33, 64), (65, 512), (513, 4096), (8192, 1048576))]
            yield [label + ' / -' + optimization, f'`{name}`', *[layout.percent(v) for v in ranges]]


def workload_rows(profiles):
    for optimization, machine, label in configurations():
        profile = profiles[profile_id('registry', machine, optimization)]
        for name in sorted(FINALISTS):
            yield [label + ' / -' + optimization, f'`{name}`',
                   *[layout.percent(layout.ratio(profile, name, 'rapid_inline', workload))
                     for workload in ('exact', 'short', 'web')], layout.percent(aggregate(profile, name))]


def optimization_change(profiles, machine, name):
    old = profiles[profile_id('registry', machine, 'O2')]['algorithms'][name]
    new = profiles[profile_id('registry', machine, 'O3')]['algorithms'][name]
    ratios = []
    for workload in ('exact', 'short', 'web'):
        reference = {p['bytes']: p['cpu_ns'] for p in old[workload]}
        ratios.append(statistics.geometric_mean(p['cpu_ns'] / reference[p['bytes']] for p in new[workload]
            if workload != 'exact' or p['bytes'] in layout.CORE_SIZES))
    return statistics.geometric_mean(ratios)


def timing_rows():
    for stem in STEMS:
        for optimization, machine, _ in configurations():
            name = profile_id(stem, machine, optimization)
            entry = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            seconds = (datetime.fromisoformat(entry['completed']) - datetime.fromisoformat(entry['started'])).total_seconds()
            yield [f'`{name}`', str(manifest(stem)['cases']), '11', f'{seconds:.1f} s']


def write_csv(destination, name, profile, meta):
    fields = ('bytes', 'cpu_ns', 'gib_per_second', 'cpu_best3_ns', 'cpu_best5_ns', 'cpu_best7_ns', 'cpu_best9_ns',
              'mean_cpu_ns', 'median_cpu_ns', 'gib_best3_per_second', 'gib_best5_per_second', 'gib_best7_per_second',
              'gib_best9_per_second', 'mean_gib_per_second', 'median_gib_per_second', 'cpu_cv')
    # Plain CSV parts remain independently usable and below the repository's
    # 500 KiB artifact cap. Rows are complete; no length or observation is dropped.
    header = ['algorithm', 'bits', 'workload', *fields]
    files = []
    for workload in ('exact', 'short', 'web'):
        part = 0
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header)

        def save():
            nonlocal part, stream, writer
            filename = f'{name}-{workload}-{part:02}.csv'
            (destination / filename).write_text(stream.getvalue())
            files.append(filename)
            part += 1
            stream = io.StringIO(newline='')
            writer = csv.writer(stream, lineterminator='\n')
            writer.writerow(header)

        for algorithm, workloads in profile['algorithms'].items():
            for point in workloads[workload]:
                if stream.tell() > 430 * 1024:
                    save()
                writer.writerow([algorithm, meta[algorithm]['bits'], workload, *(point[f] for f in fields)])
        save()
    return files


def plot(destination, profile, name, algorithms, kind, baseline='rapid_inline', highlight='fambo_next6'):
    workload, metric, lower, upper = {
        'relative': ('exact', 'cpu_ns', 1, 1048576),
        'loop': ('exact', 'cpu_ns', 512, 4096),
        'medium': ('exact', 'cpu_ns', 17, 64),
        'bulk': ('exact', 'gib_per_second', 8192, 1048576),
        'web': ('web', 'gib_per_second', 1, 4096),
    }[kind]
    ref = {p['bytes']: p[metric] for p in profile['algorithms'][baseline][workload]}
    values = {algo: {str(p['bytes']): {'best': 100 * p[metric] / ref[p['bytes']]
        if kind in ('relative', 'loop') else p[metric]} for p in profile['algorithms'][algo][workload]
        if lower <= p['bytes'] <= upper} for algo in algorithms}
    support.REPORT._svg_plot(path=str(destination / (name + '-' + kind + '.svg')),
        data=values, algos=algorithms, title=profile['label'],
        subtitle=f'Mean best 7/11; {baseline} = 100%; lower uses less CPU' if kind in ('relative', 'loop')
            else 'Mean best 7/11; lower uses less CPU' if metric == 'cpu_ns'
            else 'Mean highest 7/11; higher processes more bytes per second',
        y_label='Relative CPU (%)' if kind in ('relative', 'loop') else 'CPU ns / hash' if metric == 'cpu_ns'
            else 'GiB / second', x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)',
        linear_y=True, palette=(*support.COLORS, '#a06930'), highlight=highlight)


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    profiles = load_profiles()
    names = sorted({name for profile in profiles.values() for name in profile['algorithms']})
    meta = metadata(names)
    doc = ['# Fresh eleven-sample hash measurements', '',
        '[Complete registry viewer](visualizer.html) · [Constant-placement viewer](constants.html) · '
        '[Preconstructed string-view viewer](views.html)', '',
        '## Findings', '',
        'At -O2, Next6 and Next7 use less aggregate CPU than forced-inline rapid on all three registry profiles '
        'under all six summaries. This does not make either faster at every exact length. The caller '
        'profile changes the gaps substantially; constant placement produces smaller, compiler-dependent effects.', '',
        support.table(['Implementation', 'Optimization', *MACHINES.values()], [[f'`{name}`', '-' + optimization,
            *[layout.percent(aggregate(profiles[profile_id('registry', machine, optimization)], name)) for machine in MACHINES]]
            for name in ('fambo_api', 'fambo_next5_u1', 'fambo_next5_u4', 'fambo_next6', 'fambo_next7',
                         'tembo5_inline', 'tembo5_lean_short') for optimization in OPTIMIZATIONS]), '',
        'Values are provisional best-7/11 aggregate CPU relative to forced-inline rapid; negative uses less CPU. '
        'Exact, Short and Web receive equal weight. The complete estimator and length-range tables follow.', '',
        'Next6 on M5, separated by workload. Exact uses all 72 core lengths through 1 MiB; Short and Web '
        'each use their nine mixtures. The viewer ranks the selected workload and range, not this combined score.', '',
        support.table(['Optimization', 'Exact CPU', 'Short CPU', 'Web CPU', 'Overall CPU'], [[
            '-' + optimization, *[layout.percent(layout.ratio(profiles[profile_id('registry', 'macos', optimization)],
                'fambo_next6', 'rapid_inline', workload)) for workload in ('exact', 'short', 'web')],
            layout.percent(aggregate(profiles[profile_id('registry', 'macos', optimization)], 'fambo_next6'))]
            for optimization in OPTIMIZATIONS]), '',
        'At -O2, literal entry locals show a small Fambo improvement across the measured profiles, but external-table '
        'placement has no common win. Tembo5 entry-local results change direction with caller and compiler. '
        'The [constant-loading breakdown](CONSTANT_LOADS.md) records the actual placement, repeated loads '
        'and stack accesses in the measured assembly. No public implementation or default changes.', '',
        '## Measurement protocol', '',
        '- M5 Pro / Clang 23.1.5; Zen5 / GCC 15.2 and Clang 23.1.7. Cached toolchains; generic `-O2` and `-O3`; '
        'Google Benchmark 1.10.0; exceptions disabled; constant seed 5381. Application translation units use matched -O2 and -O3; the cached benchmark library is identical.',
        '- Eleven repetitions for every case, with randomized interleaving across the complete benchmark registry. '
        'The minimum per-repetition duration remains 0.005 s. Increasing nine to eleven increases timed sampling '
        'by 22.2%; calibration, process setup and archival affect elapsed time separately.',
        '- Best 7/11 is provisional. CPU uses the mean lowest seven CPU observations; throughput uses the mean '
        'highest seven throughput observations. The viewer selects average best 3/5/7/9 or all 11. The tables also retain the median. The sensitivity table uses best 3/11, 5/11, 7/11, 9/11, mean 11/11 '
        'and median 11/11 from the same raw samples. CPU and throughput can select different repetitions.',
        '- All eleven observations remain archived. Prime sample counts are a scheduling choice, not a statistical '
        'guarantee. This is a performance experiment; no confidence interval or significance claim is inferred '
        'from selecting the fastest observations.',
        '- Google Benchmark shuffles using `std::random_device` and `std::mt19937`; version 1.10.0 exposes '
        'no shuffle seed. Output groups repetitions by case; it does not preserve a global execution trace '
        'or paired round structure. Commands, compiler and binary fingerprints, source snapshots and timestamps '
        'are retained per capture.',
        '- Builds, differential checks and browser checks finish before timing on each host. Captures run serially; '
        'code-generation extraction follows the final timed run. Historical 3/9 captures retain their original '
        'policy and remain separate.', '',
        '## Fresh registry results', '',
        'Aggregate CPU relative to forced-inline rapid. Negative uses less CPU. Each comparison uses entries '
        'measured together. Exact, Short and Web receive equal weight; exact uses the established 72 core sizes '
        'through 1 MiB. Machine/compiler profiles stay separate.', '',
        '### Workload scores', '',
        'The viewer ranks the displayed workload and lengths. The overall column below instead gives Exact, '
        'Short and Web equal weight. A candidate can lose Exact on M5 and still win that combined score. '
        'These summaries use best 7/11; the viewer selector applies the chosen mean to every curve and its baseline.', '',
        support.table(['Profile', 'Implementation', 'Exact CPU', 'Short CPU', 'Web CPU', 'Overall CPU'],
            list(workload_rows(profiles))), '',
        '### Optimization change', '',
        'CPU at -O3 relative to the same algorithm at -O2, using best 7/11 and the same overall weighting. '
        'Negative uses less CPU. Optimization levels are separate captures; these cross-capture changes can '
        'include run noise. Algorithm-versus-rapid scores compare entries timed in the same executable.', '',
        support.table(['Implementation', *MACHINES.values()], [[f'`{name}`',
            *[layout.percent(optimization_change(profiles, machine, name)) for machine in MACHINES]]
            for name in sorted((*FINALISTS, 'rapid_inline'))]), '',
        '### Averaging sensitivity', '',
        support.table(['Profile', 'Implementation', 'Best 3/11', 'Best 5/11', 'Best 7/11', 'Best 9/11', 'Mean 11/11', 'Median 11/11'],
            list(sensitivity_rows(profiles, 'registry', FINALISTS))), '',
        'CPU by exact-length range, relative to forced-inline rapid, using the provisional best 7/11 '
        'estimator and core lengths. These ranges retain local losses that an overall aggregate can hide.', '',
        support.table(['Profile', 'Implementation', '1–16 B', '17–32 B', '33–64 B', '65–512 B', '513–4096 B', '8 KiB–1 MiB'],
            list(range_rows(profiles))), '',
        '## Constant placement', '',
        'Both families retain their exact established hash values. Four source layouts change the placement '
        'of data-word XOR constants: `lit` uses compile-time constants at each use; `entry` copies those '
        'constants into locals at function entry; `table` reads the same immutable external table at use; '
        '`table_entry` loads that table into entry locals. The table is a separate translation unit without LTO. '
        'No volatile access or assembly barrier forces loads. Seed expansion and prefix/lane salts remain unchanged. '
        'Actual assembly determines whether the compiler folds, hoists, duplicates or defers the constants.', '',
        'Each family compares with its literal-placement control, isolating constant placement within the same '
        'kernel structure. The original FamboNext6 and lean-short Tembo5 remain separate measured controls. '
        'The dense experiment measures every exact length 1–256, additional boundaries and sizes through 1 MiB, '
        'plus the same 18 Short/Web mixtures.', '']
    for prefix, baseline in (('f6_', 'f6_c_lit'), ('t5_', 't5_c_lit')):
        doc += [support.table(['Profile', 'Implementation', 'Best 3/11', 'Best 5/11', 'Best 7/11', 'Best 9/11', 'Mean 11/11', 'Median 11/11'],
            list(sensitivity_rows(profiles, 'constants', [n for n in CONSTANTS if n.startswith(prefix)], baseline))), '']
    doc += ['## Caller profile', '',
        'The registry and constants profiles convert owned `std::string` inputs to `std::string_view` '
        'inside the timed loop. The views profiles preconstruct views before timing, retaining the same bytes, '
        'seed and mixture sequence. They are separate caller experiments; no per-size minimum is selected '
        'between them. C++ declaration placement is not evidence of runtime load placement.', '',
        support.table(['Profile', 'Implementation', 'Best 3/11', 'Best 5/11', 'Best 7/11', 'Best 9/11', 'Mean 11/11', 'Median 11/11'],
            list(sensitivity_rows(profiles, 'views', ('fambo_api', 'fambo_next6', 'tembo5_inline', 'tembo5_lean_short')))), '',
        '## Evidence and reproduction', '',
        '- `captures/`: complete raw shards, source snapshots, commands, fingerprints, timing context and per-capture elapsed time.',
        '- `proofs/`: 787,008 inputs per constant layout and compiler; lengths 0–4096, three patterns, '
        'four seeds, all 16 alignments and large buffers through 1 MiB. Compile-time and runtime regression '
        'tests use twenty representative inputs in the standalone workspace.',
        '- `codegen/`: exact and mixed benchmark assembly from the measured executables, including native 128-bit entries. '
        'Instruction totals cover complete benchmark functions; they are not hot-loop operation counts.',
        '- No public defaults, hash values or production implementation change. Existing actual-source quality '
        'records remain authoritative; output-equivalent layouts inherit their identity through differential checks.',
        '- MBO code uses Apache-2.0. Existing reference algorithms retain their recorded licenses and notice '
        'requirements, including rapid’s MIT notice. No reference implementation or constants are copied into MBO candidates.',
        '- Viewer curves and exports round each metric at a shared per-point unit to at most five significant digits and four decimal places. Complete CSVs retain nine decimal places; raw observations are unchanged. All selectable means are embedded in each offline HTML; no data fetch or runtime library is required.',
        '- Regenerate with `python3 mbo/hash/measurements/hash_remeasure_20261231/generate_report.py`. '
        'Generated charts show selected contenders; viewers retain every measured entry and metadata filter. '
        'CSV parts retain all exact sizes, both mixtures, all selectable means, the median and sample CPU variation.', '',
        'Elapsed capture time includes source archival, calibration, timing and raw-output compression; '
        'it excludes the separately completed compiler builds and correctness probes. It is not the '
        'sum of minimum timed sample durations.', '',
        support.table(['Capture', 'Cases', 'Samples per case', 'Elapsed capture time'], list(timing_rows())), '',
        '## Charts and complete CSVs', '']
    index = {}
    for name, profile in profiles.items():
        files = write_csv(destination, name, profile, meta)
        index[name] = files
        algorithms = [n for n in ('fambo_api', 'fambo_inline', 'fambo_next6', 'fambo_next7',
                                  'tembo5_inline', 'tembo5_lean_short', 'rapid_inline') if n in profile['algorithms']]
        for kind in ('relative', 'medium', 'bulk', 'web'):
            plot(destination, profile, name, algorithms, kind)
        doc += ['### ' + profile['label'], '', f'![Relative CPU]({name}-relative.svg)', '',
            f'[Medium latency]({name}-medium.svg) · [Bulk throughput]({name}-bulk.svg) · '
            f'[Web throughput]({name}-web.svg)', '',
            ' · '.join(f'[{Path(f).stem}]({f})' for f in files), '']
        if name.startswith(('constants-', 'views-')):
            for family in ('f6', 't5'):
                candidates = [n for n in CONSTANTS if n.startswith(family + '_')]
                baseline = family + '_c_lit'
                for kind in ('relative', 'medium'):
                    plot(destination, profile, name + '-' + family, candidates, kind, baseline, family + '_c_entry')
                doc += [f'![{family} constant-placement CPU]({name}-{family}-relative.svg)', '',
                        f'[{family} 17–64-byte detail]({name}-{family}-medium.svg)', '']
    (destination / 'csv-index.json').write_text(json.dumps(index, indent=2) + '\n')
    (destination / 'README.md').write_text('\n'.join(doc))
    for stem in STEMS:
        text = viewer.html(viewer_data(profiles, stem), compact_markup=True)
        if len(text.encode()) >= 500 * 1024:
            raise ValueError(stem + ' viewer exceeds artifact limit')
        (destination / ('visualizer.html' if stem == 'registry' else stem + '.html')).write_text(text)
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
