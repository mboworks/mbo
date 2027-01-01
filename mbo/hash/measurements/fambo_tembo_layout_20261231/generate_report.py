# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate the dispatch/layout study from complete, immutable observations."""

import argparse
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / 'fambo_search_20261230'
SPEC = importlib.util.spec_from_file_location('layout_report_support', PREVIOUS / 'generate_report.py')
support = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(support)
VIEWER_SPEC = importlib.util.spec_from_file_location('layout_viewer_support', PREVIOUS / 'viewer_report.py')
viewer = importlib.util.module_from_spec(VIEWER_SPEC)
VIEWER_SPEC.loader.exec_module(viewer)
MACHINES = {'macos': 'M5 Pro / Clang 23.1.5', 'linux-gcc': 'Zen5 / GCC 15.2',
            'linux-clang': 'Zen5 / Clang 23.1.7'}
MODES = {'generic': 'constant seed 5381', 'zero': 'constant seed 0',
         'runtime': 'opaque seed 5381', 'reverse': 'independent reversed registration'}
RANGES = ((1, 16), (17, 32), (33, 64), (65, 512), (513, 4096), (8192, 1048576))
FAMILY = ((3, 4, False), (4, 4, True), (5, 4, False), (6, 4, False),
          (7, 4, True), (8, 8, True), (12, 8, True), (16, 8, True))
CANDIDATES = ('fambo_api', 'fambo_next6', 'fambo6_u1', 'fambo6_dispatch_u4', 'fambo_next7',
              'tembo5_api', 'tembo5_flat_u4', 'fambo_next5_u1', 'fambo_next5_u4')
SOURCE_KEYS = ('mbo/hash/hash_tembo.h',
               'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h',
               'mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h',
               'mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h',
               'mbo/hash/measurements/fambo_tembo_layout_20261231/masked_medium.h')
CORE_SIZES = frozenset(json.loads((ROOT / 'confirmation_benchmark.manifest.json').read_text())['core_sizes'])


def manifest(stem='confirmation_benchmark'):
    return json.loads((ROOT / (stem + '.manifest.json')).read_text())


def ratio(profile, name, baseline='fambo_next6', workload='exact', lower=1, upper=1048576,
          metric='cpu_ns', core=True):
    reference = {point['bytes']: point[metric] for point in profile['algorithms'][baseline][workload]}
    return statistics.geometric_mean(point[metric] / reference[point['bytes']]
        for point in profile['algorithms'][name][workload]
        if lower <= point['bytes'] <= upper and (not core or workload != 'exact' or point['bytes'] in CORE_SIZES))


def score(profile, name, baseline='fambo_next6', metric='cpu_ns'):
    return statistics.geometric_mean(ratio(profile, name, baseline, workload, metric=metric)
                                     for workload in ('exact', 'short', 'web'))


def percent(value):
    return f'{100 * (value - 1):+.2f}%'


def balanced(values):
    """Equal machine weight, with the two Zen5 compilers sharing its half."""
    return (values[0] * (values[1] * values[2]) ** 0.5) ** 0.5


def current_sources():
    repo = ROOT.parents[3]
    return {key: hashlib.sha256((repo / key).read_bytes()).hexdigest() for key in SOURCE_KEYS}


def qualification():
    directory = ROOT / 'quality'
    fingerprints = json.loads((directory / 'verification.json').read_text())
    records = json.loads((directory / 'full-results.json').read_text())
    result = {}
    for entry in records:
        text = support.evidence_text(directory / entry['log'])
        parsed = support.REPORT._parse_smhasher(text, entry['returncode'])
        result[entry['candidate']] = {**parsed, 'verification': fingerprints[entry['candidate']],
                                     'log': entry['log'] + '.xz'}
    expected = {'fambo_next5_u1', 'fambo_next5_u4', 'tembo5_flat_u1'}
    if set(result) != expected:
        raise ValueError('incomplete actual-source qualification set')
    provenance = json.loads((directory / 'provenance.json').read_text())
    with lzma.open(directory / 'candidate-sources.json.xz', 'rt') as stream:
        sources = json.load(stream)
    if {key: hashlib.sha256(value.encode()).hexdigest() for key, value in sources.items()} != provenance['candidate_sources']:
        raise ValueError('quality source snapshot changed')
    for key, digest in current_sources().items():
        if key.endswith('masked_medium.h'):
            continue  # Masks are output-preserving layouts, covered by differential proofs.
        if provenance['candidate_sources'].get(key) != digest:
            raise ValueError('current implementation differs from full quality source')
    return result


