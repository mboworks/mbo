# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Regenerate output-preserving Tembo5 analysis and the combined offline viewer."""

import argparse
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
spec = importlib.util.spec_from_file_location('tembo5_fuse_report', ROOT.parent / 'fambo_fuse_20261231/generate_report.py')
fuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fuse)
layout, support = fuse.layout, fuse.support
MACHINES = layout.MACHINES
CANDIDATES = ('tembo5_lean_short', 'tembo5_end_bulk', 'tembo5_end_large', 'tembo5_preload_final', 'tembo5_outline_bulk')
SOURCES = ('mbo/hash/hash_tembo.h', 'mbo/hash/hash_internal_util.h',
           'mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h',
           'mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h')
MANIFEST = json.loads((ROOT / 'screen_benchmark.manifest.json').read_text())


def load_profiles():
    result = {}
    for stem in ('screen', 'reverse'):
        names = json.loads((ROOT / (stem + '_benchmark.algorithms.json')).read_text())
        for machine, label in MACHINES.items():
            name = stem + '-' + machine
            provenance = json.loads((ROOT / 'captures' / (name + '.provenance.json')).read_text())
            with lzma.open(ROOT / 'captures' / (name + '.sources.json.xz'), 'rt') as stream:
                sources = json.load(stream)
            if {key: hashlib.sha256(value.encode()).hexdigest() for key, value in sources.items()} != provenance['sources']:
                raise ValueError('source archive changed')
            for key in SOURCES:
                if hashlib.sha256((REPO / key).read_bytes()).hexdigest() != provenance['sources'][key]:
                    raise ValueError('measured Tembo5 implementation changed: ' + key)
            profile = support.load_profile(ROOT / 'captures', name, names, label + ' / ' + stem, exact_count=len(MANIFEST['exact_sizes']))
            profile['maximum_bytes'] = 1048576
            result[name] = profile
    return result


def metadata(names):
    old = json.loads((ROOT.parent / 'fambo_search_20261230/algorithm_metadata.json').read_text())['algorithms']
    identities = {'fambo_api': 'fambo', 'tembo5_inline': 'tembo_5_4'}
    result = {}
    for name in names:
        row = copy.deepcopy(old[identities.get(name, 'tembo_5_4' if name.startswith('tembo5_') else name)])
        row['group'] = 'tembo5_opt' if name.startswith('tembo5_') else 'controls'
        if name in CANDIDATES or name == 'tembo5_flat_u1':
            row['quality_label'] = 'PASS 188/188 · identical Tembo5 outputs'
        result[name] = row
    return result


