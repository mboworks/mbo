# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate the one-product FamboFuse study from retained observations."""

import argparse
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
SPEC = importlib.util.spec_from_file_location('fuse_layout_support', ROOT.parent / 'fambo_tembo_layout_20261231/generate_report.py')
layout = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(layout)
support = layout.support
MACHINES = layout.MACHINES
STEMS = ('screen', 'rounds', 'post', 'mix', 'domain', 'lean')
SOURCE_PREFIX = 'mbo/hash/measurements/fambo_fuse_20261231/'


def validate_snapshot(path, expected):
    with lzma.open(path, 'rt') as stream:
        sources = json.load(stream)
    actual = {name: hashlib.sha256(value.encode()).hexdigest() for name, value in sources.items()}
    if actual != expected:
        raise ValueError('source snapshot digest mismatch: ' + str(path))
    for name, digest in actual.items():
        if name.endswith('.h') and (name.startswith(SOURCE_PREFIX) or name == 'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h'):
            if hashlib.sha256((REPO / name).read_bytes()).hexdigest() != digest:
                raise ValueError('implementation differs from retained source: ' + name)


def quality():
    result = {}
    for directory in sorted(ROOT.glob('quality*')):
        if not directory.is_dir() or not (directory / 'provenance.json').exists():
            continue
        provenance = json.loads((directory / 'provenance.json').read_text())
        validate_snapshot(directory / 'candidate-sources.json.xz', provenance['candidate_sources'])
        fingerprints = json.loads((directory / 'verification.json').read_text())
        full = directory / 'full-results.json'
        if full.exists():
            for entry in json.loads(full.read_text()):
                parsed = support.REPORT._parse_smhasher(support.evidence_text(directory / entry['log']), entry['returncode'])
                result[entry['candidate']] = {**parsed, 'scope': 'full', 'verification': fingerprints[entry['candidate']], 'log': str(directory.relative_to(ROOT) / (entry['log'] + '.xz'))}
        screen = directory / 'screen-results.json'
        if screen.exists():
            for entry in json.loads(screen.read_text()):
                name = entry['candidate']
                if name in result:
                    continue
                passed = entry.get('passed', entry.get('returncode') == 0)
                logs = [row['log'] for row in entry.get('results', [entry])]
                result[name] = {'verdict': 'UNKNOWN' if passed else 'FAIL', 'scope': 'focused', 'verification': fingerprints[name], 'logs': [str(directory.relative_to(ROOT) / (log + '.xz')) for log in logs]}
    result['fambo_fuse_u1'] = {**result['fambo_fuse'], 'equivalent_to': 'fambo_fuse'}
    return result


def profiles():
    result = {}
    for stem in STEMS:
        names = json.loads((ROOT / (stem + '_benchmark.algorithms.json')).read_text())
        for machine, label in MACHINES.items():
            name = stem + '-' + machine
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            validate_snapshot(ROOT / 'captures' / (name + '.sources.json.xz'), provenance['sources'])
            profile = support.load_profile(ROOT / 'captures', name, names, label + ' / ' + stem, exact_count=116)
            if profile['context'].get('library_version') != '1.10.0':
                raise ValueError('benchmark library version mismatch')
            profile['maximum_bytes'] = 1048576
            result[name] = profile
    name = 'lean-macos-repeat'
    names = json.loads((ROOT / 'lean_benchmark.algorithms.json').read_text())
    provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
    validate_snapshot(ROOT / 'captures' / (name + '.sources.json.xz'), provenance['sources'])
    result[name] = support.load_profile(ROOT / 'captures', name, names, MACHINES['macos'] + ' / isolated Lean repeat', exact_count=116)
    result[name]['maximum_bytes'] = 1048576
    result['lean-macos']['label'] += ' / initial screen; see isolated repeat'
    return result


