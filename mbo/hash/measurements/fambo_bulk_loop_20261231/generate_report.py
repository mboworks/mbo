# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Render output-preserving Next6 bulk-loop experiments from retained captures."""

import argparse
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


targets = module('bulk_target_support', ROOT.parent / 'hash_targets_20261231/generate_report.py')
codegen = module('bulk_codegen_support', ROOT.parent / 'lane_hybrids_20261231/codegen_report.py')
fresh, layout, support, viewer = targets.fresh, targets.layout, targets.support, targets.viewer
SET_DESCRIPTIONS = {
    'screen': 'Loop controls: matched length, pointer, biased and borrow-counter implementations. '
        'Rejected alternatives remain available; every comparison uses this capture\'s controls.',
    'split': 'Deferred folds: pure C++ and ordered-XOR implementations, compared with Next6, '
        'Next7 and rapid measured in the same executable.',
    'prepared': 'Prepared operands: lookahead experiments, including slower rejected alternatives. '
        'Controls and experiments were measured in the same executable.',
    'confirmation': 'Dense confirmation: finalists and matched controls, including every 64-byte '
        'step from 512 to 4096 bytes. Deferred folding improves bulk buffers, not every length.',
    'reverse': 'Reversed registration: an independent dense confirmation with reversed benchmark '
        'registration order and the same finalist set.',
}


def studies():
    return json.loads((ROOT / 'study.json').read_text())


def manifest(stem):
    return json.loads((ROOT / (stem + '_benchmark.manifest.json')).read_text())


def canonical_source(relative, archived, profile):
    current = (REPO / relative).read_text()
    if current == archived:
        return
    if relative != 'mbo/hash/measurements/fambo_bulk_loop_20261231/bulk_loop.h':
        raise ValueError('measured C++ source changed: ' + relative)
    record = json.loads((ROOT / 'proofs/canonical-source-equivalence.json').read_text())
    annotation = '          ' + record['annotation'] + '\n'
    sha = lambda text: hashlib.sha256(text.encode()).hexdigest()
    if (current.count(annotation) != 1 or current.replace(annotation, '') != archived
            or sha(current) != record['canonical_header_sha256']
            or sha(archived) != record['original_header_sha256']):
        raise ValueError('source differs beyond the attested diagnostic annotation')
    entry = next(row for row in record['executables'] if row['profile'] == profile)
    provenance = json.loads((ROOT / 'captures' / (profile + '.provenance.json')).read_text())
    if entry['measured_binary_sha256'] != entry['canonical_binary_sha256'] or entry['measured_binary_sha256'] != provenance['binary_sha256']:
        raise ValueError('canonical source does not reproduce the measured executable')


