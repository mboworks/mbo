# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Publish the complete hash registry in the offline comparison viewer."""

import base64
import copy
import csv
import gzip
import importlib.util
import io
import json
import lzma
import re
from pathlib import Path
import statistics
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
MEASUREMENTS = ROOT.parent
PROFILES = {
    'macos-all': 'M5 Pro / Clang 23.1.5 / all algorithms',
    'linux-gcc-all': 'Zen5 / GCC 15.2 / all algorithms',
    'linux-clang-all': 'Zen5 / Clang 23.1.7 / all algorithms',
}
GROUPS = {
    'candidates': 'Fambo candidates',
    'mbo': 'MBO 64-bit hashes',
    'tembo_multiply': 'Tembo · multiply reduction',
    'tembo_xor': 'Tembo · XOR reduction',
    'tembo_length': 'Tembo · explicit length mixing',
    'references': 'Reference 64-bit hashes',
    'native128': 'Native 128-bit hashes',
    'inlining': 'Entry-point inlining controls',
}


def publish_documentation(directory):
    """Link derived chart/CSV references to reproducible viewer selections."""
    spec = importlib.util.spec_from_file_location('publication_tables',
        MEASUREMENTS.parents[2] / 'tools/align_markdown_tables.py')
    formatter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(formatter)
    profiles = {}
    for page in sorted(directory.glob('*.html')):
        match = re.search(r'<script[^>]+id="measurement-data"[^>]*>(.*?)</script>', page.read_text(), re.DOTALL)
        if not match:
            continue
        data = json.loads(gzip.decompress(base64.b64decode(match[1]))) if 'data-encoding="gzip-base64"' in match[0] else json.loads(match[1])
        for name, profile in data['profiles'].items():
            if not profile.get('deferred'):
                profiles.setdefault(name, page.name)
    for path in directory.glob('*.md'):
        text = path.read_text()

        def link(match):
            label, href = match.groups()
            target = Path(href.split('#')[0])
            if target.is_absolute() or '://' in href:
                return match[0]
            if target.parts and target.parts[0] == 'proofs':
                return f'[{label}](../hash_all_20261231/README.md#data-and-offline-use)'
            if target.parts and target.parts[0] in ('codegen', 'captures', 'runners', 'summaries'):
                return f'`{href}` (local evidence)'
            if target.suffix not in ('.svg', '.csv') and not href.endswith('.csv.xz'):
                return match[0]
            name = next((name for name in sorted(profiles, key=len, reverse=True)
                         if target.name.removeprefix('comparison-').removeprefix('candidates-').startswith(name + '-'
                         ) or target.name == name + '.csv'), None)
            if not name:
                return match[0]
            workload = 'web' if '-web' in target.stem else 'short' if '-short' in target.stem else 'exact'
            options = {'profile': name, 'workload': workload}
            if '-bulk' in target.stem:
                options.update(minimum='8192', maximum='1048576')
            elif '-medium' in target.stem:
                options.update(minimum='17', maximum='64')
            elif '-loop' in target.stem:
                options.update(minimum='512', maximum='4096')
            return f'[{label}]({profiles[name]}#{urlencode(options)})'

        rewritten = re.sub(r'!?\[([^\]]+)\]\(([^)]+)\)', link, text)
        lines = []
        for line in rewritten.splitlines(keepends=True):
            csv_links = re.findall(r'\[[^\]]+\.csv(?:\.xz)?\]\(([^)]+)\)', line)
            if csv_links and len(set(csv_links)) == 1:
                remaining = re.sub(r'\[[^\]]+\.csv(?:\.xz)?\]\([^)]+\)', '', line).strip(' ·,\n')
                if not remaining:
                    line = f'[Export CSV]({csv_links[0]})\n'
            if line.lstrip().startswith('|'):
                cells = re.split(r'(?<!\\)\|', line)
                for index, cell in enumerate(cells):
                    links = re.findall(r'\[[^\]]+\]\(([^)]+)\)', cell)
                    remaining = re.sub(r'\[[^\]]+\]\([^)]+\)', '', cell).replace('<br>', '').strip(' ,\n')
                    if len(links) > 1 and len(set(links)) == 1 and not remaining:
                        cells[index] = f' [Viewer / export]({links[0]}) '
                line = '|'.join(cells)
                if not line.endswith('\n'):
                    line += '\n'
            lines.append(line)
        rewritten = ''.join(lines)
        rewritten = rewritten.replace('Complete CSV parts retain medians and CVs.',
            'Local full-precision exports also retain medians and CVs; the shared viewer stores its selectable means.')
        rewritten = rewritten.replace('Keep `visualizer.html`, `viewer-files.json` and the adjacent '
            '`measurements-*.data.js` files together for offline use.',
            'Prepare the viewers from the single LFS bundle and keep the generated directory structure for offline use.')
        if rewritten != text:
            notice = ('Chart and CSV links open the corresponding viewer selection. Use its SVG/CSV export controls. '
                      'Raw repetitions, assembly and runner logs remain local research evidence.\n\n')
            if notice not in rewritten:
                first = rewritten.find('\n\n')
                rewritten = rewritten[:first + 2] + notice + rewritten[first + 2:]
        rewritten = formatter.align_text(rewritten)
        if rewritten != text:
            path.write_text(rewritten)


