# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Render dense, value-preserving Next6/Next7 comparisons and every recorded mean."""

import argparse
import copy
import csv
import hashlib
import importlib.util
import io
import json
import lzma
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


targets = module('dual_report_targets', ROOT.parent / 'hash_targets_20261231/generate_report.py')
summary = module('dual_report_summaries', ROOT / 'summarize.py')
selection = module('dual_report_selection', ROOT / 'select_finalists.py')
external = module('dual_report_external', ROOT / 'external_viewer.py')
loops = module('dual_report_loops', ROOT.parent / 'lane_hybrids_20261231/codegen_report.py')
fresh, support, viewer = targets.fresh, targets.support, targets.viewer
FIELDS = ('bytes', 'cpu_ns', 'gib_per_second', 'cpu_best3_ns', 'cpu_best5_ns', 'cpu_best7_ns', 'cpu_best9_ns',
    'mean_cpu_ns', 'median_cpu_ns', 'gib_best3_per_second', 'gib_best5_per_second', 'gib_best7_per_second',
    'gib_best9_per_second', 'mean_gib_per_second', 'median_gib_per_second', 'cpu_cv')
FEATURED = ('fambo_next6', 'fambo_next7', 'f6_split_c6', 'f6_split_e6', 'f7_split_c7', 'f7_split_e7',
    'rapid_inline', 'tembo5_inline')


def expected_profiles():
    result = ['dense-' + machine + '-' + target + '-' + optimization.lower()
        for machine, cpu_targets in targets.TARGETS.items() for target in cpu_targets for optimization in ('O2', 'O3')]
    for machine in summary.MACHINES:
        target = 'apple-m5' if machine == 'macos' else 'x86-64-v4'
        result += ['confirmation-' + machine + '-' + target + '-' + optimization.lower() for optimization in ('O2', 'O3')]
        result += ['repeat-' + machine + '-' + target + '-o2']
    return result


def metadata(names):
    original = [name for name in names if not name.startswith(('f6_', 'f7_'))]
    base = fresh.metadata(set(original) | {'fambo_next6', 'fambo_next7'})
    result = {}
    for name in names:
        if not name.startswith(('f6_', 'f7_')):
            result[name] = copy.deepcopy(base[name])
            continue
        lanes = int(name[1])
        row = copy.deepcopy(base[f'fambo_next{lanes}'])
        kind = 'prepared' if '_ready_' in name else 'folds' if '_split_' in name else 'loops'
        row.update(group=f'next{lanes}_{kind}', starlark=False,
            quality_label=f'PASS 188/188 identity · identical Next{lanes} outputs')
        result[name] = row
    return result


