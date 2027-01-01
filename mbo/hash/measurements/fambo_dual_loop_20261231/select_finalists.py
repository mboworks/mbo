# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Choose a bounded confirmation set from both platforms without hiding rejected rows."""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import statistics

ROOT = Path(__file__).resolve().parent


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


summary = module('finalist_summaries', ROOT / 'summarize.py')
generator = module('finalist_generator', ROOT / 'generate_benchmark.py')
NATIVE = {
    'M5': ['dense-macos-apple-m5-' + optimization for optimization in ('o2', 'o3')],
    'Zen5': ['dense-linux-' + compiler + '-x86-64-v4-' + optimization
             for compiler in ('clang', 'gcc') for optimization in ('o2', 'o3')],
}
CONTROLS = ('fambo_next6', 'fambo_next7', 'rapid_inline', 'rapidhash', 'fambo_inline', 'tembo5_inline')
PRESPECIFIED = ('f6_split_c6', 'f6_split_e6', 'f7_split_c7', 'f7_split_e7')


def ratio(profile, algorithm, reference, workload, lower=1, upper=1048576, core=None):
    baseline = {point['bytes']: point['cpu_ns'] for point in profile['algorithms'][reference][workload]}
    return statistics.geometric_mean(point['cpu_ns'] / baseline[point['bytes']]
        for point in profile['algorithms'][algorithm][workload]
        if lower <= point['bytes'] <= upper and (core is None or point['bytes'] in core))


def overall(profile, algorithm, reference, core):
    return statistics.geometric_mean((ratio(profile, algorithm, reference, 'exact', core=core),
        ratio(profile, algorithm, reference, 'short'), ratio(profile, algorithm, reference, 'web')))


def select(profiles):
    core = set(json.loads((ROOT / 'dense_benchmark.manifest.json').read_text())['core_sizes'])
    scores, chosen, reasons = [], set(PRESPECIFIED), {}
    for platform, names in NATIVE.items():
        for lanes in (6, 7):
            candidates = [name for name in generator.candidates() if name.startswith(f'f{lanes}_')]
            values = {}
            for name in candidates:
                overall_score = statistics.geometric_mean(overall(profiles[profile], name, f'fambo_next{lanes}', core)
                    for profile in names)
                bulk_score = statistics.geometric_mean(ratio(profiles[profile], name, f'fambo_next{lanes}',
                    'exact', 8192, 1048576) for profile in names)
                values[name] = {'overall': overall_score, 'bulk': bulk_score}
                scores.append({'platform': platform, 'algorithm': name, **values[name]})
            for criterion in ('overall', 'bulk'):
                best = min(values, key=lambda name: (values[name][criterion], name))
                chosen.add(best)
                reasons.setdefault(best, []).append(platform + ' / ' + criterion)
    for name in PRESPECIFIED:
        reasons.setdefault(name, []).append('Prespecified pure-C++ or ordered-fold control')
    names = [*CONTROLS, *sorted(chosen)]
    if len(names) > 20:
        raise ValueError('confirmation set exceeds twenty entries')
    return {'algorithms': names, 'reasons': reasons, 'scores': scores,
        'native_profiles': NATIVE,
        'selection_policy': 'Each identity contributes its best overall and bulk implementation '
            'on each physical platform. Overall equally weights the 72 core exact lengths, Short and Web. '
            'Platform scores equally weight their Apple M5 or x86-64-v4 compiler/optimization profiles. '
            'Four full-lane pure-C++/ordered-fold controls are prespecified. All rejected measurements remain in the broad sweep.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--summaries', type=Path, default=ROOT / 'summaries')
    args = parser.parse_args()
    index = json.loads((args.summaries / 'index.json').read_text())
    profiles = {name: summary.read_profile(args.summaries, index[name]) for names in NATIVE.values() for name in names}
    selection = select(profiles)
    selection['source_provenance_sha256'] = {name: profile['capture_provenance_sha256'] for name, profile in profiles.items()}
    (ROOT / 'finalists.json').write_text(json.dumps(selection, indent=2, sort_keys=True) + '\n')
    pattern = '^BmHash(64|128)(Throughput)?<(' + '|'.join(re.escape(name) for name in selection['algorithms']) + ')>/'
    for phase in ('confirmation', 'repeat'):
        _, manifest = generator.generate(selection['algorithms'])
        manifest.update(benchmark_filter=pattern, registration='existing dense executable; unchanged code layout')
        (ROOT / (phase + '_benchmark.manifest.json')).write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'confirmation_algorithms': selection['algorithms']}))