def load_profiles():
    index = json.loads((ROOT / 'profiles.json').read_text())
    profiles = {}
    for name, entry in index.items():
        names = json.loads((ROOT / (entry['registry'] + '.algorithms.json')).read_text())
        profile = support.load_profile(ROOT / 'captures', name, names, entry['label'], exact_count=114)
        profile['maximum_bytes'] = 1048576
        if profile['context'].get('library_version') != entry['library_version']:
            raise ValueError('benchmark library version differs from retained profile registry')
        if entry['phase'] == 'confirmation':
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            for key, digest in current_sources().items():
                if provenance['sources'].get(key) != digest:
                    raise ValueError('current implementation differs from measured source')
        profiles[name] = profile
    return profiles, index


def metadata(names, qualified):
    original = json.loads((PREVIOUS / 'algorithm_metadata.json').read_text())['algorithms']
    result = {}
    for name in names:
        identity = 'fambo' if name in ('fambo_api', 'fambo_inline') else 'rapid_inline' if name == 'rapid_inline' else None
        group = 'fambo'
        if name.startswith('fambo_next5') or name.startswith('fambo5_mask'):
            identity = 'fambo_next6'
        elif name.startswith('fambo6_'):
            identity = 'fambo_next6'
        elif name.startswith('fambo7_'):
            identity = 'fambo_next7'
        elif name.startswith('tembo'):
            group = 'tembo'
            lanes = int(name[5:].split('_')[0])
            constants, xor = next((c, x) for l, c, x in FAMILY if l == lanes)
            identity = f'tembo_{lanes}_{constants}' + ('_X' if xor else '')
        row = copy.deepcopy(original[identity or name])
        row['group'] = 'controls' if name == 'rapid_inline' or name.endswith('_old_facade') else group
        if name.startswith('fambo_next5') or name.startswith('fambo5_mask'):
            record = qualified['fambo_next5_u1' if name.endswith('_u1') else 'fambo_next5_u4']
            row['quality'] = record['verdict'].lower()
            row['quality_label'] = f"{record['verdict']} {record.get('passed', '?')}/{record.get('total', '?')}"
        result[name] = row
    return result


