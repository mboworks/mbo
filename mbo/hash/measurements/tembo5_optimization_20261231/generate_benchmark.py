# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate bounded output-preserving Tembo5 implementation experiments."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fuse_base_generator', ROOT.parent / 'fambo_fuse_20261231/generate_benchmark.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ALGORITHMS = {**base.ALGORITHMS,
    'tembo5_flat_u1': 'opt::opt_internal::Base',
    'tembo5_lean_short': 'opt::Tembo5LeanShort',
    'tembo5_end_bulk': 'opt::Tembo5EndBulk',
    'tembo5_end_large': 'opt::Tembo5EndLarge',
    'tembo5_preload_final': 'opt::Tembo5PreloadFinal',
    'tembo5_outline_bulk': 'opt::Tembo5OutlineBulk',
}
CANDIDATES = ('tembo5_lean_short','tembo5_end_bulk','tembo5_end_large','tembo5_preload_final','tembo5_outline_bulk')
DEFAULT_NAMES = ('fambo_api','fambo_next6','rapid_inline','tembo5_inline','tembo5_flat_u1',*CANDIDATES)


def generate(names, reverse=False):
    base.ALGORITHMS.update(ALGORITHMS)
    source, manifest = base.generate(names, reverse=reverse)
    source = source.replace('#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"',
        '#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"')
    source = source.replace('namespace fuse = mbo::hash::measurements::fambo_fuse;',
                            'namespace opt = mbo::hash::measurements::tembo5_optimization;')
    import re
    pattern = r'kExactSizes = std::to_array<std::size_t>\(\{(.*?)\}\);'
    match = re.search(pattern, source, re.DOTALL)
    sizes = sorted(set(manifest['exact_sizes']) | {boundary + delta for boundary in (400,480,560,640,720,800,1280) for delta in (-1,0,1)})
    source = source[:match.start(1)] + ','.join(map(str,sizes)) + source[match.end(1):]
    manifest['exact_sizes'] = sizes
    manifest['cases'] = len(names) * (len(sizes) + 18)
    return source, manifest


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
    args.output.with_suffix('.manifest.json').write_text(base.manifest_json(manifest))