def viewer_data(profiles, complete=False):
    data = dict(profiles)
    names = sorted({name for profile in data.values() for name in profile['algorithms']})
    meta = metadata(names)
    profile_groups = [{'label': 'Tembo5 · primary', 'profiles': [n for n in data if n.startswith('screen-')]},
                      {'label': 'Tembo5 · reversed registration', 'profiles': [n for n in data if n.startswith('reverse-')]}]
    if complete:
        source = ROOT.parent / 'fambo_search_20261230'
        rows = json.loads((source / 'all_algorithms.json').read_text())
        registry = [row['name'] for row in rows]
        old_meta = json.loads((source / 'algorithm_metadata.json').read_text())['algorithms']
        for machine, label in MACHINES.items():
            old = ('macos' if machine == 'macos' else machine) + '-all'
            profile = support.load_profile(source / 'captures-all', old, registry, label + ' / complete registry', exact_count=64)
            profile['maximum_bytes'] = 4096
            data['registry-' + machine] = profile
        for name in registry:
            meta.setdefault(name, copy.deepcopy(old_meta[name]))
        profile_groups.append({'label': 'Complete hash registry', 'profiles': ['registry-' + n for n in MACHINES]})
        qualified = fuse.quality()
        for name, profile in fuse.profiles().items():
            if not name.startswith('lean-') or name == 'lean-macos':
                continue
            profile = copy.deepcopy(profile)
            keep = {'fambo_api', 'fambo_next6', 'tembo5_inline', 'rapid_inline', 'fambo_fuse_d211s', 'fambo_fuse_l102'}
            profile['algorithms'] = {key: value for key, value in profile['algorithms'].items() if key in keep}
            data['fuse-' + name] = profile
            for key, value in fuse.metadata(profile['algorithms'], qualified).items():
                meta.setdefault(key, value)
        profile_groups.append({'label': 'FamboFuse · qualified one-product variants', 'profiles': [n for n in data if n.startswith('fuse-')]})
        names = sorted({name for profile in data.values() for name in profile['algorithms']})
    labels = {**layout.viewer.GROUPS, 'tembo5_opt': 'Tembo5 · same-output layouts', 'fuse': 'FamboFuse · qualified finalizers', 'controls': 'Shared controls'}
    groups = [{'id': group, 'label': labels.get(group, group.title()), 'algorithms': [name for name in names if meta[name]['group'] == group]} for group in dict.fromkeys(meta[name]['group'] for name in names)]
    return {'title': 'Fambo and Tembo5 optimization comparisons' if complete else 'Tembo5 implementation experiments',
        'profiles': data, 'algorithms': names, 'algorithm_metadata': meta, 'groups': groups, 'profile_groups': profile_groups,
        'maximum_bytes': 1048576, 'default_profile': 'screen-macos', 'default_baseline': 'tembo5_inline',
        'default_bits': '64', 'default_highlight': 'tembo5_lean_short',
        'default_selected': ['tembo5_inline', 'tembo5_lean_short', 'tembo5_end_bulk', 'tembo5_end_large', 'tembo5_preload_final', 'tembo5_outline_bulk', 'fambo_next6', 'rapid_inline'],
        'selection_groups': {'tembo': [n for n in names if n.startswith(('tembo', 'fambo'))], 'references': names},
        'button_labels': {'tembo': 'MBO experiments', 'references': 'All entries'},
        'complete_viewer_path': '../hash_visualizer.html',
        'scope_note': 'Tembo5 profiles measure 137 exact sizes through 1 MiB plus 18 Short/Web mixtures, with nine randomized repetitions. Reversed-registration captures remain separate. Complete-registry profiles retain their original 64 exact sizes through 4096 bytes; qualified FamboFuse profiles retain 116. Report aggregates use 72 core sizes. Hover any curve or legend to temporarily bring its color and bold styling to the foreground without changing the bookmark or selected highlight.',
        'quality_note': 'All Tembo5 layouts preserve the existing hash: cross-compiler differential checks cover 787,008 inputs per layout, including every length through 4096, alignments and four seeds. FamboFuse entries retain their actual 188/188 results; all other identities retain the recorded metadata, widths and license/notice requirements. Full rejected FamboFuse screens are retained separately in that study.'}


