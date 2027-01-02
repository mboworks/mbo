# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Measure corrected one-product finalizers with the established short-input path."""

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
    'fambo_fuse_l001': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=2,.right_secret=40,.first_rotation=13,.second_rotation=37,.length_mode=2}>',
    'fambo_fuse_l008': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=2,.right_secret=40,.first_rotation=23,.second_rotation=41,.length_mode=3}>',
    'fambo_fuse_l012': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=2,.right_secret=40,.first_rotation=21,.second_rotation=35,.length_mode=0}>',
    'fambo_fuse_l100': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=40,.first_rotation=17,.second_rotation=29,.length_mode=2}>',
    'fambo_fuse_l110': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=40,.first_rotation=21,.second_rotation=35,.length_mode=3}>',
    'fambo_fuse_l102': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=40,.first_rotation=23,.second_rotation=41,.length_mode=0}>',
    'fambo_fuse_l133': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=0,.first_rotation=21,.second_rotation=35,.length_mode=2}>',
    'fambo_fuse_l128': '::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=0,.first_rotation=23,.second_rotation=41,.length_mode=3}>',
    'fambo_fuse_d211s': '::mbo::hash::measurements::fambo_fuse::fuse_internal::DomainAlgorithm<::mbo::hash::measurements::fambo_fuse::fuse_internal::DomainOptions{.mode=6,.left_secret=10,.right_secret=11,.first_rotation=13,.second_rotation=37,.preserve_short=true}>',
}
CANDIDATES = ('fambo_fuse_l001', 'fambo_fuse_l008', 'fambo_fuse_l012', 'fambo_fuse_l100', 'fambo_fuse_l110', 'fambo_fuse_l102', 'fambo_fuse_l133', 'fambo_fuse_l128')
DEFAULT_NAMES = ('fambo_api', 'fambo_next6', 'tembo5_inline', 'rapid_inline', 'fambo_fuse_d211s', *CANDIDATES)


def generate(names, reverse=False):
    base.ALGORITHMS.update(ALGORITHMS)
    source, manifest = base.generate(names, reverse=reverse)
    source = source.replace('#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h"',
        '#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"')
    source = source.replace('#include \"mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h\"', '#include \"mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h\"\n#include \"mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h\"')
    return source, manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True)
    parser.add_argument('--names')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'lean_benchmark.cc')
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
