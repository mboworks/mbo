# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Index every retained interactive measurement without pooling separate captures."""

import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shlex

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


external = module('catalog_external', ROOT / 'external_viewer.py')
viewer = module('catalog_render', MEASUREMENTS / 'fambo_search_20261230/viewer_report.py')
tables = module('catalog_tables', MEASUREMENTS / 'fambo_search_20261230/generate_report.py')


def scope(name):
    result = re.sub(r'(^|-)(macos|linux-(?:gcc|clang))(?=-|$)', '-', name)
    result = re.sub(r'(^|-)(m5|zen5)(?=-|$)', '-targeted', result)
    return re.sub('-+', '-', result).strip('-') or 'default'


def recorded_builds():
    result = {}
    for path in MEASUREMENTS.rglob('*.provenance.json'):
        record = json.loads(path.read_text())
        key = (record.get('started'), record.get('base_revision'))
        if not all(key):
            continue
        command = record.get('compile_command', [])
        if isinstance(command, str):
            command = json.loads(command) if command.startswith('[') else shlex.split(command)
        targets = [arg for arg in command if arg.startswith(('-mcpu=', '-march='))]
        optimizations = [arg[1:] for arg in command if arg in ('-O0', '-O1', '-O2', '-O3', '-Os', '-Oz')]
        build = {}
        if len(targets) == 1:
            target = targets[0].split('=', 1)[1]
            build['architecture'] = 'x86-64-v1' if target == 'x86-64' else target
        elif not targets and command:
            build['architecture'] = 'compiler-default'
        if len(optimizations) == 1:
            build['optimization'] = optimizations[0]
        if key in result and result[key] != build:
            raise ValueError('conflicting build records for one capture')
        result[key] = build
    return result


