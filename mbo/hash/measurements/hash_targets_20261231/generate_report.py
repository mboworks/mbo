# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Render explicit ISA/CPU-target measurements without pooling target profiles."""

import argparse
import copy
import importlib.util
import json
import lzma
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
spec = importlib.util.spec_from_file_location('target_fresh_report', ROOT.parent / 'hash_remeasure_20261231/generate_report.py')
fresh = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fresh)
layout, support, viewer = fresh.layout, fresh.support, fresh.viewer
MACHINES = fresh.MACHINES
OPTIMIZATIONS = ('O2', 'O3')
TARGETS = {'macos': ('apple-m1', 'apple-m5'),
           'linux-gcc': ('x86-64-v1', 'x86-64-v2', 'x86-64-v3', 'x86-64-v4'),
           'linux-clang': ('x86-64-v1', 'x86-64-v2', 'x86-64-v3', 'x86-64-v4')}
PAGES = {'apple-m1': 'visualizer.html', 'x86-64-v1': 'visualizer.html',
         'apple-m5': 'advanced.html', 'x86-64-v2': 'advanced.html',
         'x86-64-v3': 'v3.html', 'x86-64-v4': 'v4.html'}
SELECTED = ('fambo_api', 'fambo_inline', 'fambo_next6', 'fambo_next7', 'tembo5_inline',
            'tembo5_lean_short', 'rapid_inline')


def profile_id(machine, target, optimization):
    return f'registry-{machine}-{target}-{optimization.lower()}'


def configurations():
    for machine, targets in TARGETS.items():
        for target in targets:
            for optimization in OPTIMIZATIONS:
                yield machine, target, optimization


def target_flag(target):
    return '-mcpu=' + target if target.startswith('apple-') else '-march=' + ('x86-64' if target == 'x86-64-v1' else target)