def generate(destination):
    destination.mkdir(parents=True, exist_ok=True)
    profiles = load_profiles()
    rows = []
    for name in sorted(CANDIDATES):
        values = [layout.score(profiles[stem + '-' + machine], name, baseline='tembo5_inline') for stem in ('screen', 'reverse') for machine in MACHINES]
        rows.append([f'`{name}`', *[layout.percent(v) for v in values]])
    doc = ['# Tembo5 implementation optimizations', '',
        '[Open the combined local/offline comparison viewer](visualizer.html) or the [Tembo5-only viewer](tembo5.html). The combined viewer includes the complete hash registry and qualified FamboFuse variants in separate matched profiles. Hover a curve or legend to temporarily show its color and bold styling; moving away restores the saved highlight.', '',
        '## Result', '',
        'The simpler short-input loader is the useful measured change. Pointer-bound loops, preloaded final words and bulk outlining do not produce a balanced improvement. All five candidates preserve Tembo5 values, constant selection, length mixing, five-lane recurrence, reduction and finalization. Public algorithms and defaults are unchanged.', '',
        support.table(['Candidate', 'M5 primary', 'GCC primary', 'Clang primary', 'M5 reversed', 'GCC reversed', 'Clang reversed'], rows), '',
        'Values are aggregate CPU relative to `tembo5_inline`; negative uses less CPU. Exact, Short and Web receive equal weight; Exact uses the 72 core lengths. Every comparison uses algorithms timed together in the same executable. Reversed registration is an independent capture with the same build flags and hash identities.', '',
        '## Implementations', '',
        '- `tembo5_lean_short`: an `>= 8` / `>= 4` loader for 0–16 bytes; the remaining kernel uses the established flat one-window backend.',
        '- `tembo5_end_bulk`: pointer-bound bulk loop; computes the remaining length once, removing the source-level per-window length decrement.',
        '- `tembo5_end_large`: the pointer-bound loop starts only at 1280 bytes; smaller inputs keep the established loop.',
        '- `tembo5_preload_final`: reads the final two words before the bulk loop and tail chain.',
        '- `tembo5_outline_bulk`: keeps the short/medium paths inline and calls a separate bulk function from 80 bytes.',
        '- `tembo5_flat_u1`: the previously qualified flat backend, retained as an implementation control.', '',
        'Tembo5’s established 5/4 configuration has initial seed/length addition disabled. All variants retain that selection, the bulk entry at 80 bytes, lane-zero length XOR, repeated-lane salt, tail constant order and final remaining-length injection. A static assertion and differential preflight protect that configuration.', '',
        '## Evidence and limits', '',
        '- M5 Pro / Clang 23.1.5; Zen5 / GCC 15.2 and Clang 23.1.7. Cached toolchains, generic `-O2`, Google Benchmark 1.10.0, exceptions disabled, constant seed 5381.',
        '- Each executable measures ten algorithms at 137 exact sizes from 1 byte through 1 MiB and 18 Short/Web mixtures: 1550 cases, nine randomized repetitions, 0.005 s minimum per repetition. All observations and commands remain in `captures/`.',
        '- Primary and reversed-registration executables are built before timing. Builds, correctness probes and other quality jobs finish before timings on the same host.',
        '- `proofs/` retains 787,008 inputs per implementation on each compiler: three patterns, four seeds, all lengths 0–4096 and alignments 0–15, plus large buffers through 1 MiB. All seven Tembo5 implementations share checksum `4c8340e14306fecc`.',
        '- `codegen/` binds exact/mixed benchmark assembly to the measured executable. The out-of-line control deliberately retains a hash-helper call; the other candidates request inlining.',
        '- These are implementation experiments, not new hash identities. Existing Tembo5 quality is inherited through output equivalence. No new statistical qualification or algorithm alias is asserted.',
        '- MBO hashes use Apache-2.0. The existing rapid reference remains MIT with its required notice. The complete-registry viewer retains each algorithm’s recorded license, notices, output width, streaming and Starlark metadata.', '',
        '## Complete charts and CSVs', '']
    for name, profile in profiles.items():
        (destination / (name + '.csv')).write_text(support.csv_text(profile))
        names = list(profile['algorithms'])
        for kind, workload, metric, low, high in (('relative', 'exact', 'cpu_ns', 1, 1048576), ('medium', 'exact', 'cpu_ns', 17, 64), ('bulk', 'exact', 'gib_per_second', 8192, 1048576), ('web', 'web', 'gib_per_second', 1, 4096)):
            ref = {p['bytes']: p[metric] for p in profile['algorithms']['tembo5_inline'][workload]}
            values = {algo: {str(p['bytes']): {'best': 100 * p[metric] / ref[p['bytes']] if kind == 'relative' else p[metric]} for p in profile['algorithms'][algo][workload] if low <= p['bytes'] <= high} for algo in names}
            support.REPORT._svg_plot(path=str(destination / (name + '-' + kind + '.svg')), data=values, algos=names, title=profile['label'], subtitle='Tembo5 inline = 100%; lower uses less CPU' if kind == 'relative' else 'Lower uses less CPU' if metric == 'cpu_ns' else 'Higher processes more bytes per second', y_label='Relative CPU (%)' if kind == 'relative' else 'CPU ns / hash' if metric == 'cpu_ns' else 'GiB / second', x_label='Key length (bytes)' if workload == 'exact' else 'Maximum key length (bytes)', linear_y=True, palette=(*support.COLORS, '#a06930'), highlight='tembo5_lean_short')
        doc += ['### ' + profile['label'], '', f'![Relative CPU]({name}-relative.svg)', '', f'[Medium latency]({name}-medium.svg) · [Bulk throughput]({name}-bulk.svg) · [Web throughput]({name}-web.svg) · [Full CSV]({name}.csv)', '']
    (destination / 'README.md').write_text('\n'.join(doc))
    for filename, complete in (('tembo5.html', False), ('visualizer.html', True)):
        text = layout.viewer.html(viewer_data(profiles, complete))
        if len(text.encode()) >= 500 * 1024:
            raise ValueError(filename + ' exceeds artifact limit')
        (destination / filename).write_text(text)
    layout.viewer.publish_documentation(destination)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT)
    generate(parser.parse_args().output.resolve())