def import_recordings(destination, include_pending=False):
    profiles, metadata, measurements, machines, origins, seen, labels = {}, {}, {}, {}, {}, {}, {}
    aliases, source_names, alias_candidates = {}, {}, []
    pending = {}
    builds = recorded_builds()
    for priority, source in enumerate(json.loads((ROOT / 'catalog_sources.json').read_text())):
        for page in source['pages']:
            path = MEASUREMENTS / page
            if not path.exists():
                if include_pending:
                    pending[page] = {'missing_viewer': True}
                    continue
                raise ValueError('missing measurement viewer: ' + page)
            data = external.read(path)
            status = data.get('capture_status', {})
            if status.get('missing_profiles'):
                if not include_pending:
                    raise ValueError('source viewer has pending captures: ' + page)
                pending[page] = status
            alias_candidates += [(priority, alias, source['id'], target)
                for alias, target in data.get('profile_aliases', {}).items()]
            for group in data.get('groups', []):
                labels.setdefault(group.get('id', group['label']), group['label'])
            for original, raw in data['profiles'].items():
                if raw.get('deferred'):
                    continue
                profile = copy.deepcopy(raw)
                local = {algorithm: copy.deepcopy(data['algorithm_metadata'].get(algorithm, {}))
                         for algorithm in profile['algorithms']}
                origin = {'page': page, 'profile': original,
                    'algorithm_groups': {algorithm: meta.get('group') for algorithm, meta in local.items()}}
                for field, value in builds.get((profile['measured'], profile['revision']), {}).items():
                    profile.setdefault(field, value)
                identity = {key: profile.get(key) for key in
                    ('measured', 'revision', 'algorithms', 'aggregation', 'sample_encoding',
                     'point_sizes', 'rate_predictors')}
                identity['algorithm_metadata'] = {algorithm: {key: value for key, value in meta.items() if key != 'group'}
                    for algorithm, meta in local.items()}
                fingerprint = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
                if fingerprint in seen:
                    name = seen[fingerprint]
                    origins[name].append(origin)
                    source_names.setdefault((source['id'], original), name)
                    alias_candidates.append((priority, original, source['id'], original))
                    continue
                name = source['id'] + '--' + original
                if name in profiles:
                    name += '--' + fingerprint[:12]
                seen[fingerprint] = name
                origins[name] = [origin]
                source_names.setdefault((source['id'], original), name)
                alias_candidates.append((priority, original, source['id'], original))
                # The first two label components record physical host and compiler.
                host, compiler = [part.strip() for part in profile['label'].split('/')[:2]]
                host = re.sub(r'^Zen\s+5$', 'Zen5', host)
                compiler = re.sub(r'^(Clang|GCC)(?=\d)', r'\1 ', compiler)
                compiler = re.sub(r'^GCC (\d+\.\d+)\.0$', r'GCC \1', compiler)
                machine = host + ' / ' + compiler
                machines.setdefault(machine, name)
                variant = profile.get('measurement_set', '')
                if not variant and source.get('split'):
                    variant = scope(original)
                measurement = source['id'] + ('--' + variant if variant else '')
                label = source['label']
                if variant:
                    label = data.get('measurement_sets', {}).get(variant, {}).get('label', variant) + ' · ' + label
                measurements[measurement] = {'label': label,
                    'description': 'Each curve uses only the selected capture. All its algorithms share the executable and input generator. '
                        'Original results, including rejected experiments, remain available; captures from separate runs are not pooled.'}
                profile.update(profile_family=machines[machine], selector_label=machine, measurement_set=measurement,
                    architecture=profile.get('architecture', 'compiler-default' if profile.get('optimization') else 'recorded'),
                    optimization=profile.get('optimization', 'recorded'))
                profile['sample_choices'] = data.get('sample_choices') or ['3']
                profile.setdefault('aggregation', {'repetitions': 9, 'kept': 3})
                profile['algorithm_metadata'] = local
                for algorithm, meta in local.items():
                    metadata.setdefault(algorithm, meta)
                profiles[name] = profile
    for _, alias, source, original in sorted(alias_candidates):
        if (source, original) in source_names:
            aliases.setdefault(alias, source_names[(source, original)])
    names = sorted(metadata)
    groups = {}
    for name, meta in metadata.items():
        group = meta.get('group', 'other')
        groups.setdefault(group, []).append(name)
    default = next((name for name in profiles if name == 'dense--dense-macos-apple-m5-o2'), next(iter(profiles)))
    data = {'title': 'Hash measurements · complete catalog', 'profiles': profiles,
        'algorithms': names, 'algorithm_metadata': metadata,
        'profile_aliases': aliases,
        'profile_groups': [{'label': 'Physical machine / compiler', 'profiles': list(machines.values())}],
        'measurement_sets': measurements,
        'architecture_labels': {'compiler-default': 'Compiler default', 'recorded': 'Recorded target'},
        'optimization_labels': {'recorded': 'Recorded build flags'},
        'groups': [{'id': group, 'label': labels.get(group, group.replace('_', ' ').title()), 'algorithms': sorted(algorithms)}
                   for group, algorithms in sorted(groups.items())],
        'sample_choices': ['3', '5', '7', '9', 'all'], 'default_best': 7,
        'default_profile': default, 'default_bits': '64', 'default_mode': 'relative',
        'default_baseline': 'rapid_inline', 'default_highlight': 'fambo_next6',
        'default_selected': ['fambo_next6', 'fambo_next7', 'f6_split_c6', 'f6_split_e6',
            'f7_split_c7', 'f7_split_e7', 'rapid_inline', 'tembo5_inline'],
        'maximum_bytes': 1048576,
        'button_labels': {'tembo': 'MBO entries', 'references': 'All entries'},
        'selection_groups': {'tembo': [name for name in names if metadata[name].get('license') == 'Apache-2.0'],
            'references': names},
        'scope_note': 'All retained interactive profiles are selectable by physical machine/compiler, CPU target, '
            'optimization and measurement set. The dense sweep measures 119 entries at 459 exact lengths plus '
            'Short/Web mixtures. Each comparison uses algorithms measured together; separate captures remain separate. '
            'The M1 and M5 targets run on physical M5 Pro; x86 targets run on physical Zen5. '
            'Keep this HTML and its adjacent measurement files together for offline use.',
        'quality_note': 'Quality, width, licenses, notices and capabilities follow the selected capture. '
            'Eleven-sample captures support average best 3/5/7/9 or all 11. Original nine-sample viewers '
            'retain their recorded best-3 mean; unavailable averaging choices are not synthesized. '
            'All data files use gzip and native browser decompression.'}
    data['capture_status'] = {'pending_sources': pending}
    if pending:
        data['scope_note'] = 'Partial local catalog: requested captures are still pending. ' + data['scope_note']
    index = {'profiles': origins, 'algorithms': names, 'measurements': measurements,
             'source_profiles': sum(len(rows) for rows in origins.values()), 'unique_profiles': len(profiles),
             'pending_sources': pending}
    render_catalog(data, index, destination)


