# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Prepare cached toolchains before running sequential, interleaved dense captures."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import shutil
import subprocess

PACKAGE = 'mbo/hash/measurements/fambo_dual_loop_20261231'


def configurations(machine):
    targets = ('apple-m5', 'apple-m1') if machine == 'macos' else tuple(f'x86-64-v{level}' for level in (4, 1, 2, 3))
    compilers = ('macos',) if machine == 'macos' else ('linux-clang', 'linux-gcc')
    return [(compiler, target, optimization)
            for target in targets for compiler in compilers for optimization in ('O2', 'O3')]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--machine', choices=('macos', 'linux'), required=True)
    parser.add_argument('--clang', type=Path, required=True)
    parser.add_argument('--gcc', type=Path)
    parser.add_argument('--include', type=Path, required=True)
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    repo, output = args.repo.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    lock = (output / '.campaign.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    root = repo / PACKAGE
    shutil.copyfile(root / 'verify-all.cc.in', output / 'verify-all.cc')
    matrix = configurations(args.machine)
    compilers = {'macos': args.clang, 'linux-clang': args.clang, 'linux-gcc': args.gcc}
    extras = ('bulk_loop.h', 'split_fold.h', 'prepared_loop.h', 'generate_benchmark.py',
              'measure_campaign.py', 'capture_dense.py', 'capture_codegen.py')

    def name(config):
        compiler, target, optimization = config
        return 'dense-' + compiler + '-' + target + '-' + optimization.lower()

    def command(config, phase):
        compiler, target, optimization = config
        result = ['python3', str(root / 'measure_host.py'), '--repo', str(repo), '--output', str(output),
                  '--profile', name(config), '--compiler', str(compilers[compiler]),
                  '--target', target, '--optimization', optimization, '--phase', phase,
                  '--source', 'dense_benchmark.cc', '--package', root.name,
                  '--include', str(args.include), '--library', str(args.library), '--minimum-time', '0.001s']
        if phase == 'verify':
            # The differential probe has no benchmark-library dependency.
            result = result[:result.index('--include')]
        for relative in extras:
            result += ['--source-extra', PACKAGE + '/' + relative]
        return result

    def run(config, phase):
        profile = name(config)
        print(json.dumps({'profile': profile, 'phase': phase, 'started': datetime.now(timezone.utc).isoformat()}), flush=True)
        with (output / (phase + '-' + profile + '.runner.log')).open('w') as stream:
            subprocess.run(command(config, phase), cwd=repo, stdout=stream, stderr=subprocess.STDOUT, check=True)
        print(json.dumps({'profile': profile, 'phase': phase, 'completed': True}), flush=True)

    prepared = output / (args.machine + '-prepared.json')
    if not prepared.exists():
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda config: run(config, 'verify'), matrix))
        records = [json.loads((output / ('verify-' + name(config) + '.json')).read_text()) for config in matrix]
        if any(record['checksums'] != records[0]['checksums'] for record in records):
            raise ValueError('compiler configurations disagree on hash values')
        with ThreadPoolExecutor(max_workers=2) as pool:
            list(pool.map(lambda config: run(config, 'build'), matrix))
        for config in matrix:
            profile = name(config)
            with (output / ('codegen-' + profile + '.log')).open('w') as stream:
                subprocess.run(['python3', str(root / 'capture_codegen.py'),
                    '--binary', str(output / ('benchmark-' + profile)),
                    '--objdump', str(args.clang.parent / 'llvm-objdump'),
                    '--output', str(output / 'codegen' / (profile + '.json')),
                    '--algorithms', str(root / 'dense_benchmark.algorithms.json')],
                    cwd=repo, stdout=stream, stderr=subprocess.STDOUT, check=True)
        prepared.write_text(json.dumps({'profiles': [name(config) for config in matrix]}) + '\n')
    if args.prepare_only:
        return
    # All compiles, differential probes and disassembly/compression finish before
    # this host's first timing. No benchmark processes overlap on a host.
    for config in matrix:
        profile = name(config)
        provenance = output / 'captures' / (profile + '.provenance.json')
        if provenance.exists():
            if not json.loads(provenance.read_text()).get('completed'):
                raise ValueError('incomplete capture requires explicit recovery: ' + profile)
            continue
        run(config, 'capture')
    (output / (args.machine + '-complete.json')).write_text('{"complete":true}\n')


if __name__ == '__main__':
    main()
