# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate the FamboFuse one-product finalizer experiment with matched controls."""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import textwrap

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fuse_previous_generator', ROOT.parent / 'fambo_finalists_20261230/generate_benchmark.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
ALGORITHMS = {**previous.ALGORITHMS,
    'fambo_fuse': 'fuse::FamboFuse',
    'fambo_fuse_u1': 'fuse::FamboFuseUnroll1',
    'fambo_fuse_original': 'fuse::FamboFuseOriginal',
    'fambo_fuse_bare': 'fuse::FamboFuseBare',
    'fambo_fuse_arx': 'fuse::FamboFuseArx',
    'fambo_fuse_r23': 'fuse::FamboFuseRotate23',
    'fambo_fuse_shift': 'fuse::FamboFuseShift',
    'fambo_fuse_keep_short': 'fuse::FamboFuseKeepShort',
    'fambo_fuse_arx_keep_short': 'fuse::FamboFuseArxKeepShort',
}
CANDIDATES = tuple(name for name in ALGORITHMS if name.startswith('fambo_fuse') and name not in ('fambo_fuse_u1', 'fambo_fuse_original'))
DEFAULT_NAMES = ('fambo_api', 'fambo_next6', 'fambo6_u1', 'tembo5_inline', 'rapid_inline',
                 'fambo_fuse_original', *CANDIDATES, 'fambo_fuse_u1')
BOUNDARIES = (16, 32, 48, 64, 80, 96, 112, 128, 160, 192, 224, 240, 256, 288, 320, 336, 384, 448, 512, 1024)


def generate(names, reverse=False):
    previous.ALGORITHMS.update(ALGORITHMS)
    source = previous.generate(names, large=True, reverse=reverse)
    source = source.replace('#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h"',
        '#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h"\n'
        '#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"')
    source = source.replace('namespace finalists = mbo::hash::measurements::fambo_finalists;',
        'namespace finalists = mbo::hash::measurements::fambo_finalists;\n'
        'namespace fuse = mbo::hash::measurements::fambo_fuse;')
    pattern = r'kExactSizes = std::to_array<std::size_t>\(\{(.*?)\}\);'
    match = re.search(pattern, source, re.DOTALL)
    core = [int(value) for value in re.findall(r'\d+', match[1])]
    sizes = sorted(set(core) | {boundary + delta for boundary in BOUNDARIES for delta in (-1, 0, 1)})
    source = source[:match.start(1)] + ','.join(map(str, sizes)) + source[match.end(1):]
    source = source.replace('"constant 5381"', '"constant " + std::to_string(kSeed)')
    return source, {'algorithms': names, 'core_sizes': core, 'exact_sizes': sizes,
                    'cases': len(names) * (len(sizes) + 18)}


def manifest_json(value):
    text = json.dumps(value, indent=2)
    for key in ('core_sizes', 'exact_sizes'):
        lines = textwrap.wrap(', '.join(map(str, value[key])), width=80, initial_indent='    ',
                              subsequent_indent='    ', break_long_words=False, break_on_hyphens=False)
        text = re.sub(r'("' + key + r'": \[)\n.*?\n  \]',
                      lambda match: match[1] + '\n' + '\n'.join(lines) + '\n  ]', text, flags=re.DOTALL)
    return text + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True)
    parser.add_argument('--names')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'screen_benchmark.cc')
    args = parser.parse_args()
    names = args.names.split(',') if args.names else list(DEFAULT_NAMES)
    if len(names) > 20 or len(names) != len(set(names)) or any(name not in ALGORITHMS for name in names):
        parser.error('use at most twenty unique registered algorithms')
    source, manifest = generate(names, args.reverse)
    result = subprocess.run([args.clang_format, '--style=file', '--assume-filename=' + str(args.output)],
                            input=source, text=True, capture_output=True, check=True)
    args.output.write_text(result.stdout)
    args.output.with_suffix('.algorithms.json').write_text(json.dumps(names, indent=2) + '\n')
    args.output.with_suffix('.manifest.json').write_text(manifest_json(manifest))
