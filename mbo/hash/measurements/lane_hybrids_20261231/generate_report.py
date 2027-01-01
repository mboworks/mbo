# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Report per-lane constant loading and rejected multiplication-free recurrences."""

import argparse
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
spec = importlib.util.spec_from_file_location('lane_target_report', ROOT.parent / 'hash_targets_20261231/generate_report.py')
targets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(targets)
codegen_spec = importlib.util.spec_from_file_location('lane_codegen_report', ROOT / 'codegen_report.py')
codegen = importlib.util.module_from_spec(codegen_spec)
codegen_spec.loader.exec_module(codegen)
fresh, layout, support, viewer = targets.fresh, targets.layout, targets.support, targets.viewer
CONTROLS = ('rapidhash', 'rapid_inline', 'fambo_api', 'fambo_next6', 'fambo_next7',
            'tembo5_inline', 'tembo5_lean_short', 'f6_lane_control', 't5_lane_control')


def manifest(stem):
    return json.loads((ROOT / (stem + '_benchmark.manifest.json')).read_text())


def candidates(kind):
    return json.loads((ROOT / (kind + '_candidates.json')).read_text())


def configurations(stem):
    for machine, target, optimization in targets.configurations():
        if stem == 'screen' and machine != 'macos' and target not in ('x86-64-v1', 'x86-64-v4'):
            continue
        yield machine, target, optimization


def profile_id(stem, machine, target, optimization):
    return f'{stem}-{machine}-{target}-{optimization.lower()}'