def metadata(names, qualifications):
    old = json.loads((ROOT.parent / 'fambo_search_20261230/algorithm_metadata.json').read_text())['algorithms']
    result = {}
    identities = {'fambo_api': 'fambo', 'fambo6_u1': 'fambo_next6', 'fambo_fuse_original': 'fambo_next6', 'tembo5_inline': 'tembo_5_4'}
    for name in names:
        row = copy.deepcopy(old[identities.get(name, name if name in old else 'fambo_next6')])
        row['group'] = 'fuse' if name.startswith('fambo_fuse') and name != 'fambo_fuse_original' else 'controls'
        if name in qualifications:
            record = qualifications[name]
            row['quality'] = record['verdict'].lower()
            row['quality_label'] = record['verdict'] + (' ' + str(record['passed']) + '/' + str(record['total']) if record['scope'] == 'full' else ' · focused tests')
        result[name] = row
    return result


def make_viewer(data, qualifications, screens=False):
    data = {name: value for name, value in data.items() if
            ((name.startswith(('domain-', 'lean-')) and name != 'lean-macos') != screens)}
    names = sorted({name for profile in data.values() for name in profile['algorithms']})
    meta = metadata(names, qualifications)
    payload = {'title': 'FamboFuse one-product finalizer experiments', 'profiles': data, 'algorithms': names,
        'maximum_bytes': 1048576, 'default_profile': 'screen-macos' if screens else 'lean-macos-repeat', 'default_bits': '64',
        'default_baseline': 'fambo_next6', 'default_highlight': 'fambo_fuse' if screens else 'fambo_fuse_l102',
        'default_selected': ['fambo_next6', 'fambo_api', 'tembo5_inline', 'fambo_fuse', 'fambo_fuse_d211s', 'fambo_fuse_l102', 'rapid_inline'],
        'algorithm_metadata': meta,
        'groups': [{'id': group, 'label': label, 'algorithms': [name for name in names if meta[name]['group'] == group]} for group, label in (('fuse', 'FamboFuse · experimental finalizers'), ('controls', 'Established controls'))],
        'profile_groups': [{'label': stem.title(), 'profiles': [name for name in data if name.startswith(stem + '-')]} for stem in STEMS],
        'selection_groups': {'tembo': [name for name in names if meta[name]['group'] == 'fuse'], 'references': names},
        'button_labels': {'tembo': 'FamboFuse candidates', 'references': 'All entries'},
        'complete_viewer_path': '../hash_visualizer.html',
        'scope_note': 'Exploratory generic -O2 timings; constant seed 5381; nine randomized repetitions. Each profile times 116 exact sizes and 18 Short/Web mixtures together. Report aggregates use nonempty core exact sizes. Different profiles remain separate experiments.',
        'quality_note': 'Full results retain their actual 188-test count. A focused failure is FAIL; passing selected families is not full qualification. The Original control preserves FamboNext6 values. One-product short-path-preserving candidates retain two final products at lengths up to 16.'}
    result = layout.viewer.html(payload)
    if len(result.encode()) >= 500 * 1024:
        raise ValueError('viewer exceeds artifact limit')
    return result