def viewer_data(profiles):
    names = sorted({name for profile in profiles.values() for name in profile['algorithms']})
    meta = metadata(names)
    labels = {**viewer.GROUPS, **{f'next{lanes}_{kind}': f'Next{lanes} · {label}'
        for lanes in (6, 7) for kind, label in (('loops', 'loop controls'), ('folds', 'deferred folds'), ('prepared', 'prepared operands'))}}
    families = list(dict.fromkeys(profile['profile_family'] for profile in profiles.values()))
    return {'title': 'Next6 / Next7 · dense implementation comparisons', 'profiles': profiles,
        'algorithms': names, 'algorithm_metadata': meta,
        'sample_choices': ['3', '5', '7', '9', 'all'], 'default_best': 7,
        'default_profile': 'dense-macos-apple-m5-o2' if 'dense-macos-apple-m5-o2' in profiles else next(iter(profiles)),
        'default_bits': '64', 'default_mode': 'relative', 'default_baseline': 'rapid_inline',
        'default_highlight': 'fambo_next6', 'default_selected': list(FEATURED), 'maximum_bytes': 1048576,
        'profile_groups': [{'label': 'Physical machine / compiler', 'profiles': [name for name in families if name in profiles]}],
        'measurement_sets': {
            'dense': {'label': 'All 119 · 1 ms', 'description': 'All registry entries and all sixty implementation variants. '
                '459 exact lengths, nine Short mixtures and nine Web mixtures. Eleven interleaved samples; 1 ms minimum per sample.'},
            'confirmation': {'label': 'Finalists · 5 ms', 'description': 'Longer independent confirmation of a bounded finalist set. '
                'The same 459 exact lengths and Short/Web mixtures; eleven interleaved samples, 5 ms minimum per sample.'},
            'repeat': {'label': 'Repeat finalists · 5 ms', 'description': 'Independent longer repeat of the same executable and cohort. '
                'The same lengths and mixtures; eleven interleaved samples, 5 ms minimum per sample.'},
        },
        'architecture_labels': {target: target for cpu_targets in targets.TARGETS.values() for target in cpu_targets},
        'groups': [{'id': group, 'label': labels.get(group, group), 'algorithms': sorted(
            name for name in names if meta[name]['group'] == group)} for group in dict.fromkeys(meta[name]['group'] for name in names)],
        'selection_groups': {'tembo': [name for name in names if meta[name]['license'] == 'Apache-2.0'], 'references': names},
        'button_labels': {'tembo': 'MBO entries', 'references': 'All entries'},
        'scope_note': 'All 59 registry entries and 30 output-preserving implementation alternatives per Fambo identity. '
            '459 exact lengths retain every previous confirmation coordinate and both families\' loop boundaries. '
            'Short and Web mixtures are unchanged. CPU target, optimization and measurement set are independent. '
            'Both Apple targets run on the physical M5 Pro; x86 targets run on the physical Zen5. '
            'Keep this HTML and its adjacent gzip measurement files together for offline use.',
        'quality_note': 'Next6 and Next7 remain separate fixed identities. Every implementation agrees with its own '
            'reference in the full differential probes. Existing quality, widths, licenses, notices and capabilities '
            'remain attached to the original identities. No production hash defaults or values change.'}


def write_csv(destination, name, profile, meta):
    records = []
    rows = []
    header = ['algorithm', 'bits', 'workload', *FIELDS]

    def save(part):
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(part)
        raw = stream.getvalue().encode()
        packed = lzma.compress(raw)
        if len(packed) >= 450 * 1024:
            if len(part) < 2:
                raise ValueError('CSV row exceeds artifact limit')
            middle = len(part) // 2
            save(part[:middle])
            save(part[middle:])
            return
        filename = name + f'-data-{len(records):02}.csv.xz'
        (destination / filename).write_bytes(packed)
        records.append({'file': filename, 'sha256': hashlib.sha256(packed).hexdigest(),
                        'rows': len(part), 'uncompressed_sha256': hashlib.sha256(raw).hexdigest()})

    for algorithm, workloads in profile['algorithms'].items():
        for workload, points in workloads.items():
            for point in points:
                rows.append([algorithm, meta[algorithm]['bits'], workload, *(point[field] for field in FIELDS)])
                if len(rows) == 4096:
                    save(rows)
                    rows = []
    if rows:
        save(rows)
    return records


def cpu_rows(name, profile):
    core = set(json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['core_sizes'])
    for algorithm in sorted(profile['algorithms']):
        identity = 'fambo_next' + algorithm[1] if algorithm.startswith(('f6_', 'f7_')) else 'rapid_inline'
        percent = lambda value: f'{100 * (value - 1):+.2f}%'
        yield [name, f'`{algorithm}`', identity,
            percent(selection.overall(profile, algorithm, identity, core)),
            percent(selection.ratio(profile, algorithm, identity, 'exact', 512, 4096)),
            percent(selection.ratio(profile, algorithm, identity, 'exact', 8192, 1048576)),
            percent(selection.overall(profile, algorithm, 'rapid_inline', core))]


def plotted(profile):
    result = [name for name in ('fambo_next6', 'fambo_next7', 'rapid_inline', 'tembo5_inline')
              if name in profile['algorithms']]
    core = set(json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['core_sizes'])
    for lanes in (6, 7):
        candidates = [name for name in profile['algorithms'] if name.startswith(f'f{lanes}_')]
        if not candidates:
            continue
        for score in (lambda name: selection.overall(profile, name, f'fambo_next{lanes}', core),
                      lambda name: selection.ratio(profile, name, f'fambo_next{lanes}', 'exact', 8192, 1048576)):
            best = min(candidates, key=lambda name: (score(name), name))
            if best not in result:
                result.append(best)
    return result