def load_profiles(stem):
    matrix = manifest(stem)
    result = {}
    for machine, target, optimization in configurations(stem):
        name = profile_id(stem, machine, target, optimization)
        provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
        if not provenance.get('completed'):
            raise ValueError('incomplete lane capture: ' + name)
        command = provenance['compile_command']
        if [arg for arg in command if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz', '-Ofast')] != ['-' + optimization]:
            raise ValueError('wrong optimization: ' + name)
        if [arg for arg in command if arg.startswith(('-march=', '-mcpu='))] != [targets.target_flag(target)]:
            raise ValueError('wrong target: ' + name)
        label = targets.MACHINES[machine] + ' / ' + target + ' / -' + optimization
        profile = support.load_profile(ROOT / 'captures', name, matrix['algorithms'], label,
                                       exact_count=len(matrix['exact_sizes']))
        if (profile['aggregation']['repetitions'], profile['aggregation']['kept']) != (11, 7):
            raise ValueError('wrong sample policy')
        with lzma.open(ROOT / 'captures' / (name + '.sources.json.xz'), 'rt') as stream:
            sources = json.load(stream)
        for relative, text in sources.items():
            if relative.endswith(('.h', '.cc', '.cc.in')) and (REPO / relative).read_text() != text:
                raise ValueError('measured C++ source changed: ' + relative)
        for workloads in profile['algorithms'].values():
            if [point['bytes'] for point in workloads['exact']] != matrix['exact_sizes']:
                raise ValueError('wrong lane length matrix')
        profile.update(architecture=target, optimization=optimization, maximum_bytes=1048576,
                       profile_family=profile_id(stem, machine, targets.TARGETS[machine][0], 'O2'),
                       selector_label=targets.MACHINES[machine])
        result[name] = profile
    return result


def quality():
    provenance = json.loads((ROOT / 'quality/provenance.json').read_text())
    key = 'mbo/hash/measurements/lane_hybrids_20261231/lane_experiments.h'
    if provenance['candidate_sources'][key] != hashlib.sha256((ROOT / 'lane_experiments.h').read_bytes()).hexdigest():
        raise ValueError('quality tested different source')
    result = {}
    for entry in json.loads((ROOT / 'quality/screen-results.json').read_text()):
        failed = next((row for row in entry['results'] if row['returncode']), None)
        result[entry['candidate']] = {'quality': 'fail' if failed else 'unknown',
            'quality_label': 'FAIL focused ' + failed['family'] if failed else 'Focused checks pass; full qualification pending'}
    for entry in json.loads((ROOT / 'quality/full-results.json').read_text()):
        with lzma.open(ROOT / 'quality' / (entry['log'] + '.xz'), 'rt') as stream:
            parsed = support.REPORT._parse_smhasher(stream.read(), entry['returncode'])
        passed = parsed.get('verdict') == 'PASS' and (parsed.get('passed'), parsed.get('total')) == (188, 188)
        result[entry['candidate']] = {'quality': 'pass' if passed else 'fail',
            'quality_label': ('PASS' if passed else 'FAIL') + f" {parsed.get('passed')}/{parsed.get('total')}"}
    return result


def metadata(names):
    result = {}
    hybrids = {entry['name']: entry for entry in candidates('hybrid')}
    loads = {entry['name']: entry for entry in candidates('load')}
    verdicts = quality()
    bases = fresh.metadata({name for name in names if name not in hybrids and name not in loads
                            and name not in ('f6_lane_control', 't5_lane_control')}
                           | {'fambo_next6', 'tembo5_lean_short'})
    for name in names:
        if name in hybrids:
            family = 'fambo_next6' if name.startswith('f6_') else 'tembo5_lean_short'
            row = copy.deepcopy(bases[family])
            row.update(verdicts[name], group='hybrid_f6' if name.startswith('f6_') else 'hybrid_t5', starlark=False)
        elif name in loads or name in ('f6_lane_control', 't5_lane_control'):
            family = 'fambo_next6' if name.startswith('f6_') else 'tembo5_lean_short'
            row = copy.deepcopy(bases[family])
            row.update(group='lane_f6' if name.startswith('f6_') else 'lane_t5', starlark=False)
            row['quality_label'] += ' · identical ' + family + ' outputs'
        else:
            row = copy.deepcopy(bases[name])
        result[name] = row
    return result


def viewer_data(profiles, stem):
    names = manifest(stem)['algorithms']
    meta = metadata(names)
    labels = {**viewer.GROUPS, 'fambo': 'Fambo controls', 'tembo5_opt': 'Tembo5 controls',
        'lane_f6': 'FamboNext6 · per-lane constant placement', 'lane_t5': 'Tembo5 · per-lane constant placement',
        'hybrid_f6': 'FamboNext6 · rejected multiplication-free lanes',
        'hybrid_t5': 'Tembo5 · rejected multiplication-free lanes'}
    focus = ('f6_load_last1', 't5_load_last1') if stem == 'confirmation' else ('f6_arx_a1', 't5_arx_c1')
    selected = [name for name in ('fambo_next6', 'tembo5_lean_short',
                                 'f6_lane_control', 't5_lane_control', 'rapid_inline', *focus) if name in names]
    return {'title': 'Lane-specific hash experiments · ' + stem,
        'profiles': {name: fresh.payload.pack_profile(profile) for name, profile in profiles.items()},
        'algorithms': names, 'algorithm_metadata': meta,
        'sample_choices': ['3', '5', '7', '9', 'all'], 'default_best': 7,
        'maximum_bytes': 1048576, 'default_profile': profile_id(stem, 'macos', 'apple-m1', 'O2'),
        'default_bits': '64', 'default_baseline': 'rapid_inline', 'default_highlight': focus[0],
        'default_selected': selected,
        'groups': [{'id': group, 'label': labels.get(group, group), 'algorithms': sorted(
            name for name in names if meta[name]['group'] == group)} for group in dict.fromkeys(meta[name]['group'] for name in names)],
        'profile_groups': [{'label': 'Physical machine / compiler', 'profiles': [
            profile_id(stem, machine, targets.TARGETS[machine][0], 'O2') for machine in targets.MACHINES]}],
        'complete_profile_map': {profile_id(stem, machine, target, optimization): targets.profile_id(machine, target, optimization)
            for machine, target, optimization in configurations(stem)},
        'complete_viewer_path': '../hash_targets_20261231/visualizer.html',
        'selection_groups': {'tembo': [name for name in names if meta[name]['license'] == 'Apache-2.0'], 'references': names},
        'button_labels': {'tembo': 'MBO entries', 'references': 'All entries'},
        'scope_note': f"{len(names)} matched entries; {len(manifest(stem)['exact_sizes'])} exact sizes through 1 MiB and 18 mixtures. "
            'Explicit CPU targets and -O2/-O3; eleven randomized interleaved repetitions. '
            'Average best 3/5/7/9 or all 11. Apple M1 targeting is timed on the physical M5 Pro. '
            'CPU target selection navigates between adjacent self-contained HTML files. Hover a curve or legend to highlight it.',
        'quality_note': 'Per-lane constant loading preserves existing hash values. '
            'The twelve multiplication-free hybrids are rejected quality experiments; none passes 188/188. '
            'PASS-only excludes them. New values never inherit baseline quality. No production default changes.'}


def loading_rows(profiles, family):
    baseline = family + '_lane_control'
    original = 'fambo_next6' if family == 'f6' else 'tembo5_lean_short'
    names = [entry['name'] for entry in candidates('load') if entry['name'].startswith(family + '_')]
    for machine, target, optimization in configurations('confirmation'):
        profile = profiles[profile_id('confirmation', machine, target, optimization)]
        for name in names:
            yield [targets.MACHINES[machine], f'`{target}`', '-' + optimization, f'`{name}`',
                *[layout.percent(layout.ratio(profile, name, baseline, workload)) for workload in ('exact', 'short', 'web')],
                layout.percent(fresh.aggregate(profile, name, baseline)),
                layout.percent(fresh.aggregate(profile, name, original))]


def organization_rows(profiles):
    for machine, target, optimization in configurations('confirmation'):
        profile = profiles[profile_id('confirmation', machine, target, optimization)]
        for clone, original in (('f6_lane_control', 'fambo_next6'), ('t5_lane_control', 'tembo5_lean_short')):
            yield [targets.MACHINES[machine], f'`{target}`', '-' + optimization, f'`{clone}`', f'`{original}`',
                *[layout.percent(layout.ratio(profile, clone, original, workload)) for workload in ('exact', 'short', 'web')],
                layout.percent(fresh.aggregate(profile, clone, original))]


def hybrid_rows(profiles):
    verdicts = quality()
    for machine, target, optimization in configurations('screen'):
        profile = profiles[profile_id('screen', machine, target, optimization)]
        for entry in candidates('hybrid'):
            name = entry['name']
            baseline = ('f6' if name.startswith('f6_') else 't5') + '_lane_control'
            yield [targets.MACHINES[machine], f'`{target}`', '-' + optimization, f'`{name}`',
                verdicts[name]['quality_label'], layout.percent(fresh.aggregate(profile, name, baseline)),
                layout.percent(layout.ratio(profile, name, baseline, 'exact', 8192, 1048576, metric='gib_per_second'))]


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    confirmations, screens = load_profiles('confirmation'), load_profiles('screen')
    all_meta = metadata(manifest('screen')['algorithms'])
    verdicts = quality()
    if any(row['quality'] == 'pass' for row in verdicts.values()):
        raise ValueError('update the documented rejection conclusion before promoting a new value')
    document = ['# Per-lane constant loading and multiplication-free lanes', '',
        '[Output-preserving comparisons](visualizer.html) · [Rejected hybrid measurements](screens-visualizer.html) · '
        '[Complete CPU-target registry](../hash_targets_20261231/README.md) · [Measured loop code](CODEGEN.md) · '
        '[Constant-load placement](LOAD_PLACEMENT.md)', '',
        '## Implementations', '',
        '- FamboNext6 retains six bulk lanes, four-window unrolling, seed preparation, medium dispatch, '
        'tail, reduction and finalization. Tembo5 retains five lanes, one-window iteration, lean short loads '
        'and its original multiplication reduction and finalization.',
        '- Separate clone controls reproduce those kernels before changing any lane. Performance effects '
        'are compared with the matching clone; original entry points and both rapid facades remain measured controls.',
        '- Constant-placement masks read the existing immutable external table in the last one, two, three, '
        'or all bulk lanes. Only the data-word XOR constants use this mask. Lane initialization, other bulk lanes, '
        'short/medium paths, tails and finalization retain literal constants. '
        'The external table is linked from a separate translation unit without LTO. No volatile access forces loads.',
        '- Hybrid experiments replace the last one or two bulk-lane folded products with three add/rotate/XOR '
        'recurrences. The remaining lanes retain their existing multiplication. The existing MBO secret table, '
        'seed preparation, dispatch, lane reduction, tail and finalization remain unchanged. '
        'Each selected lane uses a compile-time rotation pair.', '',
        'Source: [lane_experiments.h](../../experimental/lane_hybrids_20261231/lane_experiments.h). For a selected lane, `x` is the first input word '
        'XOR its existing secret, `y` is the second input word, and `s` is the prior state. '
        'Rotations are `a = (23 + 6 * lane) % 64` and `b = (41 + 4 * lane) % 64`; '
        'lane arithmetic is resolved at compile time. The unchanged baseline update is `MUM(x, y ^ s)`.', '',
        support.table(['Recurrence', 'Selected-lane update'], [
            ['A', '`rotl(x + s, a) ^ y`'],
            ['B', '`rotl(x ^ s, a) + rotl(y + s, b)`'],
            ['C', '`r = y ^ rotl(s, b); (rotl(x + s, a) + r) ^ rotl(r, 17)`']]), '',
        '## Quality results', '',
        support.table(['Candidate', 'Changed lanes', 'Recurrence', 'Recorded quality'], [[
            f'`{entry["name"]}`', str(entry['changed_lanes']), chr(ord('A') + entry['recipe']), verdicts[entry['name']]['quality_label']]
            for entry in candidates('hybrid')]), '',
        'All twelve hybrids are rejected. Ten fail the focused checks. The two Tembo C variants pass '
        'those checks but each fails Sparse in the full actual-source run: 182/188. '
        'Their timings remain available to show the cost of these attempted replacements; they are not qualified alternatives. '
        'The original FamboNext6 and Tembo5 outputs remain unchanged and keep their existing qualification.', '',
        '## Organization controls', '',
        'The literal clone controls reproduce the original outputs while expressing the lane experiment '
        'through a separate implementation. Their own layout cost is measured before interpreting a load-policy change. '
        'Negative uses less CPU than the original entry measured in the same capture. Tables use best 7/11 '
        'means; Overall gives Exact (72 core lengths), Short and Web equal weight.', '',
        support.table(['Machine / compiler', 'CPU target', 'Optimization', 'Clone', 'Original',
            'Exact CPU', 'Short CPU', 'Web CPU', 'Overall CPU'], list(organization_rows(confirmations))), '',
        '## Per-lane constant-placement measurements', '',
        'CPU relative to each matching clone control; negative uses less CPU. Exact, Short and Web receive '
        'equal weight in Overall. Tables use the mean lowest seven of eleven CPU observations. '
        'Exact scores use the established 72 core lengths. The viewer also retains the additional boundary '
        'points and ranks the selected workload and range. '
        'The final column compares the load policy directly with the original FamboNext6 or lean-short Tembo5 '
        'entry in that same capture. This retains the clone organization cost. '
        'All selectable means and measured sizes remain in the viewer and CSVs. Source placement is not '
        'evidence that a load occurs there; the measured executables and disassembly establish generated behavior.', '']
    for family in ('f6', 't5'):
        document += ['### ' + ('FamboNext6' if family == 'f6' else 'Tembo5'), '',
            support.table(['Machine / compiler', 'CPU target', 'Optimization', 'Implementation',
                'Exact CPU', 'Short CPU', 'Web CPU', 'Overall vs clone', 'Overall vs original'], list(loading_rows(confirmations, family))), '']
    document += ['## Protocol and correctness', '',
        '- All twenty target/optimization/compiler configurations are measured for the nine controls and eight '
        'output-preserving load policies. Confirmation sizes include the 72 core lengths and additional '
        'dispatch/unroll boundaries, plus eighteen Short/Web mixtures.',
        '- The twenty-nine-entry screen additionally measures all twelve rejected hybrids on both Apple targets '
        'and Linux v1/v4, at -O2 and -O3 with both Linux compilers. No winner is chosen across separate captures.',
        '- Eleven randomized interleaved repetitions; 0.005 s minimum; seed 5381; C++23; exceptions disabled. '
        'CPU selects the lowest observations and throughput independently selects the highest. All observations remain archived.',
        '- The timed-loop source converts owned `std::string` inputs to `std::string_view`. '
        'Actual loads, inlining and constant hoisting remain compiler decisions, recorded in the measured assembly.',
        '- Differential probes check 787,008 inputs for each of 24 implementations in every requested configuration: '
        'all lengths 0–4096, sixteen alignments, four seeds, three byte patterns, plus large buffers through 1 MiB. '
        'Constant-loading variants and clone controls match existing outputs; hybrid outputs match across all compilers and targets. '
        'Standalone checks use twenty representative length/seed/alignment tuples per implementation.',
        '- Actual-source quality uses pinned cached SMHasher3 revision `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`. '
        'Both-endian verification fingerprints, source snapshots, focused logs, full logs and return codes remain in `quality/`.',
        '- Builds, probes, quality work and assembly extraction run outside each host’s timing intervals. '
        'Timings run serially. All M5 timings restart after the host became free; interrupted samples are excluded.',
        '- Apache-2.0 applies to MBO candidates. The measured rapid reference retains its existing MIT license and notice. '
        'No reference implementation or constants are copied into these candidates. No production default or hash identity changes.', '',
        '## Complete charts and CSVs', '']
    index = {}
    for stem, profiles in (('confirmation', confirmations), ('screen', screens)):
        for name, profile in profiles.items():
            files = fresh.write_csv(destination, name, profile, all_meta)
            index[name] = files
            for family in ('f6', 't5'):
                baseline = family + '_lane_control'
                entries = candidates('load' if stem == 'confirmation' else 'hybrid')
                algorithms = [baseline, *[entry['name'] for entry in entries if entry['name'].startswith(family + '_')]]
                for kind in ('relative', 'bulk'):
                    fresh.plot(destination, profile, name + '-' + family, algorithms, kind, baseline, algorithms[1])
            document += ['### ' + stem.title() + ' / ' + profile['label'], '',
                f'![FamboNext6 relative CPU]({name}-f6-relative.svg)', '',
                f'![Tembo5 relative CPU]({name}-t5-relative.svg)', '',
                f'[FamboNext6 bulk throughput]({name}-f6-bulk.svg) · '
                f'[Tembo5 bulk throughput]({name}-t5-bulk.svg)', '',
                ' · '.join(f'[{Path(file).stem}]({file})' for file in files), '']
    (destination / 'README.md').write_text('\n'.join(document))
    (destination / 'REJECTED.md').write_text('\n'.join(['# Rejected multiplication-free lane experiments', '',
        'All candidates in this table failed actual-source qualification. CPU values are relative to the '
        'matching clone control; negative uses less CPU. Bulk throughput uses 8 KiB–1 MiB; positive processes '
        'more bytes per second. Exact, Short and Web have equal weight in Overall CPU. Best 7/11 means.', '',
        support.table(['Machine / compiler', 'CPU target', 'Optimization', 'Candidate', 'Recorded quality',
            'Overall CPU', 'Bulk throughput'], list(hybrid_rows(screens)))]))
    (destination / 'csv-index.json').write_text(json.dumps(index, indent=2) + '\n')
    codegen.generate(ROOT, destination, support.table)
    for stem, profiles, prefix in (('confirmation', confirmations, ''), ('screen', screens, 'screens-')):
        data = viewer_data(profiles, stem)
        shards = targets.viewer_shards(data, prefix)
        for filename, text in shards.items():
            (destination / filename).write_text(text)
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
