# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Offline exhaustive layout equivalence and cross-compiler bulk fingerprints."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent


def verify(repo, compiler, output, flags):
    output.mkdir(parents=True, exist_ok=False)
    source = output / 'verify.cc'
    with lzma.open(ROOT / 'proofs/verify-layouts.cc.xz', 'rb') as stream:
        source.write_bytes(stream.read())
    binary = output / 'verify'
    command = [str(compiler), '-std=c++23', '-O2', '-I' + str(repo), *flags,
               str(source), '-o', str(binary)]
    subprocess.run(command, check=True)
    result = json.loads(subprocess.check_output([str(binary)], text=True))
    if result['comparisons'] != 2097664 or result['checksum'] != 'f0e856d0848108c1':
        raise ValueError('exhaustive layout equivalence failed')
    if result['bulk8_checksum'] != '551ce0c507840ccc' or result['bulk12_checksum'] != 'd433d4bc28ab7c4a':
        raise ValueError('cross-compiler bulk fingerprints changed')
    sources = [repo / 'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h',
               ROOT / 'fambo_finalist.h', ROOT / 'fambo_split.h']
    result.update({
        'compiler': subprocess.check_output([str(compiler), '--version'], text=True),
        'compiler_sha256': hashlib.sha256(compiler.read_bytes()).hexdigest(),
        'compile_command': command, 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
        'candidate_sources': {str(path.relative_to(repo)): hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sources},
    })
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--compiler', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--compile-flag', action='append', default=[])
    args = parser.parse_args()
    # clang++ and clang can name the same executable while selecting different link defaults.
    verify(args.repo.resolve(), args.compiler.absolute(), args.output.resolve(), args.compile_flag)