def load_profiles():
    profiles = {}
    machine_family = studies()[0]['profiles'][0]['name']
    for study in studies():
        matrix = manifest(study['stem'])
        for entry in study['profiles']:
            name, target, optimization = entry['name'], entry['architecture'], entry['optimization']
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            if not provenance.get('completed'):
                raise ValueError('incomplete capture: ' + name)
            command = provenance['compile_command']
            if [arg for arg in command if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz', '-Ofast')] != ['-' + optimization]:
                raise ValueError('incorrect optimization: ' + name)
            if [arg for arg in command if arg.startswith(('-mcpu=', '-march='))] != [targets.target_flag(target)]:
                raise ValueError('incorrect compiler target: ' + name)
            with lzma.open(ROOT / 'captures' / provenance['source_archive'], 'rt') as stream:
                sources = json.load(stream)
            if {key: hashlib.sha256(text.encode()).hexdigest() for key, text in sources.items()} != provenance['sources']:
                raise ValueError('source snapshot differs from provenance')
            for relative, text in sources.items():
                if relative.endswith(('.h', '.cc', '.cc.in')):
                    canonical_source(relative, text, name)
            label = targets.MACHINES['macos'] + ' / ' + target + ' / -' + optimization + ' / ' + study['label']
            profile = support.load_profile(ROOT / 'captures', name, matrix['algorithms'], label,
                                           exact_count=len(matrix['exact_sizes']))
            if (profile['aggregation']['repetitions'], profile['aggregation']['kept']) != (11, 7):
                raise ValueError('incorrect sample policy')
            for workloads in profile['algorithms'].values():
                if [point['bytes'] for point in workloads['exact']] != matrix['exact_sizes']:
                    raise ValueError('incorrect exact-size matrix')
            profile.update(architecture=target, optimization=optimization, maximum_bytes=1048576,
                profile_family=machine_family, selector_label=targets.MACHINES['macos'],
                measurement_set=study['stem'])
            profiles[name] = profile
    return profiles


def metadata(names):
    controls = {'rapidhash', 'rapid_inline', 'fambo_next6', 'fambo_next7', 'fambo6_u1'}
    base = fresh.metadata(controls)
    result = {}
    for name in names:
        if name in controls:
            result[name] = copy.deepcopy(base[name])
        else:
            result[name] = copy.deepcopy(base['fambo_next6'])
            group = 'prepared' if name.startswith('f6_ready_') else 'split' if name.startswith('f6_split_') else 'loops'
            result[name].update(group=group, starlark=False,
                quality_label='PASS 188/188 identity · identical Next6 outputs')
    return result


def viewer_data(profiles):
    names = sorted({name for profile in profiles.values() for name in profile['algorithms']})
    meta = metadata(names)
    labels = {**viewer.GROUPS, 'fambo': 'Fambo controls', 'loops': 'Next6 · loop control and unrolling',
        'split': 'Next6 · deferred product folds', 'prepared': 'Next6 · prepared next-window operands'}
    return {'title': 'FamboNext6 · bulk-loop implementation experiments',
        'profiles': {name: fresh.payload.pack_profile(profile) for name, profile in profiles.items()},
        'algorithms': names, 'algorithm_metadata': meta,
        'sample_choices': ['3', '5', '7', '9', 'all'], 'default_best': 7,
        'maximum_bytes': 1048576, 'default_profile': 'confirmation-macos-apple-m5-o2',
        'default_bits': '64', 'default_baseline': 'fambo_next6', 'default_highlight': 'fambo_next6',
        'default_mode': 'relative',
        'default_selected': ['fambo_next6', 'fambo_next7', 'rapid_inline', 'f6_split_c6', 'f6_split_e6'],
        'architecture_labels': {row['architecture']: row['architecture'] for study in studies() for row in study['profiles']},
        'profile_groups': [{'label': 'Physical machine / compiler', 'profiles': [studies()[0]['profiles'][0]['name']]}],
        'measurement_sets': {study['stem']: {'label': study['label'], 'description': SET_DESCRIPTIONS[study['stem']]}
                             for study in studies()},
        'complete_viewer_path': '../hash_all_20261231/visualizer.html',
        'local_complete_viewer_path': '../hash_all_20261231/visualizer.html',
        'complete_profile_map': {name: 'dense-macos-' + profile['architecture'] + '-' + profile['optimization'].lower()
                                 for name, profile in profiles.items()},
        'groups': [{'id': group, 'label': labels.get(group, group), 'algorithms': sorted(
            name for name in names if meta[name]['group'] == group)} for group in dict.fromkeys(meta[name]['group'] for name in names)],
        'selection_groups': {'tembo': [name for name in names if meta[name]['license'] == 'Apache-2.0'], 'references': names},
        'button_labels': {'tembo': 'MBO entries', 'references': 'All entries'},
        'scope_note': 'Matched output-preserving Next6 implementations on physical M5 Pro. '
            'Machine/compiler, CPU target, optimization and measurement set are separate controls. '
            'Only Apple targets were timed for these experiments; the full registry includes Zen5 GCC/Clang. '
            'Explicit Apple targets and -O2/-O3. Eleven randomized interleaved repetitions; '
            'average best 3/5/7/9 or all 11. Exact lengths through 1 MiB and Short/Web mixtures. '
            'Hover a curve or legend to override the saved highlight temporarily.',
        'quality_note': 'Loop, scheduling and input-preparation experiments preserve the existing Next6 identity. '
            'Full differential probes and constexpr checks establish equivalence; no new hash values are proposed. '
            'Rapid retains its MIT notice. The viewer embeds packed columns with native gzip decompression.'}


def comparison_rows(profiles):
    for name, profile in profiles.items():
        for algorithm in sorted(profile['algorithms']):
            yield [name, f'`{algorithm}`', layout.percent(fresh.aggregate(profile, algorithm, 'fambo_next6')),
                *[layout.percent(layout.ratio(profile, algorithm, 'fambo_next6', 'exact', lower, upper, core=False))
                  for lower, upper in ((512, 4096), (8192, 1048576))],
                *[layout.percent(layout.ratio(profile, algorithm, 'rapid_inline', 'exact', lower, upper, core=False))
                  for lower, upper in ((512, 4096), (8192, 1048576))]]


def selected(profile):
    names = ['fambo_next6', 'fambo_next7', 'rapid_inline']
    names += [name for name in ('f6_loop_u4', 'f6_ptr_u4', 'f6_borrow_u4',
                               'f6_split_c6', 'f6_split_e6', 'f6_split_e6_borrow',
                               'f6_ready_c4', 'f6_ready_e4', 'f6_ready_e8') if name in profile['algorithms']]
    return names


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    profiles = load_profiles()
    meta = metadata({name for profile in profiles.values() for name in profile['algorithms']})
    text = ['# FamboNext6 bulk-loop experiments', '',
        '[Interactive comparison](visualizer.html) · [Findings](CONCLUSIONS.md) · [Full CPU-target registry](../hash_targets_20261231/README.md) · '
        '[Measured loop instructions](CODEGEN.md)', '',
        '## Implementations', '',
        '- Length, pointer and biased/borrow-counter controls use two, three or four windows per iteration. '
        'The original four-window Next6, one-window Next6, Next7 and both rapid entry points remain matched controls.',
        '- Deferred folds carry the low and high product halves separately in selected lanes. '
        'The next right operand is `(word ^ lower) ^ upper`. The remaining lanes retain immediate folding. '
        'The final state is folded before the original cleanup and tail.',
        '- Ordered-EOR controls use one AArch64 EOR instruction to preserve the requested association. '
        'Constant evaluation and other architectures use the equivalent C++ expression.',
        '- Prepared-operand controls carry the two inputs of the next multiplication, using bounded '
        'lookahead loads. Every prepared window is consumed before the original cleanup and tail. '
        'They retain six lanes and the existing constants, initialization, reduction and finalization.', '',
        'Sources: [bulk_loop.h](../../experimental/fambo_bulk_loop_20261231/bulk_loop.h), [split_fold.h](../../experimental/fambo_bulk_loop_20261231/split_fold.h), [prepared_loop.h](../../experimental/fambo_bulk_loop_20261231/prepared_loop.h). '
        'All experimental entries preserve Next6 outputs; they are implementation alternatives under one value identity.', '',
        '## Viewer controls', '',
        '- Machine and compiler selects the physical M5 Pro and Clang 23.1.5. '
        'CPU target independently selects Apple M1 or Apple M5 where measured; both run on the M5 Pro.',
        '- Measurement set selects loop controls, deferred folds, prepared operands, dense confirmation '
        'or reversed registration. Entries and controls always come from the same capture. '
        'Unavailable CPU targets are omitted for that set.',
        '- The default is dense confirmation with relative CPU against Next6 (100%). '
        'Both pure C++ `f6_split_c6` and ordered-XOR `f6_split_e6` are selected. '
        'Other experiment sets retain slower rejected alternatives for inspection.',
        '- All hash algorithms opens the full twenty-configuration registry with the matching target, '
        'optimization and averaging choice. The local link uses the adjacent offline registry; '
        'the published link uses the live registry. Experimental timings are not pooled into registry captures.', '',
        '## CPU comparisons', '',
        'Negative uses less CPU than the named reference. Overall gives Exact (the 72 core lengths), '
        'Short and Web equal weight. The two exact-length columns include every measured point in 512 B–4 KiB and 8 KiB–1 MiB. '
        'Every ratio compares entries measured together in the same executable. Tables use mean best 7/11; '
        'the viewer retains every averaging choice and every measured size.', '',
        support.table(['Profile', 'Implementation', 'Overall vs Next6', '512 B–4 KiB vs Next6',
            '8 KiB–1 MiB vs Next6', '512 B–4 KiB vs rapid', '8 KiB–1 MiB vs rapid'], list(comparison_rows(profiles))), '',
        '## Correctness and protocol', '',
        '- Offline probes compare each experimental implementation directly with Next6 over 787,008 '
        'inputs: three byte patterns, all lengths 0–4096, sixteen alignments and four seeds, plus large '
        'buffers through 1 MiB. Compile-time checks cover twenty representative tuples. '
        'The representative C++ tests run in the standalone workspace; the full campaign remains retained evidence.',
        '- Hash values are unchanged, so quality metadata identifies the already qualified Next6 identity. '
        'No new-value experiment inherits a PASS result.',
        '- Cached Clang 23.1.5, Google Benchmark 1.10.0, C++23, exceptions disabled, hash seed 5381. '
        'Every capture uses eleven randomized interleaved repetitions and 0.005 s minimum per repetition. '
        'CPU selects the lowest samples; throughput independently selects the highest. All raw samples remain archived.',
        '- The physical host is M5 Pro, including builds targeted at Apple M1. Compiler targets do not '
        'represent measurements on physical M1 hardware. Builds, probes, assembly extraction and report '
        'generation finish outside timing intervals on that host.',
        '- Source snapshots, commands, compiler/library/executable fingerprints, complete logs and '
        'assembly from the measured executables remain alongside the report. A single diagnostic '
        'annotation in the canonical loop header is covered by byte-identical executable rebuilds '
        'for all four measured screen configurations.',
        '- Original arithmetic and memory accesses remain defined for every dispatch boundary. '
        'Lookahead requires a complete next window and consumes that window before the tail. '
        'The measurements do not change production hash defaults or values.',
        '- Source instruction counts are static-region descriptions. Equal instruction totals can '
        'have different dependency chains; fewer instructions do not establish a faster implementation.', '',
        '## Charts and complete CSVs', '']
    index = {}
    for name, profile in profiles.items():
        files = fresh.write_csv(destination, name, profile, meta)
        index[name] = files
        for kind in ('relative', 'loop', 'medium', 'bulk', 'web'):
            fresh.plot(destination, profile, name, selected(profile), kind)
        text += ['### ' + profile['label'], '', f'![512 B–4 KiB relative CPU]({name}-loop.svg)', '',
            f'[Full-range relative CPU]({name}-relative.svg) · [17–64-byte CPU]({name}-medium.svg) · [Bulk throughput]({name}-bulk.svg) · '
            f'[Web throughput]({name}-web.svg)', '',
            ' · '.join(f'[{Path(file).stem}]({file})' for file in files), '']
    (destination / 'README.md').write_text('\n'.join(text))
    (destination / 'csv-index.json').write_text(json.dumps(index, indent=2) + '\n')
    codegen.generate(ROOT, destination, support.table)
    document = (destination / 'CODEGEN.md').read_text().replace('# Lane experiment code generation', '# Fambo bulk-loop code generation')
    (destination / 'CODEGEN.md').write_text(document)
    html = viewer.html(viewer_data(profiles))
    if len(html.encode()) >= 500 * 1024:
        raise ValueError('bulk-loop viewer exceeds artifact limit')
    (destination / 'visualizer.html').write_text(html)
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