def make_viewer(profiles, index, qualified, screen=False):
    selected_profiles = {name: value for name, value in profiles.items()
        if (index[name]['phase'] == 'screen' and index[name]['kind'] != 'family_api') == screen}
    names = sorted({name for profile in selected_profiles.values() for name in profile['algorithms']})
    meta = metadata(names, qualified)
    default_profile = 'screen-macos' if screen else 'macos-generic'
    data = {'title': 'Fambo / Tembo layout screens' if screen else 'Fambo / Tembo layout confirmations',
        'profiles': selected_profiles, 'algorithms': names, 'maximum_bytes': 1048576,
        'default_profile': default_profile, 'default_bits': '64', 'default_baseline': 'fambo_next6',
        'default_highlight': 'fambo6_dispatch_u4',
        'default_selected': [name for name in ('fambo_next6', 'fambo6_dispatch_u4', 'fambo_next7',
                            'tembo5_api', 'tembo5_inline', 'fambo_next5_u1', 'fambo_next5_u4', 'fambo_api', 'rapid_inline') if name in names],
        'algorithm_metadata': meta,
        'profile_groups': [{'label': kind.replace('_', ' ').title(),
            'profiles': [name for name in selected_profiles if index[name]['kind'] == kind]}
            for kind in dict.fromkeys(index[name]['kind'] for name in selected_profiles)],
        'groups': [{'id': group, 'label': label, 'algorithms': [name for name in names if meta[name]['group'] == group]}
            for group, label in (('fambo', 'Fambo kernels and layouts'), ('tembo', 'Tembo kernels and layouts'),
                                 ('controls', 'Facade and reference controls'))],
        'selection_groups': {'tembo': [name for name in names if meta[name]['group'] != 'controls'],
                             'references': names},
        'button_labels': {'tembo': 'MBO kernels', 'references': 'All entries'},
        'complete_viewer_path': '../hash_visualizer.html',
        'complete_profile_map': {name: ('macos-all' if 'macos' in name else 'linux-gcc-all' if 'linux-gcc' in name else 'linux-clang-all') for name in selected_profiles},
        'scope_note': 'Each profile contains algorithms timed together: 114 exact lengths, including dispatch boundaries, plus Short and Web mixtures. Report aggregates use 72 core exact sizes; the viewer weights all displayed sizes equally. Cross-profile absolute times are separate experiments.',
        'quality_note': 'Quality belongs to the recorded hash identity. Layout-only variants inherit it through output-equivalence checks. New five-lane hashes retain their actual full-battery result. Screens are exploratory; see the confirmation and qualification reports.'}
    html = viewer.html(data)
    if len(html.encode()) >= 500 * 1024:
        raise ValueError('focused viewer exceeds the repository artifact limit')
    return html


def plot(destination, profile, name, comparison=False):
    baseline = 'rapid_inline' if comparison else 'fambo_next6'
    names = ['fambo_api', 'fambo_next6', 'fambo6_u1', 'fambo6_dispatch_u4', 'fambo_next7',
             'tembo5_api', 'tembo5_flat_u4', 'fambo_next5_u1', 'fambo_next5_u4']
    if comparison:
        names += ['rapid_inline']
    prefix = 'comparison' if comparison else 'candidates'
    for kind, workload, metric, lower, upper in (
            ('relative', 'exact', 'cpu_ns', 1, 1048576), ('medium', 'exact', 'cpu_ns', 17, 64),
            ('bulk', 'exact', 'gib_per_second', 8192, 1048576), ('web', 'web', 'gib_per_second', 1, 4096)):
        ref = {point['bytes']: point[metric] for point in profile['algorithms'][baseline][workload]}
        points = {algorithm: {str(point['bytes']): {'best':
            100 * point[metric] / ref[point['bytes']] if kind == 'relative' else point[metric]}
            for point in profile['algorithms'][algorithm][workload] if lower <= point['bytes'] <= upper}
            for algorithm in names}
        support.REPORT._svg_plot(path=str(destination / f'{prefix}-{name}-{kind}.svg'), data=points,
            algos=names, title=profile['label'],
            subtitle=f'{baseline} = 100%; lower uses less CPU' if kind == 'relative' else
                     'Higher is more bytes per second' if metric == 'gib_per_second' else 'Lower uses less CPU',
            y_label='Relative CPU (%)' if kind == 'relative' else 'GiB / second' if metric == 'gib_per_second' else 'CPU ns / hash',
            x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)',
            linear_y=True, palette=(*support.COLORS, '#a06930'), highlight='fambo6_dispatch_u4')