def m5_findings(destination, profiles):
    names = ('confirmation-macos-apple-m5-o2', 'confirmation-macos-apple-m5-o3',
        'repeat-macos-apple-m5-o2')
    if not all(name in profiles for name in names):
        return
    core = set(json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['core_sizes'])
    percent = lambda value: f'{100 * (value - 1):+.2f}%'
    controls, variants = [], []
    for name in names:
        profile = profiles[name]
        for algorithm in ('fambo_inline', 'fambo_next6', 'fambo_next7', 'tembo5_inline'):
            controls.append([name, f'`{algorithm}`',
                percent(selection.overall(profile, algorithm, 'rapid_inline', core)),
                percent(selection.ratio(profile, algorithm, 'rapid_inline', 'exact', 512, 4096)),
                percent(selection.ratio(profile, algorithm, 'rapid_inline', 'exact', 8192, 1048576))])
    alternatives = sorted(name for name in profiles[names[0]]['algorithms'] if name.startswith(('f6_', 'f7_')))
    overall_means = []
    for algorithm in alternatives:
        reference = 'fambo_next' + algorithm[1]
        overall = [selection.overall(profiles[name], algorithm, reference, core) for name in names]
        average = statistics.geometric_mean(overall)
        overall_means.append(average)
        variants.append([f'`{algorithm}`', f'`{reference}`', percent(average),
            percent(statistics.geometric_mean(selection.ratio(profiles[name], algorithm, reference,
                'exact', 512, 4096) for name in names)),
            percent(statistics.geometric_mean(selection.ratio(profiles[name], algorithm, reference,
                'exact', 8192, 1048576) for name in names)),
            percent(min(overall)) + ' .. ' + percent(max(overall))])
    verdict = ('None of the selected alternatives lowers the three-capture geometric mean overall '
        'CPU against its own original identity.' if min(overall_means) >= 1 else
        'The selected alternatives have different aggregate and range tradeoffs against their original identities.')
    document = ['# Apple M5 confirmation results', '',
        '[Interactive study](visualizer.html) · [Complete measurements](README.md) · [Protocol](EXPERIMENT.md)', '',
        '- Physical M5 Pro, Clang 23.1.5, `-mcpu=apple-m5`; independent `-O2` and `-O3` confirmations '
        'plus an independent `-O2` repeat.',
        '- Each capture reuses its exact dense executable and selects the same eighteen entries. '
        'Samples use a 5 ms minimum and eleven interleaved repetitions. The tables use mean best 7/11.',
        '- Overall gives the fixed 72 core Exact coordinates, Short and Web equal weight. '
        'Range columns include every measured coordinate in that range. Negative percentages use less CPU.',
        '- These are M5 results. The complete study also includes the separate Linux target matrix '
        'and longer Zen5 confirmations.', '',
        '## Fixed identity controls', '',
        'Original Next7 uses less overall and bulk CPU than forced-inline rapid in these three '
        'captures. This does not establish a win at every individual length. Original Next6 retains '
        'a bulk CPU deficit of approximately 8.2% against the same reference.', '',
        support.table(['Capture', 'Implementation', 'Overall vs rapid', '512 B–4 KiB vs rapid',
            '8 KiB–1 MiB vs rapid'], controls), '',
        '## Implementation changes', '',
        verdict + ' Deferred folding improves large buffers for both identities. A lower bulk '
        'CPU value does not establish a general replacement.', '',
        'The table includes every selected implementation alternative. Its mean columns give '
        'the three captures equal weight through the geometric mean of matched ratios. The '
        'last column is the observed capture range, not a confidence interval.', '',
        support.table(['Implementation', 'Reference', 'Overall vs reference',
            '512 B–4 KiB vs reference', '8 KiB–1 MiB vs reference', 'Overall capture range'], variants), '',
        'Every implementation retains its fixed identity\'s output values. The complete CSVs '
        'and viewer retain all five selectable mean policies, all 459 exact coordinates and '
        'the unchanged Short/Web distributions.', '']
    (destination / 'M5_FINDINGS.md').write_text('\n'.join(document))