def load_profiles():
    matrix = fresh.manifest('registry')
    profiles = {}
    code_sources = None
    compilers, libraries = {}, {}
    for machine, target, optimization in configurations():
        name = profile_id(machine, target, optimization)
        provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
        if not provenance.get('completed'):
            raise ValueError('capture incomplete: ' + name)
        command = provenance['compile_command']
        if [arg for arg in command if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz', '-Ofast')] != ['-' + optimization]:
            raise ValueError('incorrect optimization: ' + name)
        if [arg for arg in command if arg.startswith(('-march=', '-mcpu='))] != [target_flag(target)]:
            raise ValueError('incorrect explicit target: ' + name)
        if any(arg in command for arg in ('-flto', '-Ofast', '-ffast-math')):
            raise ValueError('unmatched compilation policy: ' + name)
        if provenance['machine'] != ('arm64' if machine == 'macos' else 'x86_64'):
            raise ValueError('incorrect physical architecture: ' + name)
        with lzma.open(ROOT / 'captures' / (name + '.sources.json.xz'), 'rt') as stream:
            sources = json.load(stream)
        current = {key: value for key, value in sources.items() if key.endswith(('.h', '.cc', '.cc.in'))}
        if code_sources is None:
            code_sources = current
        if current != code_sources:
            raise ValueError('targets used different C++ sources: ' + name)
        for key, text in current.items():
            if (REPO / key).read_text() != text:
                raise ValueError('measured source changed: ' + key)
        if machine in compilers and compilers[machine] != provenance['compiler_sha256']:
            raise ValueError('compiler changed within target matrix')
        if machine in libraries and libraries[machine] != provenance['link_inputs']:
            raise ValueError('benchmark library changed within target matrix')
        compilers[machine], libraries[machine] = provenance['compiler_sha256'], provenance['link_inputs']
        label = MACHINES[machine] + ' / ' + target + ' / -' + optimization
        profile = support.load_profile(ROOT / 'captures', name, matrix['algorithms'], label,
                                       exact_count=len(matrix['exact_sizes']))
        if (profile['aggregation']['repetitions'], profile['aggregation']['kept']) != (11, 7):
            raise ValueError('unexpected sampling policy')
        if profile['context']['library_version'] != '1.10.0':
            raise ValueError('unexpected benchmark library version')
        for workloads in profile['algorithms'].values():
            if [point['bytes'] for point in workloads['exact']] != matrix['exact_sizes']:
                raise ValueError('target length matrix differs')
        profile.update(architecture=target, optimization=optimization, maximum_bytes=1048576,
                       profile_family=profile_id(machine, TARGETS[machine][0], 'O2'),
                       selector_label=MACHINES[machine])
        profiles[name] = profile
    return profiles


def viewer_data(profiles):
    data = fresh.viewer_data(profiles, 'registry')
    data.update(title='Hash comparisons · explicit CPU targets',
        default_profile=profile_id('macos', 'apple-m1', 'O2'),
        default_selected=list(SELECTED),
        profile_aliases={**{machine + '-all': profile_id(machine, targets[0], 'O2')
            for machine, targets in TARGETS.items()},
            **{fresh.profile_id('registry', machine, optimization): profile_id(machine, targets[0], optimization)
               for machine, targets in TARGETS.items() for optimization in OPTIMIZATIONS}},
        architecture_labels={target: target for targets in TARGETS.values() for target in targets},
        profile_groups=[{'label': 'Physical machine / compiler', 'profiles': [
            profile_id(machine, targets[0], 'O2') for machine, targets in TARGETS.items()]}],
        scope_note='Explicit compiler targets: apple-m1/apple-m5 on the physical M5 Pro; '
            'x86-64-v1/v2/v3/v4 on the physical Zen5, with GCC and Clang. Separate -O2 and -O3 captures. '
            'All 59 entries, 72 exact lengths through 1 MiB and 18 Short/Web mixtures per profile. '
            'Eleven randomized interleaved repetitions; mean best 3/5/7/9 or all 11. '
            'CPU uses the lowest observations; throughput uses the highest. Both rapid facades are remeasured. '
            'Inputs are owned strings converted to views inside the timed-loop source. '
            'CPU target changes navigate between adjacent self-contained offline HTML files while preserving the comparison.',
        quality_note='Recorded quality, licenses, notices, widths and capabilities remain attached to each identity. '
            'Target selection changes compiler settings, not the physical timing machine. No default or hash identity changes.')
    return data


def viewer_shards(data, prefix=''):
    """Keep every sample mean and standalone offline operation below 500 KiB/file."""
    result = {}
    for page in dict.fromkeys(PAGES[profile['architecture']] for profile in data['profiles'].values()):
        selected = {name for name, profile in data['profiles'].items() if PAGES[profile['architecture']] == page}
        shard = copy.deepcopy(data)
        shard['default_profile'] = data['default_profile'] if data['default_profile'] in selected else next(
            name for name in data['profiles'] if name in selected)
        shard['profile_routes'] = {name: prefix + PAGES[profile['architecture']] for name, profile in data['profiles'].items()}
        for name, profile in list(shard['profiles'].items()):
            if name not in selected:
                shard['profiles'][name] = {key: value for key, value in profile.items()
                    if key not in ('sample_encoding', 'point_sizes', 'rate_predictors', 'context', 'binary_sha256', 'algorithms')}
                shard['profiles'][name].update(deferred=True,
                    algorithms={algorithm: True for algorithm in profile['algorithms']})
        text = viewer.html(shard, compact_markup=True)
        if len(text.encode()) >= 500 * 1024:
            raise ValueError('viewer shard exceeds artifact limit: ' + page)
        result[prefix + page] = text
    return result


def summary_rows(profiles):
    for machine, target, optimization in configurations():
        profile = profiles[profile_id(machine, target, optimization)]
        yield [MACHINES[machine], f'`{target}`', '-' + optimization,
               *[layout.percent(fresh.aggregate(profile, name)) for name in SELECTED]]


def target_ratio(current, reference, algorithm):
    ratios = []
    for workload in ('exact', 'short', 'web'):
        baseline = {point['bytes']: point['cpu_ns'] for point in reference['algorithms'][algorithm][workload]}
        ratios.append(statistics.geometric_mean(point['cpu_ns'] / baseline[point['bytes']]
            for point in current['algorithms'][algorithm][workload]
            if workload != 'exact' or point['bytes'] in layout.CORE_SIZES))
    return statistics.geometric_mean(ratios)


def loop_layout_rows(profiles):
    for machine, target, optimization in configurations():
        profile = profiles[profile_id(machine, target, optimization)]
        values = []
        for lanes in (6, 7):
            one, four = f'fambo{lanes}_u1', f'fambo_next{lanes}'
            values += [layout.percent(fresh.aggregate(profile, one, four)),
                layout.percent(layout.ratio(profile, one, four, 'exact', 8192, 1048576,
                                            metric='gib_per_second'))]
        yield [MACHINES[machine], f'`{target}`', '-' + optimization, *values]


def target_impact(profiles, algorithms):
    sections = []
    for machine, targets in TARGETS.items():
        for optimization in OPTIMIZATIONS:
            baseline = profiles[profile_id(machine, targets[0], optimization)]
            sections += ['### ' + MACHINES[machine] + ' / -' + optimization, '',
                support.table(['Algorithm', *targets], [[f'`{algorithm}`', *[
                    layout.percent(target_ratio(profiles[profile_id(machine, target, optimization)], baseline, algorithm))
                    for target in targets]] for algorithm in algorithms]), '']
    return sections


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    profiles = load_profiles()
    meta = fresh.metadata(fresh.manifest('registry')['algorithms'])
    index = {}
    document = ['# Explicit CPU-target hash measurements', '',
        '[Interactive comparison](visualizer.html) · [Lane-specific experiments](../lane_hybrids_20261231/README.md)', '',
        '## Measured targets', '',
        support.table(['Physical machine', 'Compiler', 'Compiler targets', 'Optimization'], [
            ['Apple M5 Pro', 'Clang 23.1.5', '`apple-m1`, `apple-m5`', '`-O2`, `-O3`'],
            ['AMD Zen5', 'GCC 15.2, Clang 23.1.7', '`x86-64-v1`, `x86-64-v2`, `x86-64-v3`, `x86-64-v4`', '`-O2`, `-O3`']]), '',
        'Apple M1 targeting is measured on the M5 Pro; this report contains no measurements from physical M1 hardware. '
        'Apple builds use `-mcpu=apple-m1` or `-mcpu=apple-m5`. Linux v1 uses `-march=x86-64`; '
        'v2/v3/v4 use the corresponding `-march=x86-64-vN`. There is no additional `-mtune`, LTO, '
        '`-Ofast`, or fast-math option. Drogon reports support for v2, v3 and v4.', '',
        'The application translation units use the selected target and optimization level. Each host reuses '
        'the same cached Google Benchmark 1.10.0 static library across its target matrix; its fingerprint '
        'is retained in every capture. All compilers and dependencies are reused from existing local caches.', '',
        '## Value-equivalent controls', '',
        'The following entries preserve the same hash values while changing access or implementation layout. '
        'The retained cross-target probe checks these relationships on twenty representative inputs per entry.', '',
        support.table(['Measured entries', 'Value identity', 'Variation'], [
            ['`fambo`, `fambo_api`, `fambo_inline`', 'Captured Fambo implementation', 'Descriptor, public facade and forced-inline wrapper'],
            ['`fambo_next5_u1`, `fambo_next5_u4`', 'FamboNext5', 'Bulk unrolling'],
            ['`fambo6_u1`, `fambo_next6`', 'FamboNext6', 'Bulk unrolling'],
            ['`fambo7_u1`, `fambo_next7`', 'FamboNext7', 'Bulk unrolling'],
            ['`tembo4_inline`', '`tembo_4_4_X`', 'Forced-inline XOR-reduction kernel'],
            ['`tembo5_end_bulk`, `tembo5_end_large`, `tembo5_flat_u1`, `tembo5_inline`, '
             '`tembo5_lean_short`, `tembo5_outline_bulk`, `tembo5_preload_final`', '`tembo_5_4`',
             'Multiply reduction; loader, loop, layout and inlining controls'],
            ['`tembo7_inline`', '`tembo_7_4_X`', 'Forced-inline XOR-reduction kernel']]), '',
        '## Aggregate CPU relative to forced-inline rapid', '',
        'Negative uses less CPU. Exact, Short and Web receive equal weight; Exact uses the established 72 '
        'lengths through 1 MiB. These are means of the lowest seven of eleven CPU observations. '
        'The viewer selects the average best 3/5/7/9 or all eleven, with matched baselines in every profile. '
        'No minimum is selected across targets, compilers or optimization levels.', '',
        support.table(['Physical machine / compiler', 'CPU target', 'Optimization', *SELECTED], list(summary_rows(profiles))), '',
        '## Output-preserving bulk loop layouts', '',
        'The one-window controls retain the corresponding six- or seven-lane hash values. '
        'CPU is relative to the four-window entry, with Exact, Short and Web equally weighted; '
        'negative uses less CPU. Bulk throughput uses 8 KiB–1 MiB; positive processes more bytes '
        'per second. All entries are measured together in each capture, using best 7/11 means. '
        'Changing bulk unrolling can also change generated code outside the bulk loop. '
        'The viewer retains these controls as `fambo6_u1` and `fambo7_u1`.', '',
        support.table(['Physical machine / compiler', 'CPU target', 'Optimization',
            '6-lane U1 CPU', '6-lane U1 bulk', '7-lane U1 CPU', '7-lane U1 bulk'],
            list(loop_layout_rows(profiles))), '',
        '## Compiler-target impact', '',
        'CPU relative to the same implementation at the lowest target on each physical host, '
        'with Exact, Short and Web equally weighted. Negative uses less CPU. '
        'These comparisons span separate captures and can include run variation.', '',
        *target_impact(profiles, SELECTED),
        '[All algorithms by compiler target](TARGETS.md)', '',
        '## Protocol and retained evidence', '',
        '- Twenty separate configurations; all 59 algorithms, 72 exact sizes and 18 mixed cases in each. '
        'Both ordinary rapidhash and the forced-inline rapid control are measured anew in every executable.',
        '- Eleven randomized interleaved repetitions; 0.005 s minimum per repetition, seed 5381, '
        'exceptions disabled, C++23. All raw observations, sources, commands, timestamps and fingerprints '
        'remain in `captures/`. CPU selects the lowest observations; throughput independently selects the highest.',
        '- The timed-loop source converts owned `std::string` inputs to `std::string_view`. '
        'The [preconstructed-view experiment](../hash_remeasure_20261231/README.md#caller-profile) '
        'retains its separate default-target measurements. The compiler controls actual metadata loads and hoisting.',
        '- Builds and differential checks finish before timings on each host. Timings run serially. '
        'M5 measurements were restarted in full after the user declared the host free; interrupted captures are excluded.',
        '- Target and optimization comparisons use separate captures and can include run variation. '
        'Algorithm-versus-rapid comparisons use the same executable and interleaved capture. '
        'Fastest-observation summaries do not establish statistical significance.',
        '- The source registry and all C++ implementation headers match across profiles. Compiler and '
        'benchmark-library fingerprints match within each machine/compiler family. '
        'The associated lane study checks 787,008 inputs per implementation in all twenty configurations.',
        '- Four adjacent HTML files retain all sample means and work from `file://` without a server or '
        'data fetch. Changing CPU targets may navigate to an adjacent file. Keep the four files together '
        'for offline use. Bookmarks, algorithms, averaging, ranges, baseline and highlight survive navigation.',
        '- The [data-format size comparison](DATA_FORMATS.md) records equal-precision compressed-column '
        'and SQLite payloads with gzip and zstd. It does not add a browser dependency.',
        '- Viewer values retain the established five-significant-digit/four-decimal display precision. '
        'CSV parts retain nine decimal places. Every generated artifact remains below 500 KiB.',
        '- Algorithm quality, licensing and notices remain those recorded for each implementation. '
        'MBO candidates remain experimental; no production algorithm, hash value or default changes.', '',
        'Regenerate with `python3 mbo/hash/measurements/hash_targets_20261231/generate_report.py`.', '',
        '## Charts and complete CSVs', '']
    for name, profile in profiles.items():
        files = fresh.write_csv(destination, name, profile, meta)
        index[name] = files
        for kind in ('relative', 'medium', 'bulk', 'web'):
            fresh.plot(destination, profile, name, list(SELECTED), kind)
        document += ['### ' + profile['label'], '', f'![Relative CPU]({name}-relative.svg)', '',
            f'[17–64-byte CPU]({name}-medium.svg) · [Bulk throughput]({name}-bulk.svg) · '
            f'[Web throughput]({name}-web.svg)', '', ' · '.join(f'[{Path(file).stem}]({file})' for file in files), '']
    (destination / 'README.md').write_text('\n'.join(document))
    (destination / 'TARGETS.md').write_text('\n'.join([
        '# Compiler-target impact for every measured algorithm', '',
        'CPU relative to the same algorithm at `apple-m1` or `x86-64-v1`, with the same optimization '
        'level on the same physical host. Negative uses less CPU. Exact, Short and Web receive equal '
        'weight. Target comparisons span separate captures; they do not establish statistical significance.', '',
        *target_impact(profiles, sorted(meta))]))
    (destination / 'csv-index.json').write_text(json.dumps(index, indent=2) + '\n')
    for name, text in viewer_shards(viewer_data(profiles)).items():
        (destination / name).write_text(text)
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