def plot(destination, name, profile):
    names = list(profile['algorithms'])
    if name.startswith('domain-'):
        names = ['fambo_next6', 'fambo_fuse_d158s', 'fambo_fuse_d211s', 'fambo_fuse_arx6_keep_short', 'rapid_inline']
    for kind, workload, metric, low, high in (('relative', 'exact', 'cpu_ns', 1, 1048576), ('medium', 'exact', 'cpu_ns', 17, 64), ('bulk', 'exact', 'gib_per_second', 8192, 1048576), ('web', 'web', 'gib_per_second', 1, 4096)):
        ref = {point['bytes']: point[metric] for point in profile['algorithms']['fambo_next6'][workload]}
        values = {algo: {str(p['bytes']): {'best': 100 * p[metric] / ref[p['bytes']] if kind == 'relative' else p[metric]} for p in profile['algorithms'][algo][workload] if low <= p['bytes'] <= high} for algo in names}
        support.REPORT._svg_plot(path=str(destination / (name + '-' + kind + '.svg')), data=values, algos=names,
            title=profile['label'], subtitle='FamboNext6 = 100%; lower uses less CPU' if kind == 'relative' else 'Lower uses less CPU' if metric == 'cpu_ns' else 'Higher processes more bytes per second',
            y_label='Relative CPU (%)' if kind == 'relative' else 'CPU ns / hash' if metric == 'cpu_ns' else 'GiB / second', x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)',
            linear_y=True, palette=(*support.COLORS, '#a06930', '#6f7380', '#a73c65', '#1f6575', '#895a25'), highlight='fambo_fuse_l102' if name.startswith('lean-') else 'fambo_fuse_d211s' if name.startswith('domain-') else 'fambo_fuse' if 'fambo_fuse' in names else 'fambo_next6')


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    data, qualified = profiles(), quality()
    (destination / 'qualification.json').write_text(json.dumps(qualified, indent=2, sort_keys=True) + '\n')
    document = ['# FamboFuse: one-product finalizer experiments', '',
        '[Open the standalone interactive viewer](visualizer.html). Select a profile, algorithms, highlight, size range, absolute/relative CPU, or throughput; export SVG or CSV.', '',
        'FamboFuse names experimental replacements for FamboNext6’s two-product finalizer. The seed preparation, six-lane recurrence, medium prefix products, bulk unrolling, tail mapping, and documented MBO constant table remain shared. These are measurement-only implementations; the public Fambo hash and defaults are unchanged.', '',
        '## Outcome', '',
        'The corrected `fambo_fuse_d211s` finalizer passes the actual-source full SMHasher3 battery. It retains the established two-product path through 16 bytes and uses one final widening product above 16 bytes. The removed product is replaced by feed-forward, three add/rotate/XOR pairs, and separate length injection; seed preparation and the other per-block products remain.', '',
        support.table(['Candidate', 'Full quality', *[label + ' aggregate CPU vs Next6' for label in MACHINES.values()]], [[f'`{name}`', qualified[name]['verdict'] + ' ' + str(qualified[name].get('passed', '?')) + '/' + str(qualified[name].get('total', '?')), *[layout.percent(layout.score(data['lean-macos-repeat' if machine == 'macos' else 'lean-' + machine], name)) for machine in MACHINES]] for name in ('fambo_fuse_d211s','fambo_fuse_l102')]), '',
        'This proves that the second final product is not required for the recorded quality result. It does not establish a faster replacement. These screens do not change the recommended qualified Fambo candidate or public hash defaults.', '',
        'The Lean follow-up removes the extra left constant and tests omission of the right constant, a shorter mixing chain, and simpler length tags. `fambo_fuse_l102` retains three pairs and the rotated length tag, but needs only 17 M5 finalizer instructions. Its full result is **188/188**. The fewer-instruction two-pair variants fail focused quality; the cheaper unrotated length tags fail TwoBytes. Both qualified one-product variants remain slower than FamboNext6 in the recorded M5 runs.', '',
        'The isolated M5 Lean repeat uses 0.01 s minimum per repetition. Archive processing briefly overlapped the first M5 Lean screen; conclusions use the isolated repeat. The first screen remains retained and labelled. Other captures use 0.005 s; each retains nine repetitions.', '',
        '[Rejected finalizer screens](screens.html) remain available separately. Hover a curve or its legend to temporarily show its color and bold line/legend, independently of the saved highlight.', '',
        '## Performance', '',
        'Percent CPU relative to FamboNext6 within the same executable; negative uses less CPU. Exact, Short, and Web receive equal weight; Exact uses nonempty core sizes. These are exploratory screens, not repeated promotion confirmations.', '']
    for stem in ('lean', 'domain', 'screen', 'rounds', 'post', 'mix'):
        names = list(data[stem + '-macos']['algorithms'])
        rows = []
        for name in names:
            cells = [f'`{name}`'] + [layout.percent(layout.score(data['lean-macos-repeat' if stem == 'lean' and machine == 'macos' else stem + '-' + machine], name)) for machine in MACHINES]
            q = qualified.get(name)
            cells.append((q['verdict'] + ' ' + str(q['passed']) + '/' + str(q['total'])) if q and q['scope'] == 'full' else q['verdict'] + ' · focused' if q else 'PASS 188/188 · control')
            rows.append(cells)
        document += ['### ' + stem.title(), '', support.table(['Algorithm', 'M5 Clang CPU', 'Zen5 GCC CPU', 'Zen5 Clang CPU', 'Quality'], rows), '']
    document += ['## Length-domain failures', '',
        '- Initial fusion placed the length in the low input byte. `1000` and `10000` reached identical state; changing constants or the final mixing cannot recover information already lost.',
        '- Moving the tag into the left word fixed that pair but created sparse overlapping-load collisions. With seed 1 and a 32-bit block `0x00020002` at byte offset 3, lengths 17 and 19 collided.',
        '- Domain candidates add the rotated length to the right state. The established two-product short path is retained for lengths up to 16. The remaining finalizer uses exactly one widening product.',
        '- Focused tests reject failed families before running the full battery. Only actual-source full 188/188 results qualify new output values.', '',
        '## Mixing and constants', '',
        '- Initial: bare MUM, XOR rotations, add/rotate/XOR, alternate rotations, a post shift, and unchanged-short controls.',
        '- Rounds: two or three add/rotate/XOR pairs before the single widening product.',
        '- Post: one widening product followed by XOR/add/rotation mixing of its two halves.',
        '- Tune: eight mixing recipes × eight pairs from the MBO table × four rotation pairs; 256 heuristic candidates. Sixteen recipes proceeded to actual-source focused tests with the short path retained.',
        '- Mix: eight recipes with feed-forward and revised length placement across the same 256-case grid. Ten proceeded to actual-source avalanche tests; three also retained the established short path.',
        '- Lean: 192 recipes compare two/three post-mix pairs, four right-side constant choices, eight rotation pairs, and three length placements. Every input bit at lengths 20, 32, 64, and 128 is checked with 1024 samples per seed; eight recipes proceed to actual-source focused tests. Only the survivor receives the full battery.',
        '- Domain: corrected length placement for those three recipes and a three-pair pre-mix control with the established short path.',
        '- Heuristic results retain 256 samples per selected input bit, sparse permutations, numeric text, seed and source. They are not substitutes for SMHasher qualification.', '',
        '## Measurement and evidence', '',
        '- Hosts: M5 Pro with Clang 23.1.5; Zen5 with GCC 15.2 and Clang 23.1.7. Cached compilers and Google Benchmark 1.10.0; generic `-O2`, exceptions disabled, seed 5381.',
        '- Each algorithm: 116 exact sizes from 1 byte through 1 MiB, including dispatch/unroll boundaries, and 18 Short/Web mixtures. Nine randomized repetitions; all observations, compiler/source/binary hashes, and commands are retained.',
        '- Quality and builds finish before Linux timings start. Local timings run separately from local builds and correctness probes. Normal desktop/system services remain active on M5.',
        '- Finalizer assembly: M5 has two multiply instructions for one widening product, versus four for the original two products (27 vs 17 total instructions). Zen5 GCC has one `mulq` versus two (31 vs 16 instructions); Clang has one versus two (29 vs 12 instructions). See `codegen/finalizer-*.json`; these probes exclude prefix, loop, seed preparation, and short-input products.',
        '- [Quality results and logs](qualification.json), [`captures/`](captures/), [`proofs/`](proofs/), and [`codegen/`](codegen/). SMHasher3 revision `6ab4343396fbe0f7a1c7ac4f01d0eb9acffe4202`; canonical LE/BE fingerprints are pinned.',
        '- Cross-compiler proofs cover 787,008 inputs per hash, three patterns, four seeds, every length through 4096 and alignments 0–15, plus large buffers through 1 MiB. These prove implementation consistency, not statistical quality.',
        '- Controls retain their existing licenses. MBO candidates are Apache-2.0; rapid is the existing MIT reference with its notice requirement. The experiment uses MBO’s table and generic arithmetic/bit mixing.', '',
        '## Charts and complete tables', '']
    for name, profile in data.items():
        (destination / (name + '.csv')).write_text(support.csv_text(profile))
        plot(destination, name, profile)
        document += ['### ' + profile['label'], '', f'![Relative CPU]({name}-relative.svg)', '', f'[Medium latency]({name}-medium.svg) · [Bulk throughput]({name}-bulk.svg) · [Web throughput]({name}-web.svg) · [Complete CSV]({name}.csv)', '']
    (destination / 'README.md').write_text('\n'.join(document))
    (destination / 'visualizer.html').write_text(make_viewer(data, qualified))
    (destination / 'screens.html').write_text(make_viewer(data, qualified, screens=True))
    layout.viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