def codegen(destination):
    rows, records = [], []
    for path in sorted((ROOT / 'codegen').glob('*.json')):
        index = json.loads(path.read_text())
        raw = b''.join(lzma.decompress((ROOT / 'codegen' / part['file']).read_bytes()) for part in index['assembly_archives'])
        if hashlib.sha256(raw).hexdigest() != index['assembly_sha256']:
            raise ValueError('measured assembly changed')
        blocks = {block.splitlines()[0]: block for block in re.split(r'(?m)^(?=[0-9a-fA-F]+ <)', raw.decode()) if block}
        for entry in index['functions']:
            algorithm = entry['algorithm']
            if entry['workload'] != 'exact' or not (algorithm.startswith(('f6_', 'f7_')) or algorithm in FEATURED):
                continue
            regions = loops.regions(blocks[entry['function']], '-macos-' in path.name)
            records.append({'profile': path.stem, 'algorithm': algorithm, 'regions': regions,
                'binary_sha256': index['binary_sha256'], 'hash_helper_calls': entry['core_calls']})
            if not regions:
                continue
            largest = max(regions, key=lambda region: (region['full_products'], region['instructions']))
            rows.append([path.stem, f'`{algorithm}`', f"`{largest['start']}..{largest['end']}`",
                *(str(largest[key]) for key in ('instructions', 'full_products', 'multiply_instructions',
                    'memory_operations', 'stack_operations'))])
    # Keep readable tables in separate compiler/host files; no rows are discarded.
    for machine in summary.MACHINES:
        selected = [row for row in rows if '-' + machine + '-' in row[0]]
        (destination / ('codegen-' + machine + '.md')).write_text('\n'.join([
            '# Measured bulk-loop regions · ' + summary.MACHINES[machine], '',
            support.table(['Profile', 'Implementation', 'Region', 'Instructions', 'Full products',
                'Multiply instructions', 'Memory operations', 'SP/FP operands'], selected), '']))
    packed = lzma.compress(json.dumps(records, sort_keys=True).encode())
    if len(packed) >= 500 * 1024:
        raise ValueError('loop-region index exceeds artifact limit')
    (destination / 'loop-regions.json.xz').write_bytes(packed)
    (destination / 'CODEGEN.md').write_text('\n'.join([
        '# Next6/Next7 measured code generation', '',
        '- Assembly comes from each timed executable; the JSON indexes bind it to the executable hash.',
        '- Tables select the largest innermost backward-branch region containing at least three full products. '
        'Every identified region remains in `loop-regions.json.xz`.',
        '- Static instruction counts do not identify cycle counts or observed hotness. '
        'Whole benchmark-entry totals include setup and input generation.',
        '- Full products count `umulh` on AArch64 and full-width `mul`/`mulx` forms on x86. '
        'Memory counts include loads, stores and x86 memory operands. SP/FP operands are register mentions, '
        'not a claim that every mention is a stack spill.', '',
        *[f'- [{summary.MACHINES[machine]}](codegen-{machine}.md)' for machine in summary.MACHINES], '']))


