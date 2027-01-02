# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Add a bounded stronger-ARX control without changing the initial experiment source."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fuse_base_generator', ROOT / 'generate_benchmark.py')
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ALGORITHMS = {**base.ALGORITHMS,
    'fambo_fuse_arx4': 'fuse::FamboFuseArx4',
    'fambo_fuse_arx6': 'fuse::FamboFuseArx6',
    'fambo_fuse_arx4_keep_short': 'fuse::FamboFuseArx4KeepShort',
}
CANDIDATES = ('fambo_fuse_arx4', 'fambo_fuse_arx6', 'fambo_fuse_arx4_keep_short')
DEFAULT_NAMES = ('fambo_api', 'fambo_next6', 'fambo6_u1', 'tembo5_inline', 'rapid_inline',
                 'fambo_fuse_original', 'fambo_fuse', *CANDIDATES)


def generate(names, reverse=False):
    base.ALGORITHMS.update(ALGORITHMS)
    source, manifest = base.generate(names, reverse=reverse)
    source = source.replace('#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"',
        '#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_rounds.h"')
    return source, manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True)
    parser.add_argument('--names')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'rounds_benchmark.cc')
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
