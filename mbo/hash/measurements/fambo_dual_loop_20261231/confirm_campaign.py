# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Reuse the exact sweep executables for longer native-target confirmations."""

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time

PACKAGE = 'mbo/hash/measurements/fambo_dual_loop_20261231'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--machine', choices=('macos', 'linux'), required=True)
    args = parser.parse_args()
    repo, output = args.repo.resolve(), args.output.resolve()
    while not (output / (args.machine + '-complete.json')).exists():
        time.sleep(15)
    lock = (output / '.campaign.lock').open('w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    root = repo / PACKAGE
    compilers = ('macos',) if args.machine == 'macos' else ('linux-clang', 'linux-gcc')
    target = 'apple-m5' if args.machine == 'macos' else 'x86-64-v4'
    matrix = [('confirmation', compiler, optimization) for compiler in compilers for optimization in ('O2', 'O3')]
    matrix += [('repeat', compiler, 'O2') for compiler in compilers]
    for phase, compiler, optimization in matrix:
        base = 'dense-' + compiler + '-' + target + '-' + optimization.lower()
        profile = phase + '-' + compiler + '-' + target + '-' + optimization.lower()
        provenance = output / 'captures' / (profile + '.provenance.json')
        if provenance.exists():
            if not json.loads(provenance.read_text()).get('completed'):
                raise ValueError('incomplete confirmation requires explicit recovery')
            continue
        build = json.loads((output / ('build-' + base + '.json')).read_text())
        binary = output / ('benchmark-' + base)
        if sha(binary) != build['binary_sha256'] or any(sha(repo / name) != digest for name, digest in build['sources'].items()):
            raise ValueError('compiled sweep inputs changed')
        manifest = json.loads((root / (phase + '_benchmark.manifest.json')).read_text())
        listing = subprocess.check_output([str(binary), '--benchmark_list_tests=true',
            '--benchmark_filter=' + manifest['benchmark_filter']], text=True)
        cases = [line for line in listing.splitlines() if line.startswith(('BmHash64', 'BmHash128'))]
        if len(cases) != manifest['cases'] or {re.search(r'<([^>]+)>', line)[1] for line in cases} != set(manifest['algorithms']):
            raise ValueError('executable filter differs from confirmation manifest')
        codegen = json.loads((output / 'codegen' / (base + '.json')).read_text())
        codegen['functions'] = [entry for entry in codegen['functions'] if entry['algorithm'] in manifest['algorithms']]
        codegen['source_profile'] = base
        (output / 'codegen' / (profile + '.json')).write_text(json.dumps(codegen, indent=2) + '\n')
        command = ['python3', str(root / 'capture_filtered.py'), '--repo', str(repo),
            '--binary', str(binary), '--compiler', build['command'][0],
            '--compile-command', json.dumps(build['command']), '--profile', profile,
            '--output', str(output / 'captures' / profile), '--source-file', '../' + root.name + '/dense_benchmark.cc',
            '--minimum-time', '0.005s', '--repetitions', '11', '--best-samples', '7', '--split-archives',
            '--benchmark-filter', manifest['benchmark_filter'],
            '--base-revision', 'c94323c7a2d288d9891ebbb8877f864917592c3a']
        extras = set(build['sources']) | {PACKAGE + '/' + name for name in (
            'capture_filtered.py', 'confirm_campaign.py', 'select_finalists.py', 'finalists.json',
            phase + '_benchmark.manifest.json')}
        for relative in sorted(extras):
            command += ['--extra-source', relative]
        print(json.dumps({'profile': profile, 'source_executable': base,
            'started': datetime.now(timezone.utc).isoformat()}), flush=True)
        with (output / ('capture-' + profile + '.runner.log')).open('w') as stream:
            subprocess.run(command, cwd=repo, stdout=stream, stderr=subprocess.STDOUT, check=True)
        print(json.dumps({'profile': profile, 'completed': True}), flush=True)
    (output / (args.machine + '-confirmations-complete.json')).write_text('{"complete":true}\n')


if __name__ == '__main__':
    main()