def generate(destination, allow_partial=False):
    destination.mkdir(parents=True, exist_ok=True)
    index = json.loads((ROOT / 'summaries/index.json').read_text())
    if not index:
        raise ValueError('no completed capture summaries are available')
    missing = sorted(set(expected_profiles()) - index.keys())
    if missing and not allow_partial:
        raise ValueError('missing requested profiles: ' + ', '.join(missing))
    names = sorted({algorithm for phase in ('dense', 'confirmation', 'repeat')
        if (ROOT / (phase + '_benchmark.manifest.json')).exists()
        for algorithm in json.loads((ROOT / (phase + '_benchmark.manifest.json')).read_text())['algorithms']})
    meta = metadata(names)
    packed, csv_index, tables, charts, controls, native_m5 = {}, {}, {}, [], [], {}
    for name, files in sorted(index.items()):
        profile = summary.read_profile(ROOT / 'summaries', files)
        if name.startswith(('confirmation-macos-', 'repeat-macos-')):
            native_m5[name] = profile
        machine = summary.PROFILE.fullmatch(name)['machine']
        csv_index[name] = write_csv(destination, name, profile, meta)
        tables.setdefault(machine, []).extend(cpu_rows(name, profile))
        chosen = plotted(profile)
        for kind in ('relative', 'loop', 'medium', 'bulk', 'web'):
            fresh.plot(destination, profile, name, chosen, kind)
        charts += ['### ' + profile['label'], '', f'![Relative CPU]({name}-relative.svg)', '',
            f'[512 B–4 KiB]({name}-loop.svg) · [17–64-byte CPU]({name}-medium.svg) · '
            f'[Bulk throughput]({name}-bulk.svg) · [Web throughput]({name}-web.svg)', '',
            ' · '.join(f'[{record["file"]}]({record["file"]})' for record in csv_index[name]), '']
        core = set(json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['core_sizes'])
        controls.append([name, *[f'{100 * (selection.overall(profile, algorithm, "rapid_inline", core) - 1):+.2f}%'
            for algorithm in ('fambo_next6', 'fambo_next7')]])
        packed[name] = fresh.payload.pack_profile(profile, precise=True)
    for machine, rows in tables.items():
        (destination / ('comparisons-' + machine + '.md')).write_text('\n'.join([
            '# Dense implementation comparisons · ' + summary.MACHINES[machine], '',
            'Negative percentages use less CPU than the named reference. Overall equally weights the '
            '72 core exact lengths, Short and Web. Range columns include every measured coordinate. '
            'All comparisons use mean best 7/11 and entries measured together.', '',
            support.table(['Profile', 'Implementation', 'Reference', 'Overall vs reference',
                '512 B–4 KiB vs reference', '8 KiB–1 MiB vs reference', 'Overall vs rapid'], rows), '']))
    payload = viewer_data(packed)
    payload['capture_status'] = {'expected_profiles': len(expected_profiles()),
        'completed_profiles': len(packed), 'missing_profiles': missing}
    if missing:
        payload['scope_note'] = f'Partial local capture set: {len(packed)} completed profiles; {len(missing)} pending. ' + payload['scope_note']
    external.write(payload, destination, viewer.html)
    (destination / 'csv-index.json').write_text(json.dumps(csv_index, indent=2, sort_keys=True) + '\n')
    codegen(destination)
    m5_findings(destination, native_m5)
    text = ['# Next6/Next7 dense implementation measurements', '',
        '[Complete measurement catalog](../hash_all_20261231/visualizer.html) · [This study](visualizer.html) · '
        '[Measured code generation](CODEGEN.md) · [Protocol and reproduction](EXPERIMENT.md) · '
        '[M5 confirmations](M5_FINDINGS.md)', '',
        '## Matrix', '',
        '- All 59 registry entries plus 30 implementation alternatives per Fambo identity: 119 entries.',
        '- 459 measured exact lengths through 1 MiB, including every coordinate of the previous '
        '153-length confirmation and both families\' loop/dispatch boundaries. No timings are interpolated.',
        '- Nine Short mixtures and nine Web mixtures are unchanged. The benchmark source converts '
        'owned strings to views inside each timed loop.',
        '- Four Apple-target configurations: Apple M1/M5 at -O2/-O3 on the physical M5 Pro. '
        'Sixteen x86 configurations: v1/v2/v3/v4 at -O2/-O3 with cached GCC 15.2 and Clang 23.1.7 on Zen5.',
        '- Eleven randomized interleaved repetitions. The broad matrix uses 1 ms minimum per sample; '
        'independent Apple M5 and x86-64-v4 finalist confirmations use 5 ms, including independent -O2 repeat controls. The longer runs reuse the exact sweep executables to preserve code layout.',
        '- The viewer retains average best 3/5/7/9 and all eleven. CPU means use the lowest CPU samples; '
        'throughput independently uses the highest byte rates. Complete CSV parts retain medians and CVs.', '',
        '## Identities and correctness', '',
        '- Next6 and Next7 keep their distinct existing hash values. Templates parameterize lane count, '
        'loop control, unrolling, deferred product folds and bounded operand preparation.',
        '- Every implementation matches its own reference over 787,008 inputs on all twenty configurations. '
        'The campaign includes three byte patterns, lengths 0–4096, sixteen alignments, four seeds and large '
        'buffers through 1 MiB. Standalone C++ tests use twenty-four representative tuples per implementation.',
        '- Existing quality belongs to the fixed identity. No new-value algorithm inherits a PASS result. '
        'Production defaults and public hash values are unchanged.',
        '- Captures retain all observations, source snapshots, compiler/library/executable hashes, commands '
        'and logs. Assembly comes from the actual timed executables. Builds, tests, probes and report '
        'generation run outside timing windows on each host.', '',
        '## Results', '',
        'Overall gives Exact (the fixed 72 core lengths), Short and Web equal weight. The interactive '
        'display weights every displayed coordinate equally and identifies that statistic separately. '
        'Negative percentages below use less CPU than forced-inline rapid in the same capture.', '',
        support.table(['Profile', 'Next6 overall vs rapid', 'Next7 overall vs rapid'], controls), '',
        *[f'- [{summary.MACHINES[machine]}: every implementation and range](comparisons-{machine}.md)' for machine in tables], '',
        '## Viewer and retained data', '',
        '- Machine/compiler, CPU target, optimization, averaging and measurement set are separate controls.',
        '- Chevron buttons independently collapse the left controls and right comparison panel into narrow rails, '
        'giving the middle chart the released width. Bookmarks preserve both panel states. Collapsing the '
        'comparison panel in table-only mode reveals the focused chart; reopening restores the table layout.',
        '- Configuration comparison mode selects any subset of the twenty broad configurations. The right-side '
        'table uses the existing algorithm/group and capability filters across every selected configuration; '
        'separate measurement sets are never pooled. The focused single-configuration chart is optional.',
        '- Tables report improvement, individual point-win percentages and configuration geometric-mean wins '
        'for Exact, Web and Short. Exact follows the byte range; mixed workloads keep every recorded bound. '
        'Overall equally weights the three workloads and each configuration, not physical machines. '
        'Algorithm names open per-configuration breakdowns; table CSV exports include those rows. '
        'Bookmarks retain configurations, filters, averaging and table ordering.',
        '- This study\'s browser payload retains all nine recorded decimal places so strict win counts '
        'agree with the high-precision summaries. Earlier captures retain their original display precision.',
        '- Keep `visualizer.html`, `viewer-files.json` and the adjacent `measurements-*.data.js` files together '
        'for offline use. Data files use gzip and native browser decompression; no database or WebAssembly runtime is required.',
        '- CSV links point to complete XZ-compressed parts. Each part has a header and full rows; '
        '`csv-index.json` records row counts and both compressed and uncompressed checksums.',
        '- `summaries/index.json` binds high-precision analysis summaries to capture provenance. '
        'Raw captures remain available for full statistical regeneration.', '',
        '- `runners/*-logs.json` records complete log checksums and ordered XZ stream parts. '
        'Concatenate a log\'s parts before decompression; each part stays below the artifact limit.', '',
        '## Charts and complete CSVs', '',
        'Each chart includes four controls and each identity\'s lowest overall/bulk CPU implementation '
        'in that capture. The tables, CSVs and viewer retain every measured implementation.', '', *charts]
    if missing:
        text[2:2] = ['**Partial local report:** missing ' + str(len(missing)) + ' requested captures.', '']
    (destination / 'README.md').write_text('\n'.join(text))
    viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    parser.add_argument('--allow-partial', action='store_true')
    args = parser.parse_args()
    generate(args.output.resolve(), args.allow_partial)
