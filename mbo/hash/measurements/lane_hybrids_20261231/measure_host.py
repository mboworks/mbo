# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Build, verify and capture an explicit compiler/ISA/optimization configuration."""

from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument('--repo', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--profile', required=True)
parser.add_argument('--compiler', type=Path, required=True)
parser.add_argument('--include', type=Path)
parser.add_argument('--library', type=Path)
parser.add_argument('--source', default='registry_benchmark.cc')
parser.add_argument('--probe', default='verify-layouts.cc')
parser.add_argument('--expected-comparisons', type=int, default=13376704)
parser.add_argument('--minimum-time', default='0.005s')
parser.add_argument('--define', action='append', default=[])
parser.add_argument('--source-extra', action='append', default=[])
parser.add_argument('--extra-unit', action='append', default=[])
parser.add_argument('--optimization', choices=('O2','O3'), required=True)
parser.add_argument('--target', choices=('apple-m1','apple-m5','x86-64-v1','x86-64-v2','x86-64-v3','x86-64-v4'), required=True)
parser.add_argument('--package', default='hash_remeasure_20261231')
parser.add_argument('--phase', choices=('verify', 'build', 'capture'), required=True)
args = parser.parse_args()
repo = args.repo.resolve()
output = args.output.resolve()
output.mkdir(parents=True, exist_ok=True)
os.environ['TMPDIR'] = str(output)
package = 'mbo/hash/measurements/' + args.package + '/'
frozen_package = 'mbo/hash/measurements/hash_remeasure_20261231/'
source = repo / package / args.source
compiler = args.compiler.absolute()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files():
    files = [*sorted((repo / 'mbo/hash').glob('*.h'))]
    for relative in ('mbo/hash/hash_benchmark.cc',
                     'mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h',
                     'mbo/hash/measurements/fambo_search_20261230/workloads.h',
                     'mbo/hash/measurements/fambo_search_20261230/benchmark.cc.in',
                     'mbo/hash/measurements/fambo_finalists_20261230/fambo_finalist.h',
                     'mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h',
                     'mbo/hash/measurements/fambo_finalists_20261230/generate_benchmark.py',
                     frozen_package + 'registry_generator.py', frozen_package + 'constants.h', frozen_package + 'constants.cc', frozen_package + 'constants_generator.py', 'mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h', 'mbo/hash/measurements/fambo_tembo_layout_20261231/layout.h', 'mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse.h', 'mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_rounds.h', 'mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h', 'mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h', 'mbo/hash/measurements/fambo_search_20261230/capture_confirmation.py'):
        files.append(repo / relative)
    if args.phase != 'verify':
        files += [source, source.with_suffix('.algorithms.json'), source.with_suffix('.manifest.json')]
    if args.package == 'lane_hybrids_20261231':
        files += [repo / package / name for name in ('lane_experiments.h', 'generate_benchmark.py', 'load_candidates.json', 'hybrid_candidates.json')]
    files += [Path(__file__).resolve()]
    files += [repo / name for name in args.source_extra]
    files += [repo / name for name in args.extra_unit]
    return sorted(set(files))


def command_for(input_file, binary):
    command = [str(compiler), '-std=c++23', '-' + args.optimization, '-DNDEBUG', '-fno-exceptions', '-I' + str(repo)]
    if args.target.startswith('apple-'):
        if platform.system() != 'Darwin':
            raise ValueError('Apple target requires the Apple timing host')
        command += ['-mcpu=' + args.target]
    else:
        if platform.system() == 'Darwin':
            raise ValueError('x86 target requires the Linux timing host')
        command += ['-march=' + ('x86-64' if args.target == 'x86-64-v1' else args.target)]
    if platform.system() == 'Darwin':
        command += ['-isysroot', '/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk',
                    '-mmacosx-version-min=11.0']
    command += ['-D' + value for value in args.define]
    if args.include:
        command += ['-I' + str(args.include)]
    command += [str(input_file), *(str(repo / name) for name in args.extra_unit)]
    if args.library:
        command += [str(args.library), '-lpthread']
    command += ['-o', str(binary)]
    return command


def compile_file(input_file, binary):
    command = command_for(input_file, binary)
    snapshot = {str(path.relative_to(repo)): sha(path) for path in source_files()}
    with (output / ('build-' + args.profile + '.log')).open('w') as stream:
        subprocess.run(command, cwd=repo, stdout=stream, stderr=subprocess.STDOUT, check=True)
    if any(sha(repo / name) != value for name, value in snapshot.items()):
        raise ValueError('source changed while compiling')
    return {'command': command, 'binary_sha256': sha(binary), 'sources': snapshot,
            'compiler_sha256': sha(compiler), 'target': args.target, 'optimization': args.optimization,
            'compiler_version': subprocess.check_output([str(compiler), '--version'], text=True)}


if args.phase == 'verify':
    probe = output / args.probe
    binary = output / ('verify-' + args.profile)
    record = compile_file(probe, binary)
    record['probe_sha256'] = sha(probe)
    result = json.loads(subprocess.check_output([str(binary)], text=True))
    if result['inputs'] != 787008:
        raise ValueError('Tembo5 outputs differ')
    (output / ('verify-' + args.profile + '.json')).write_text(json.dumps({**record, **result}, indent=2) + '\n')
    print(json.dumps({'profile': args.profile, **result}), flush=True)
elif args.phase == 'build':
    binary = output / ('benchmark-' + args.profile)
    record = compile_file(source, binary)
    names = subprocess.check_output([str(binary), '--benchmark_list_tests=true'], text=True)
    cases = [line for line in names.splitlines() if line.startswith(('BmHash64','BmHash128'))]
    manifest = json.loads(source.with_suffix('.manifest.json').read_text())
    if len(cases) != manifest['cases'] or {re.search(r'<([^>]+)>', line)[1] for line in cases} != set(manifest['algorithms']):
        raise ValueError('compiled registry differs from generator manifest')
    (output / ('build-' + args.profile + '.json')).write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({'profile': args.profile, 'cases': len(cases), 'built': True}), flush=True)
else:
    record = json.loads((output / ('build-' + args.profile + '.json')).read_text())
    binary = output / ('benchmark-' + args.profile)
    if sha(binary) != record['binary_sha256'] or any(sha(repo / name) != value for name, value in record['sources'].items()):
        raise ValueError('sources or executable differ from recorded compilation')
    command = ['python3', str(repo / 'mbo/hash/measurements/fambo_search_20261230/capture_confirmation.py'),
               '--repo', str(repo), '--binary', str(binary), '--compiler', str(compiler),
               '--compile-command', json.dumps(record['command']), '--profile', args.profile,
               '--output', str(output / 'captures' / args.profile),
               '--source-file', '../' + args.package + '/' + args.source,
               '--minimum-time', args.minimum_time, '--repetitions', '11', '--best-samples', '7', '--split-archives',
               '--base-revision', 'c94323c7a2d288d9891ebbb8877f864917592c3a']
    for relative in record['sources']:
        command += ['--extra-source', relative]
    subprocess.run(command, cwd=repo, check=True)