def render_catalog(data, index, destination):
    profiles, names, measurements = data['profiles'], data['algorithms'], data['measurement_sets']
    pending = data.get('capture_status', {}).get('pending_sources', {})
    external.write(data, destination, viewer.html)
    (destination / 'catalog-index.json').write_text(json.dumps(index, indent=2, sort_keys=True) + '\n')
    rows = []
    for identifier, measurement in measurements.items():
        matching = [profile for profile in profiles.values() if profile['measurement_set'] == identifier]
        algorithms = {name for profile in matching for name in profile['algorithms']}
        counts = sorted({len(profile['point_sizes']['exact']) if profile.get('sample_encoding') else
            len(next(iter(profile['algorithms'].values()))['exact']) for profile in matching})
        averages = sorted({','.join(profile['sample_choices']) for profile in matching})
        rows.append([measurement['label'], str(len(matching)), str(len(algorithms)),
            ', '.join(map(str, counts)), '; '.join(averages)])
    document = ['# Complete hash measurement catalog', '',
        '[Open the interactive viewer](visualizer.html) · [Dense Next6/Next7 study](../fambo_dual_loop_20261231/README.md)', '',
        'The catalog contains ' + str(len(profiles)) + ' distinct captured profiles, ' + str(len(names)) +
        ' algorithm names and ' + str(len(measurements)) + ' measurement sets. Each profile keeps its '
        'own measurements, physical host, compiler, CPU target, optimization and recorded averaging choices.', '',
        '## Controls', '',
        '- The View selector stays above the panels: Algorithms on one configuration, Workload comparison table, '
        'or One algorithm across configurations. The across-configurations view has an explicit Algorithm selector; '
        'switching views remembers the pin and does not reset smoothing or drawing choices. '
        'Machine/compiler, CPU target, optimization, averaging and measurement set are independent selectors. '
        'The banner aligns selectors and Reset on shared grid rows, places explanations below, and stacks Algorithm on narrow screens.',
        '- Draw selects Lines, Bands or Lines and bands in every chart view. Measurement range stays visible in all '
        'views and controls which ranges appear. Choosing a drawing mode with bands enables ranges if they were off; '
        'turning Measurement range off selects Lines. Smoothing remains independent and never enables bands.',
        '- Bands-only falls back to Lines with a visible message when requested bounds are unavailable. '
        'The drawing preference remains saved for captures with ranges. Redundant all-entry presets are hidden; '
        'Select all remains the bulk-selection action.',
        '- Each viewer remembers its full UI state in a one-year cookie: controls, algorithm/configuration selections, '
        'panel states, expanded sections, configuration breakdown and scroll positions. Direct file access uses '
        'browser storage instead. Explicit bookmark URLs take precedence over saved preferences. '
        'Invalid or incompatible saved state is ignored. Reset view in the sticky header restores default controls, selections and panels, '
        'closes detail sections and resets page, panel and table scroll positions; the reset state is saved.',
        '- Both desktop side panels scroll vertically within the viewport. Their headings and fold buttons stay '
        'at the top of the panel, below the sticky View selector. Panel scroll positions are saved with the UI. '
        'Narrow layouts use normal page scrolling.',
        '- Chevron buttons independently collapse the left controls and right comparison panel into narrow rails, '
        'giving the middle chart the released width. Bookmarks preserve both panel states. Collapsing the '
        'comparison panel in table-only mode enables Show algorithms and labels View as Workload table + focused chart. '
        'Reopening restores table-only mode, including after reload. An already enabled focused chart remains enabled.',
        '- Exact displays every measured coordinate. Short mix and Web mix retain their original input distributions.',
        '- Relative CPU, absolute CPU and throughput use the selected capture and averaging policy. '
        'Hover highlights the curve and legend temporarily; bookmarks retain the chosen comparison.',
        '- X axis selects the existing logarithmic spacing or linear byte spacing independently of the Y axis. '
        'Linear views use clean integer ticks. The transform applies equally to curves, bands and hover selection; '
        'measurements, rankings, comparison wins, smoothing weights and CSV values stay unchanged. Both axis choices '
        'persist across views, bookmarks and saved UI, and SVG labels record the selected scales.',
        '- Line smoothing is off by default. Choose a centered, triangular weighted average over 3, 5, 9, 17 or 33 '
        'neighboring measurement points. Only the chart and SVG change; tooltips, rankings and CSV retain measured values. '
        'Edges renormalize the available weights; sparse captures therefore smooth over wider byte ranges.',
        '- Band statistic independently chooses Observed min-max or Confidence interval for the mean. '
        'Confidence level selects 90%, 95% or 99%. The browser computes pointwise mean +/- t(level,10) * '
        'standard error from retained all-repetition means, repetition counts and standard errors; '
        'interval endpoints are not stored or downloaded. Confidence mode uses all eleven repetitions and '
        'suspends length smoothing in charts while confidence bands are enabled. The synchronized Average of selectors in '
        'Controls and Workload comparison remain selectable and always control table gains, point/configuration wins, '
        'ranking and comparison CSVs. Inline notes identify the chart-only all-sample policy; table summaries and filenames '
        'do not use a confidence label. Confidence level controls chart intervals, not confidence in workload wins. '
        'Turning bands off or switching back restores the chosen average and stored smoothing to charts. '
        'Selecting Confidence interval with bands off does not change these preferences. '
        'The [Student-t method](https://www.itl.nist.gov/div898/handbook/eda/section3/eda352.htm) assumes independent, '
        'approximately normal repetitions. It describes uncertainty in a mean, not individual timings or systematic bias. '
        'Relative intervals hold the recorded reference mean fixed; they are not confidence intervals for a ratio. '
        'Unavailable captures disable this option rather than inferring variance from min/max. '
        'Signed lower limits are retained; automatic axes use linear scale when needed, while logarithmic plots clip '
        'nonpositive limits at their visible floor. CSV retains the full signed interval. '
        'Confidence CSV/SVG filenames include the level (`ci90`/`ci95`/`ci99`) and effective all-sample policy.',
        '- Measurement range is independent of line smoothing: choose Off, Highlight only, Reference only or Both. '
        'Bands use 18% opacity. Highlight-only follows the active highlight and hover; reference-only keeps the reference band. '
        'In Observed min-max mode, bands show extrema over all repetitions, not confidence intervals or a range of selectable means. '
        'Average of best N changes the central line without trimming the band repetitions. CPU and throughput '
        'have separate extrema. In relative mode, both edges are 100 times the observed edge divided by the '
        'chosen reference mean; changing that mean can therefore rescale the band. '
        'Relative bounds use the same reference mean as the lines. Smoothing applies the same weights to both bounds. '
        'Historical captures without retained extrema stay line-only. '
        'Hover a curve, legend entry or comparison row, or focus its algorithm button, to move both highlight and band. '
        'Leaving hover or focus restores the selected highlight and its band without changing the bookmark. '
        'Highlight and Both modes include every displayed algorithm range in the axes to keep curves stationary during hover; '
        'Reference-only uses the reference bounds. '
        'Tooltips show unsmoothed means and bounds; bookmarks and saved UI retain both chart options.',
        '- Relative views keep a gray reference band around 100% when the selected range mode includes the reference, '
        'even if its algorithm curve is hidden. The same band statistic and any permitted smoothing apply to that band. Fastest uses the '
        'range of the winning selected algorithm at each coordinate; missing extrema are not synthesized.',
        '- Max above 100% and Max below 100% independently choose 5, 10, 20, 50, 100 percent or No restriction. '
        'For example, below 10 and above 20 fixes the axis at 90–120%. Curves and bands are clipped to the plot; '
        'tooltips, rankings and CSV keep all measurements. Both limits persist while absolute mode hides the controls. '
        'A logarithmic axis keeps a positive floor for a 100-percent lower limit.',
        '- Output width, recorded quality, license, notice, seeding, Starlark, streaming and constexpr filters '
        'use metadata attached to the selected capture.',
        '- Earlier nine-sample viewers retain their recorded best-three mean. Eleven-sample profiles '
        'provide mean best 3/5/7/9 and all eleven.', '',
        '- Workload comparison table chooses multiple configurations within one measurement set, '
        'including any subset of the twenty dense runs. Algorithm/group selections and capability filters '
        'apply across every checked configuration. The focused chart remains optional.',
        '- The right-side table reports Exact, Web and Short improvement, point-win percentages and '
        'configuration wins against the chosen reference. The independent Comparison byte range filters every workload. '
        'Overall gives equal weight to available workloads and configurations, '
        'rather than balancing physical hosts. Ties are not wins; incomplete measurements are excluded explicitly.',
        '- Chart workload and Ranking workload are separate selectors. Ranking workload can Follow chart workload '
        'or choose Overall, Exact, Web, Short or Algorithm name independently. Chart minimum/maximum bytes limit '
        'only the plotted workload. The table has independent comparison bounds. '
        'The ranking criterion independently chooses CPU improvement (or throughput gain), '
        'point-win percentage or configuration wins. Choose a named reference for either win criterion. '
        'Fastest uses improvement or gain because no candidate can beat the pointwise leader. '
        'Overall point wins average the available workload percentages; '
        'an overall configuration win uses the geometric mean of available workloads. Hover or focus a table '
        'algorithm to highlight its chart curve and legend temporarily without changing the bookmark.', '',
        '- Comparison byte range has minimum/maximum sliders and number fields, initially at the absolute measured limits. '
        'Full range restores those endpoints; full-range preferences follow new captures. Sliders step through recorded sizes, '
        'and number fields accept any whole-byte bound. The range filters gains, point wins, configuration wins and ranking. '
        'Exact uses key lengths; Short/Web use recorded maximum-length bounds without changing the input distributions. '
        'Workloads without points show No measurements; overall statistics omit them and count only measured configurations. '
        'Comparison bounds are independent of chart bounds and persist in bookmarks and saved UI. Table CSV exports '
        '`minimum_comparison_bytes` and `maximum_comparison_bytes` with blank statistics for unavailable measurements.',
        '- Ranked selection chooses Top 1 through Top 20, All candidates or Custom selection. It changes checked '
        'algorithms and chart curves using the selected ranking workload and CPU/throughput, point-win or '
        'configuration-win criterion. All matching algorithms is the default candidate source; Checked algorithms '
        'captures the current selection as a restricted pool. Reducing the count keeps that pool so increasing it '
        'restores candidates. Filters, configurations, averaging and ranking changes recompute the selection. '
        'Fastest uses the same candidate pool throughout. Manual algorithm/group changes return to Custom selection. '
        'Bookmarks and saved UI retain the count, source and restricted pool. If ranking removes the pinned '
        'algorithm, Algorithm moves to the highest-ranked remaining entry with a visible message.',
        '- Click an algorithm name in the workload table to select it in the View header and pin its chart across every checked configuration. '
        'Each configuration has a stable color and retains its own CPU target, optimization and captured means. '
        'Choose Lines, Bands or Lines and bands. Hover or focus another table row to preview its algorithm and header selection temporarily; '
        'the table selection follows the Algorithm displayed in the header independently of the algorithm Highlight selector. '
        'Leaving restores the pin. Preview indicators identify the saved algorithm or highlight. '
        'Hover a configuration curve, band or legend to emphasize it. '
        'Highlight configuration saves a persistent focus. Back restores the previous view and layout.',
        '- Configuration charts use the same workload, byte range, smoothing and relative limits as the algorithm chart. '
        'Relative values use the chosen reference within each configuration; Fastest considers the eligible ranked '
        'candidate pool or selected algorithms, independently of the pinned or previewed algorithm. Lines and Lines and bands '
        'also show every checked capture\'s reference curve in gray. They overlap at 100% in relative mode; absolute mode '
        'uses recorded reference timings. Configuration hover or a saved highlight emphasizes the matching reference in darker gray. '
        'The coincident 100% curves do not pick an arbitrary capture. Leaving restores the saved emphasis or all-gray curves; '
        'Bands-only hides reference curves. Reference lines use the same averaging, smoothing, limits and axes as targets, '
        'appear in SVG and matching tooltips, and do not add ranking or measurement CSV rows. A 6%-opacity gray reference '
        'envelope encloses the smallest normalized lower bound and largest upper bound across checked configurations at each size. '
        'Normalize each capture first; with smoothing, the envelope encloses the displayed smoothed reference bounds. '
        'Missing bounds are not filled; tooltips show per-size contributor counts. Hover or a saved configuration highlight '
        'overlays its matching reference band at 18% opacity, including in Reference-only mode. Leaving restores the saved '
        'highlight or the envelope alone. The envelope describes configuration spread, not a pooled confidence interval. '
        'Axes include all checked ranges and stay stationary during hover. '
        'Target bands use 12% opacity, rising to 22% for the focused configuration while others dim to 3.5%. '
        'Missing recorded ranges remain line-only; unavailable means are excluded explicitly. '
        'SVG and CSV export the displayed algorithm and configurations, including per-capture provenance. '
        'Bookmarks and saved UI retain the pin, drawing mode and configuration focus; hover previews are temporary.',
        '- Clicking an algorithm legend entry saves its highlight; hover or keyboard focus previews it and its Highlight selector, '
        'with a saved-choice indicator. Leaving restores the saved choice. Legends support Enter/Space to save the highlight '
        'and retain focus after redraw. Editing another control does not save a preview. '
        'Configuration legends similarly save the configuration highlight. Both selected algorithm '
        'and highlight persist in bookmarks and saved UI.',
        '- The details icon beside each algorithm name opens its configuration breakdown. Download table CSV for both aggregate '
        'and per-configuration rows. Bookmarks include configurations, table ordering and averaging. '
        'Eleven-sample data uses the v3 display precision: at most five significant digits, capped at four decimal places. '
        'Point wins use the published values; rounding can turn very close results into ties.', '',
        '## Data and offline use', '',
        '- `measurements.json.gz` is the Git LFS source for all numerical means, original view metadata, '
        'capture provenance, source-validation receipts and import/publication digests. Raw repetition JSON, logs, assembly, source snapshots '
        'and redundant CSV/SVG exports remain local research evidence.',
        '- `ranges.json.gz` adds observed extrema for the 29 dense, finalist and repeat profiles with exact capture '
        'provenance identities (all twenty CPU/compiler configurations in the dense set). Its receipts retain the raw '
        'archive checksums and repetition count. Bounds round outward at 0.01% of the published primary mean and '
        'use signed delta coding. Regenerate from retained archives with `sample_ranges.py --evidence PATH`.',
        '- `statistics.json.gz` adds two standard errors per coordinate, one for CPU and one for throughput, '
        'plus sample counts and provenance receipts for the same 29 verified eleven-repetition captures. '
        'It contains no raw repetitions or confidence-interval endpoints. Standard errors round upward '
        'at 0.0001% of the primary mean; the browser adds a half-unit allowance for the encoded mean precision. '
        'Regenerate with `sample_statistics.py --evidence PATH`; original archives and all repetition indices are verified.',
        '- Run `git lfs pull --include="mbo/hash/measurements/hash_all_20261231/*.json.gz"`, then '
        '`python3 mbo/hash/measurements/hash_all_20261231/bundle.py` to prepare all viewers. '
        'The generated browser files are ignored by Git. No third-party Python packages are required.',
        '- Keep the generated measurement directory structure for offline use. Focused viewers share the catalog\'s '
        'gzip `.data.js` files; the measurements are stored only once. Both HTTP and direct file access work.',
        '- Only the selected configurations\' files load, with at most two configurations loading concurrently. '
        'Native browser decompression reports a missing file explicitly. Each HTML/data file stays below 500 KiB.',
        '- After changing viewer sources, run `bundle.py --update-manifest` and commit the reviewed '
        '`generated-files.json` checksums. Normal preparation verifies that manifest. Publication accepts '
        'generated files only when their checksums match it. Gzip payloads are checked after decompression, while '
        'all surrounding script/HTML bytes remain checked; different zlib implementations can emit different transport '
        'bytes for the same data. Chunk filenames hash the uncompressed payload. The manifest supplies generated asset mappings '
        'automatically, so `release-site.json` does not list measurement-chunk filenames. '
        'Other untracked inputs and symlinks remain errors.',
        '- Export SVG and CSV from the viewer instead of retaining duplicated static representations. '
        '`catalog-index.json` maps every profile to its recorded viewer and identifier; mirrored captures share '
        'one profile while retaining every source reference and presentation group.', '',
        '## Measurement sets', '',
        tables.table(['Measurement set', 'Profiles', 'Algorithm names', 'Exact coordinates', 'Available means'],
                     sorted(rows, key=lambda row: row[0].casefold())), '']
    if pending:
        document[2:2] = ['**Partial local catalog:** requested source captures are still pending. '
            '`catalog-index.json` identifies the missing inputs.', '']
    (destination / 'README.md').write_text('\n'.join(document))
    print(json.dumps({'profiles': len(profiles), 'source_profiles': index['source_profiles'],
        'algorithms': len(names), 'measurement_sets': len(measurements)}))


def generate(destination, include_pending=False):
    bundle = module('published_catalog_bundle', MEASUREMENTS / 'hash_all_20261231/bundle.py')
    data = bundle.read()
    render_catalog(data['catalog'], data['index'], destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=MEASUREMENTS / 'hash_all_20261231')
    parser.add_argument('--include-pending', action='store_true')
    args = parser.parse_args()
    generate(args.output.resolve(), args.include_pending)