def html(data, *, compact_markup=False):
    source = MEASUREMENTS / 'visualizer'
    compact = copy.deepcopy(data)
    for profile in compact['profiles'].values():
        profile.pop('context', None)
        profile.pop('binary_sha256', None)
        if profile.get('sample_encoding') or profile.get('deferred') or profile.get('external_data'):
            continue
        for workloads in profile['algorithms'].values():
            for points in workloads.values():
                for point in points:
                    point.pop('median_cpu_ns', None)
                    point.pop('cpu_cv', None)
                    for key in list(point):
                        if key.startswith(('cpu_best', 'gib_best')) or key in (
                                'mean_cpu_ns', 'median_gib_per_second', 'mean_gib_per_second'):
                            point.pop(key)
                    point['cpu_ns'] = round(point['cpu_ns'], 4)
                    point['gib_per_second'] = round(point['gib_per_second'], 4)
    text = json.dumps(compact, separators=(',', ':'), sort_keys=True).encode()
    compressed = io.BytesIO()
    # GzipFile fixes the timestamp and platform header across Python versions.
    with gzip.GzipFile(filename='', mode='wb', fileobj=compressed, mtime=0) as stream:
        stream.write(text)
    payload = base64.b64encode(compressed.getvalue()).decode()
    result = (source / 'template.html').read_text()
    if compact_markup:
        # Keep the largest self-contained snapshots within their artifact
        # budget. Compact template/CSS indentation before inserting the
        # measurements; shared sources stay readable and formatted.
        result = re.sub(r'  <body>.*?</body>', lambda match: '  <!-- prettier-ignore -->\n  ' +
            '\n'.join(line.lstrip() for line in match[0].splitlines()), result, flags=re.DOTALL)
    style = (source / 'style.css').read_text().strip()
    style += '\nfieldset.wide .choices { grid-template-columns: 1fr; }'
    if compact_markup:
        style = '\n'.join(line.lstrip() for line in style.splitlines())
        result = result.replace('<style>', '<!-- prettier-ignore -->\n    <style>')
    result = result.replace('/*__STYLE__*/', style)
    result = result.replace('id="measurement-data"', 'id="measurement-data" data-encoding="gzip-base64"')
    result = result.replace('"__DATA__"', payload)
    return result.replace('/*__SCRIPT__*/', (source / 'viewer.mjs').read_text().strip().replace('</script', '<\\/script'))