def family_rows(profiles, api):
    kind = 'family_api' if api else 'family'
    for machine in MACHINES:
        profile = profiles[kind + '-' + machine]
        for lanes, _, _ in FAMILY:
            name = f'tembo{lanes}_api' if api else f'tembo{lanes}_flat_u1'
            baseline = f'tembo{lanes}_old_facade' if api else f'tembo{lanes}_inline'
            yield [MACHINES[machine], lanes, percent(score(profile, name, baseline)),
                   percent(ratio(profile, name, baseline, lower=8192))]


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    profiles, index = load_profiles()
    qualified = qualification()
    table = support.table
    for name, profile in profiles.items():
        with lzma.open(destination / (name + '-data.json.xz'), 'wt') as stream:
            stream.write(json.dumps(profile, sort_keys=True, separators=(',', ':')))
        (destination / (name + '.csv')).write_text(support.csv_text(profile))
    (destination / 'data.json').write_text(support.pretty_json({'profiles': {name: name + '-data.json.xz' for name in profiles},
        'quality': qualified, 'maximum_bytes': 1048576,
        'aggregate_sizes_manifest': 'confirmation_benchmark.manifest.json'}))
    (destination / 'visualizer.html').write_text(make_viewer(profiles, index, qualified))
    (destination / 'screens.html').write_text(make_viewer(profiles, index, qualified, screen=True))
    leaders = {mode: min(CANDIDATES, key=lambda name: balanced([
        score(profiles[machine + '-' + mode], name) for machine in MACHINES])) for mode in MODES}
    analysis = ['# Fambo and Tembo dispatch/layout study', '',
        '[Interactive confirmations](https://mboworks.github.io/mbo/hash/fambo-layout-20261231/)',
        '([offline HTML](visualizer.html)); [exploratory screens](screens.html).', '',
        '## Scope', '',
        'Separate medium-prefix dispatch from long-loop unrolling; compare Tembo5 implementation layouts;',
        'test five-lane Fambo values; and check the Tembo family for avoidable wrapper and layout costs.',
        'Public Fambo keeps its current values and selection. The local [alias design](FAMBO_ALIASING.md)',
        'covers immutable dated identities, build-time defaults and optional Starlark ports.', '',
        '## Confirmation results', '',
        f'The lowest balanced CPU row is `{leaders["generic"]}` in the main comparison and',
        f'`{leaders["reverse"]}` in the independent reversed-registration run. The seed controls below',
        'retain their own complete measurements. Small margins describe these sampled workloads.', '',
        'Negative percentages use less CPU than the six-lane candidate in the same executable. Each row',
        'is a complete fixed implementation. Exact, Short and Web receive equal geometric weight;',
        'Exact uses the original 72 lengths so extra boundary samples do not change the aggregate.', '',
        table(['Implementation', *MACHINES.values(), 'Balanced CPU'], [[f'`{name}`',
            *(percent(score(profiles[machine + '-generic'], name)) for machine in MACHINES),
            percent(balanced([score(profiles[machine + '-generic'], name) for machine in MACHINES]))]
            for name in sorted(CANDIDATES)]), '',
        'Balanced CPU gives M5 and Zen5 equal weight; GCC and Clang split the Zen5 half. It compares',
        'one fixed implementation across every size. It does not select the fastest algorithm per input.', '',
        '### Independent registration and estimator checks', '',
        table(['Implementation', 'M5 repeat', 'GCC repeat', 'Clang repeat', 'Balanced primary median'],
            [[f'`{name}`', *(percent(score(profiles[machine + '-reverse'], name)) for machine in MACHINES),
              percent(balanced([score(profiles[machine + '-generic'], name, metric='median_cpu_ns')
                                for machine in MACHINES]))] for name in sorted(CANDIDATES)]), '',
        table(['Implementation', 'Balanced seed 5381', 'Balanced seed zero', 'Balanced opaque seed', 'Balanced repeat'],
            [[f'`{name}`', *(percent(balanced([score(profiles[machine + '-' + mode], name)
                for machine in MACHINES])) for mode in MODES)] for name in sorted(CANDIDATES)]), '',
        'Narrow differences require these repeat checks. Identical short-input arithmetic can produce',
        'different code layouts in complete functions. These measurements do not establish significance.', '',
        '## Tembo organization', '',
        'The production change marks `tembo::Algorithm::GetHash64` with the existing force-inline macro.',
        'The arithmetic, defaults, constraints and hash values remain unchanged. Old-facade controls call',
        'the unchanged free kernel through the previous unannotated wrapper. Disassembly is bound to',
        'each timed binary; the records identify actual kernel calls rather than assuming inlining.', '',
        'The initial dispatch screen predates the annotation: its `tembo5_api` entry uses the old wrapper.',
        'Confirmations use the annotated API and an explicit `tembo5_old_facade` control together.',
        'Forced inlining can enlarge call-site code; the retained assembly identifies that tradeoff.', '',
        table(['Compiler', 'Lanes', 'API CPU vs old facade', 'API bulk CPU vs old facade'], list(family_rows(profiles, True))), '',
        'The equivalent pack-based layout separately retains every lane initialization salt, multiply',
        'reduction tree, tail constant and exact-window boundary. It does not show a consistent family-wide',
        'benefit against the existing inline kernels. Compile-time branches disappear during specialization;',
        'source length alone does not measure runtime overhead. The production kernel stays organized as-is.', '',
        table(['Compiler', 'Lanes', 'Flat CPU vs inline kernel', 'Flat bulk CPU vs inline kernel'], list(family_rows(profiles, False))), '',
        '## Cross-applied changes', '',
        table(['Entries', 'Values', 'Implementation choice'], [
            ['`fambo5_mask_u1/u4`', 'new five-lane Fambo identity', 'fixed masked medium prefixes; one/four windows'],
            ['`fambo6_dispatch_u1/u4`', 'FamboNext6', 'explicit medium counts; independent one/four-window loops'],
            ['`fambo6_mask_u1/u4`', 'FamboNext6', 'fixed masked medium prefixes; one/four windows'],
            ['`fambo7_dispatch_u4`', 'FamboNext7', 'explicit medium counts; four windows'],
            ['`fambo7_mask_u4`', 'FamboNext7', 'fixed masked medium prefixes; four windows'],
            ['`fambo_next5_u1/u4`', 'new five-lane Fambo identity', 'five lanes, eight constants, one/four windows'],
            ['`tembo5_api/inline/old_facade`', 'Tembo 5/4 multiply', 'annotated API, direct control, previous wrapper'],
            ['`tembo5_dispatch_u1/u4`', 'Tembo 5/4 multiply', 'explicit medium counts below the 80-byte window'],
            ['`tembo5_flat_u1/u2/u4`', 'Tembo 5/4 multiply', 'equivalent pack-based loops with one/two/four windows'],
            ['`tembo5_lean_u4`', 'Tembo 5/4 multiply', 'equivalent Fambo small loader and four-window loop'],
            ['`tembo5_mask_u1/u4`', 'Tembo 5/4 multiply', 'fixed masked serial medium steps; one/four windows']]), '',
        '- Explicit Fambo medium dispatch is measured independently with one- and four-window bulk loops;',
        '  the existing two-window variant remains a control in the complete screen.',
        '- The five-lane prototypes apply the smaller bulk lane count to the Fambo seed, parallel medium',
        '  prefixes and XOR reduction. They retain the documented MBO table and require a new output identity.',
        '- Tembo5 receives equivalent one/two/four-window scheduling, explicit medium dispatch and the',
        '  Fambo small loader. Each is compared with the existing inline kernel before any production change.',
        '- Fixed masked prefixes are tried in both the parallel Fambo and serial Tembo medium paths.',
        '  Extra products lose clearly on M5; the exact-size and mixed-workload losses remain recorded.',
        '- The proven facade annotation applies to the entire Tembo family. Broad kernel reorganization',
        '  and a new public Fambo selection are deferred because the measurements do not establish a',
        '  consistent layout improvement across these compilers.', '',
        '## Qualification', '',
        table(['Actual source', 'SMHasher3', 'LE verification', 'BE verification'], [[f'`{name}`',
            f"{row['verdict']} {row.get('passed', '?')}/{row.get('total', '?')}", row['verification']['LE'], row['verification']['BE']]
            for name, row in sorted(qualified.items())]), '',
        'The five-lane hashes change long-input values and need their own full qualification. Unroll one',
        'and four preserve one identity and are both registered from their actual sources. Full logs,',
        'pinned verification values, source snapshots and the pinned SMHasher revision remain in `quality/`.',
        'Other layouts preserve the six/seven-lane or Tembo identities and have differential proof evidence.',
        'A failed candidate is retained as evidence and cannot become the selected implementation.', '',
        'The [offline proof index](proofs/index.json) retains three campaigns on each compiler:',
        '13,376,704 original layout comparisons; 18,883,968 comparisons including masked layouts;',
        'and 983,920 additional comparisons of the five XOR configurations used by the family screen.',
        'Inputs include affine, zero and incremental byte patterns, every length from 0 through 4096,',
        'four seeds, unaligned starts and large inputs through 1 MiB. The original/masked campaigns use',
        'sixteen offsets for the Fambo/Tembo5 layout comparisons and four offsets for generic family checks.',
        'The added XOR campaign also uses four offsets. Probe archives, source snapshots, compiler commands',
        'and source/binary hashes remain bound to each result. Standalone checks use twenty representative inputs.', '',
        '## Measurement method', '',
        'Each profile measures 114 exact lengths from 1 byte to 1 MiB plus nine Short and nine Web mixtures.',
        'The additional points cover one byte below, at and above selected 64–1024-byte dispatch/window',
        'boundaries. The exact manifest retains every sampled length. Complete',
        'observations remain available even when the aggregate uses only the original 72 exact lengths.',
        'Every case has nine randomly interleaved repetitions. Main confirmations use 0.02 seconds per',
        'sample; seed-zero, opaque-seed and reversed-registration confirmations use 0.01 seconds.',
        'Screens use 0.005 seconds. CPU is the mean fastest three samples; throughput uses the highest',
        'three. CSVs retain nine-decimal metrics, medians and full-sample coefficients of variation.', '',
        'All builds use generic `-O2`, cached compilers and the same workload generator. Confirmations',
        'and second-stage screens use Google Benchmark 1.10.0 on all hosts. The initial Linux screen',
        'and generic family screen used cached 1.9.5; their comparisons are exploratory within one binary.',
        'Their absolute timings are not merged with the 1.10.0 captures. The Linux 1.10.0 library was',
        'built from cached upstream source; exact commands and source/library hashes are retained.', '',
        'M5 uses libc++; Zen5 GCC and Clang use libstdc++. Compilation and quality checks finish before',
        'timings on the same host. Raw captures retain platform context, commands, load, source snapshots',
        'and compiler/binary/library hashes. Results describe these machines and sampled workloads.', '',
        '[Rejected alternatives and complete screens](SCREENS.md).',
        '[Subsequent reference comparison](COMPARISON.md).', '']
    comparison = ['# Reference comparison after the layout study', '',
        'This follows the independent [candidate study](README.md). Reference implementations are',
        'called unchanged. Candidate constants and code retain the project Apache-2.0 license; the',
        'existing MIT reference retains the attribution in the root [NOTICE](../../../../NOTICE).', '',
        'Negative percentages use less CPU than the equally inlined reference. Short and Web are mixed',
        'workloads; separate bulk results describe hot-cache buffers from 8 KiB through 1 MiB.', '',
        '## Structural breakdown', '',
        table(['Component', 'Fambo candidates', 'Tembo5', 'Existing rapidhash V3'], [
            ['Bulk lanes', 'five, six or seven', 'five', 'seven'],
            ['Bulk product work', 'one widening folded product per 16 bytes', 'one widening folded product per 16 bytes', 'one widening folded product per 16 bytes'],
            ['Bulk reduction', 'XOR', 'multiply tree', 'XOR'],
            ['Constants', 'documented MBO table', 'documented MBO table', 'existing reference table'],
            ['Medium products', 'independent salted prefixes, then consolidation', 'serial remainder chain', 'serial remainder chain'],
            ['Scheduling', 'independent medium dispatch and one/four-window controls', 'one/two/four-window controls', 'unchanged two-window loop'],
            ['Final consolidation', 'widening product followed by folded product', 'widening product followed by folded product', 'widening product followed by folded product']]), '',
        'A smaller bulk lane count changes recurrence depth and the remainder window. It does not reduce',
        'the asymptotic product count. Explicit dispatch can expose scheduling while enlarging the complete',
        'function; masks remove conditional updates by doing additional work. The captured assembly records',
        'instruction counts and calls, but no hardware-counter result assigns exact costs to those effects.', '']
    screens = ['# Complete exploratory screens', '',
        'All screens retain 114 exact lengths, 18 mixed workloads and nine repetitions. The initial Linux',
        'dispatch and generic family screens used Google Benchmark 1.9.5; the remaining profiles use',
        '1.10.0. Paired comparisons below always use entries from the same executable.', '',
        'Considered: independent long unrolling and explicit medium dispatch; pack-based equivalent',
        'Tembo kernels; lean small loading; five-lane Fambo; and fixed masked medium prefixes/state steps.',
        'Masked layouts read valid clamped words, discard absent products with masks and preserve values.',
        'They perform extra products and lose clearly on M5. Dispatch and loop results also depend on the',
        'compiler. All screen sources and rejected alternatives remain in the immutable capture archives.', '']
    for name, profile in profiles.items():
        if index[name]['phase'] == 'screen':
            screens += [f'## {profile["label"]}', '', table(['Entry', 'CPU vs six lanes', '17–64-byte CPU', 'Bulk CPU'],
                [[f'`{algorithm}`', percent(score(profile, algorithm)),
                  percent(ratio(profile, algorithm, lower=17, upper=64)),
                  percent(ratio(profile, algorithm, lower=8192))] for algorithm in sorted(profile['algorithms'])]), '',
                f'[Every size and workload as CSV]({name}.csv).', '']
            continue
        comparison += [f'## {profile["label"]}', '', table(['Entry', 'Exact CPU', 'Short CPU', 'Web CPU'],
            [[f'`{algorithm}`', *(percent(ratio(profile, algorithm, 'rapid_inline', workload)) for workload in ('exact', 'short', 'web'))]
                for algorithm in sorted(profile['algorithms'])]), '',
            table(['Key bytes', *CANDIDATES], [[f'{lower}–{upper}',
                *(percent(ratio(profile, algorithm, 'rapid_inline', lower=lower, upper=upper)) for algorithm in CANDIDATES)]
                for lower, upper in RANGES]), '', f'[Complete CSV]({name}.csv).', '']
        if name.endswith('-generic'):
            for is_comparison, document, prefix in ((False, analysis, 'candidates'), (True, comparison, 'comparison')):
                plot(destination, profile, name, is_comparison)
                document += ['### Charts' if is_comparison else f'## {profile["label"]}', '']
                for kind in ('relative', 'medium', 'bulk', 'web'):
                    document += [f'![{kind} measurements]({prefix}-{name}-{kind}.svg)', '']
    analysis += ['## Reproduction', '', '```sh',
        'python3 mbo/hash/measurements/fambo_tembo_layout_20261231/generate_report.py', '```', '',
        'Charts, HTML, CSVs and distilled profiles derive from retained observations. Headers and the',
        'bounded benchmark generator retain implementation experiments; archived sources retain the',
        'exact screen programs. Standalone checks cover twenty input cases, registry coverage, proof/source',
        'integrity and generated artifact equality. Full statistical and performance campaigns stay offline.', '']
    for filename, lines in (('README.md', analysis), ('COMPARISON.md', comparison), ('SCREENS.md', screens)):
        (destination / filename).write_text('\n'.join(lines))
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output)