def generate(focused, destination, load_profile, report, table, pretty_json):
    spec = importlib.util.spec_from_file_location('hash_viewer_metadata', ROOT / 'metadata.py')
    metadata_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(metadata_module)
    metadata, sources = metadata_module.build(report)
    entries = json.loads((ROOT / 'all_algorithms.json').read_text())
    names = [entry['name'] for entry in entries]
    profiles = {name: load_profile(ROOT / 'captures-all', name, names, label)
                for name, label in PROFILES.items()}
    source_sets = [json.loads((ROOT / 'captures-all' / f'{name}.provenance.json').read_text())['sources']
                   for name in PROFILES]
    if any(value != source_sets[0] for value in source_sets):
        raise ValueError('all-algorithm profiles used different sources')
    current_quality = json.loads((ROOT / 'quality-current/provenance.json').read_text())
    candidate_key = 'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h'
    if source_sets[0][candidate_key] != current_quality['candidate_sources'][candidate_key]:
        raise ValueError('all-algorithm measurements differ from current qualification')
    for entry in json.loads((ROOT / 'quality-current/full-results.json').read_text()):
        with lzma.open(ROOT / 'quality-current' / (entry['log'] + '.xz'), 'rt') as stream:
            result = report._parse_smhasher(stream.read(), entry['returncode'])
        if (result.get('passed'), result.get('total'), result.get('verdict')) != (188, 188, 'PASS'):
            raise ValueError('current candidate failed full qualification')
    for name, profile in profiles.items():
        with lzma.open(destination / f'{name}-data.json.xz', 'wt') as stream:
            stream.write(json.dumps(profile, sort_keys=True, separators=(',', ':')))
        output = io.StringIO(newline='')
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(['algorithm', 'bits', 'workload', 'bytes', 'cpu_ns', 'gib_per_second', 'median_cpu_ns', 'cpu_cv'])
        for algorithm, workloads in profile['algorithms'].items():
            for workload, points in workloads.items():
                for point in points:
                    writer.writerow([algorithm, metadata[algorithm]['bits'], workload,
                                     *(point[key] for key in ('bytes', 'cpu_ns', 'gib_per_second', 'median_cpu_ns', 'cpu_cv'))])
        (destination / f'{name}.csv').write_text(output.getvalue())
    data = {**focused,
        'title': 'Hash algorithm comparisons',
        'default_profile': 'macos-all',
        'profile_groups': [
            {'label': 'All algorithms', 'profiles': list(PROFILES)},
            {'label': 'Fambo candidates · generic', 'profiles': ['macos-generic', 'linux-gcc-generic', 'linux-clang-generic']},
            {'label': 'Fambo candidates · CPU-targeted', 'profiles': ['macos-m5', 'linux-gcc-zen5', 'linux-clang-zen5']},
            {'label': 'Fambo candidates · runtime seed', 'profiles': ['macos-runtime', 'linux-gcc-runtime', 'linux-clang-runtime']},
        ],
        'algorithms': names, 'profiles': {**profiles, **focused['profiles']},
        'algorithm_metadata': metadata,
        'default_bits': '64', 'default_baseline': 'rapid_inline', 'default_highlight': 'fambo_next6',
        'default_selected': ['fambo_next6', 'fambo_next7', 'fambo_inline', 'rapid_inline', 'mumbo', 'xxh3',
                             'jumbo', 'murmur3_128', 'xxh3_128'],
        'groups': [{'id': group, 'label': label,
                    'algorithms': sorted(entry['name'] for entry in entries if entry['group'] == group)}
                   for group, label in GROUPS.items()],
        'selection_groups': {
            'tembo': [entry['name'] for entry in entries if entry['group'] in
                      ('candidates', 'mbo', 'tembo_multiply', 'tembo_xor', 'tembo_length')],
            'references': [entry['name'] for entry in entries if entry['group'] in
                           ('candidates', 'references', 'inlining')],
        },
        'button_labels': {'tembo': 'MBO + Tembo', 'references': 'Candidates + references'},
        'quality_note': 'All four Fambo candidates pass 188/188. Quality filters use recorded results; focused failures and untested output widths remain explicit. Streaming may provide a different output width; see algorithm details.',
    }
    finalist_path = MEASUREMENTS / 'fambo_finalists_20261230/generate_report.py'
    if finalist_path.exists():
        spec = importlib.util.spec_from_file_location('fambo_finalist_report', finalist_path)
        finalists = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(finalists)
        data = finalists.extend_viewer(data)
        sources.update(data.pop('finalist_metadata_sources'))
    manifest = {**data, 'profiles': {name: (
        f'../fambo_finalists_20261230/{name.removeprefix("finalists-")}-data.json.xz'
        if name.startswith('finalists-') else f'{name}-data.json.xz') for name in data['profiles']}}
    (destination / 'data.json').write_text(pretty_json(manifest))
    (destination / 'algorithm_metadata.json').write_text(pretty_json({'algorithms': metadata, 'sources': sources}))
    viewer = html(data)
    if len(viewer.encode()) >= 500 * 1024:
        raise ValueError('offline viewer exceeds the repository artifact limit')
    (destination / 'visualizer.html').write_text(viewer)
    (destination.parent / 'hash_visualizer.html').write_text(viewer)
    document = ['# Hash algorithm comparison', '',
        '[Open the interactive viewer](https://mboworks.github.io/mbo/hash/) or save the [standalone HTML](hash_visualizer.html) for offline use.', '',
        'The complete-registry profiles contain **46 algorithms and variants**: the public 64-bit hashes,',
        'three native 128-bit outputs, all eleven Tembo multiply variants, their eleven XOR counterparts,',
        'three explicit-length variants, the four Fambo candidates, and the retained entry-point controls.', '',
        'Three fresh generic `-O2` profiles cover M5 Clang and Zen5 GCC/Clang. Each has 3772 cases and nine',
        'randomized repetitions across 64 exact lengths and 18 mixed workloads. The nine focused candidate',
        'profiles remain available separately; algorithms absent from a focused profile are not mixed into it.', '',
        'The [Fambo finalist study](fambo_finalists_20261230/README.md) adds twelve confirmation profiles',
        'with normal API, old facade, seed and registration-order controls, extending exact sizes to 1 MiB.',
        'Its additional algorithms appear only in those profiles; the original complete-registry measurements',
        'remain available with their recorded source versions.', '',
        '## Viewer controls', '',
        '- Output width: 64-bit only, 128-bit only, or both. Only native 128-bit implementations are measured.',
        '- SMHasher: any result, PASS, FAIL, or unknown/untested. Scores retain their actual battery size.',
        '- Starlark, streaming, constexpr support, seed/key handling, algorithm license, and additional notices.',
        '- Family group checkboxes select or clear visible members; a gray mixed state marks partial selection.',
        '- Algorithm selection, highlighting, exact/mixed workloads, CPU/throughput, and absolute/relative values.',
        '- URL bookmarks and SVG/CSV exports. Hidden selections survive width and capability changes.', '',
        'Unknown status is not failure or lack of support. A 128-bit SMHasher result does not qualify a separate',
        '64-bit truncation. Jumbo provides native 128-bit one-shot hashing and a 64-bit streaming face;',
        'the details table identifies the streaming output width.', '',
        'License and additional-notice metadata derives from the existing hash metadata and the project',
        '[LICENSE](https://github.com/mboworks/mbo/blob/main/LICENSE) and',
        '[NOTICE](https://github.com/mboworks/mbo/blob/main/NOTICE). The notice filter identifies additional',
        'third-party notices and does not replace the project license.', '',
        'The HTML embeds compressed data and needs no server, third-party client library, or network fetch.',
        'It uses the browser\'s native gzip decompression. Original observations, precise CSVs, commands,',
        'source snapshots, compiler/binary hashes, and current Fambo qualification are retained alongside it.', '',
        '## Recorded capabilities', '',
        table(['Algorithm', 'Bits', 'SMHasher', 'Starlark', 'Streaming', 'License', 'Additional notice'],
              [[f'`{name}`', metadata[name]['bits'], metadata[name]['quality_label'],
                'yes' if metadata[name]['starlark'] else 'no',
                metadata[name].get('streaming_note') or ('yes' if metadata[name]['streaming'] else 'no'),
                metadata[name]['license'], 'required' if metadata[name]['notice_required'] else 'none']
               for name in sorted(names)]), '']
    for name, profile in profiles.items():
        reference = {workload: {point['bytes']: point['cpu_ns']
                                for point in profile['algorithms']['rapid_inline'][workload]}
                     for workload in ('exact', 'short', 'web')}
        rows = []
        for algorithm in sorted(names):
            ratios = [100 * (statistics.geometric_mean(point['cpu_ns'] / reference[workload][point['bytes']]
                       for point in profile['algorithms'][algorithm][workload]) - 1)
                      for workload in ('exact', 'short', 'web')]
            rows.append([f'`{algorithm}`', metadata[algorithm]['bits'], *(f'{value:+.2f}%' for value in ratios)])
        document += [f'## {profile["label"]}', '',
            'Negative values use less CPU than the inlined 64-bit reference. Output widths are shown explicitly;',
            'a native 128-bit hash performs different work from a 64-bit hash.', '',
            table(['Algorithm', 'Bits', 'Exact CPU vs inline rapid', 'Short CPU vs inline rapid', 'Web CPU vs inline rapid'], rows), '',
            f'[All measurements as CSV](fambo_search_20261230/{name}.csv).', '']
    document += ['## Reproduction', '',
        'The benchmark derives its registry from `algo::AllAlgorithms` and `algo::TemboXorAlgorithms`;',
        'the explicit length modes match the existing benchmark registrations. Capability metadata derives from',
        '`hash_algorithms.json`, committed SMHasher logs/bundles, the Tembo quality records, and Fambo qualification.', '',
        '```sh', 'python3 mbo/hash/experimental/prepare.py --output /tmp/mbo-hash-research',
        'cd /tmp/mbo-hash-research',
        'python3 mbo/hash/measurements/fambo_search_20261230/generate_report.py', '```', '',
        'Raw `captures-all/` archives are split below the file-size limit without discarding observations.',
        'Every profile records the ordered archive list and hashes, exact build/run commands, and source snapshots.', '']
    (destination.parent / 'hash_comparison_20261230.md').write_text('\n'.join(document))
    return data
