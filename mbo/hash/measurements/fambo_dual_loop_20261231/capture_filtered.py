# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Capture a filtered, longer comparison using the already measured executable."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import lzma
from pathlib import Path
import platform
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(args):
    repetitions = getattr(args, 'repetitions', 9)
    kept = getattr(args, 'best_samples', 3)
    if not isinstance(repetitions, int) or not isinstance(kept, int) or not 1 <= kept <= repetitions:
        raise ValueError('sample policy requires 1 <= best samples <= repetitions')
    repo = args.repo.resolve()
    binary = args.binary.resolve()
    prefix = args.output.resolve()
    raw = prefix.with_suffix('.json')
    archive = prefix.with_suffix('.json.xz')
    provenance_file = prefix.with_suffix('.provenance.json')
    if any(path.exists() for path in (raw, archive, provenance_file)) or list(prefix.parent.glob(prefix.name + '.part*.json.xz')):
        raise ValueError('refusing to overwrite an existing capture')
    prefix.parent.mkdir(parents=True, exist_ok=True)
    source_dir = repo / 'mbo/hash/measurements/fambo_search_20261230'
    files = sorted((repo / 'mbo/hash').glob('*.h'))
    files += [source_dir / name for name in (
        'fambo_candidate.h', 'workloads.h', args.source_file, 'confirmation-candidates.json')]
    files += [repo / name for name in args.extra_source]
    files.append(repo / 'mbo/hash/hash_benchmark.cc')
    files = [path.resolve() for path in files]
    sources = {str(path.relative_to(repo)): path.read_text() for path in files}
    source_archive = prefix.with_suffix('.sources.json.xz')
    command = [str(binary), '--benchmark_min_time=' + args.minimum_time, f'--benchmark_repetitions={repetitions}',
               '--benchmark_enable_random_interleaving=true', f'--benchmark_out={raw}',
               '--benchmark_out_format=json']
    if args.benchmark_filter:
        command.append('--benchmark_filter=' + args.benchmark_filter)
    compiler = args.compiler.resolve()
    compile_command = json.loads(args.compile_command)
    provenance = {
        'profile': args.profile, 'started': datetime.now(timezone.utc).isoformat(),
        'base_revision': args.base_revision or subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip(),
        'binary_sha256': digest(binary), 'compiler_path': str(compiler), 'compiler_sha256': digest(compiler),
        'compiler_version': subprocess.check_output([str(compiler), '--version'], text=True),
        'compile_command': compile_command, 'benchmark_command': command,
        'link_inputs': {value: digest(Path(value)) for value in compile_command
                        if value.endswith('.a') and Path(value).is_file()},
        'platform': platform.platform(), 'machine': platform.machine(),
        'sources': {name: hashlib.sha256(text.encode()).hexdigest() for name, text in sources.items()},
        'source_archive': source_archive.name,
    }
    if (repetitions, kept) != (9, 3):
        provenance['measurement_protocol'] = {
            'repetitions': repetitions, 'kept': kept, 'aggregation': 'mean_best',
            'interleaving': 'Google Benchmark randomized repetitions',
            'scheduler_seed': 'OS entropy; not exposed by Google Benchmark 1.10.0',
            'output_order': 'grouped by case, not a global execution trace',
        }
    with lzma.open(source_archive, 'wt') as stream:
        json.dump(sources, stream, sort_keys=True)
    provenance_file.write_text(json.dumps(provenance, indent=2) + '\n')
    with prefix.with_suffix('.log').open('w') as stream:
        subprocess.run(command, check=True, stdout=stream, stderr=subprocess.STDOUT)
    document = json.loads(raw.read_text())
    cases = {}
    for observation in document['benchmarks']:
        if observation.get('run_type') != 'iteration':
            continue
        if observation.get('error_occurred') or observation.get('time_unit') != 'ns':
            raise ValueError('failed benchmark observation')
        samples = cases.setdefault(observation['run_name'], set())
        index = observation['repetition_index']
        if index in samples:
            raise ValueError('duplicate repetition')
        samples.add(index)
    if not cases or any(samples != set(range(repetitions)) for samples in cases.values()):
        raise ValueError('incomplete nine-repetition capture' if repetitions == 9 else
                         f'incomplete {repetitions}-repetition capture')
    if digest(binary) != provenance['binary_sha256'] or any(
            digest(repo / name) != value for name, value in provenance['sources'].items()):
        raise ValueError('implementation changed during capture')
    archives = []
    if args.split_archives:
        chunks = []

        def split(rows):
            part = {**document, 'benchmarks': rows}
            compressed = lzma.compress(json.dumps(part, sort_keys=True).encode())
            if len(compressed) < 450 * 1024:
                chunks.append(compressed)
            else:
                if len(rows) < 2:
                    raise ValueError('single observation exceeds archive limit')
                middle = len(rows) // 2
                split(rows[:middle])
                split(rows[middle:])

        # Bound compression work per chunk; recursive splitting is only a size fallback.
        for offset in range(0, len(document['benchmarks']), 4096):
            split(document['benchmarks'][offset:offset + 4096])
        for index, compressed in enumerate(chunks):
            part = prefix.with_name(prefix.name + f'.part{index:02}.json.xz')
            part.write_bytes(compressed)
            archives.append({'file': part.name, 'sha256': digest(part)})
    else:
        with lzma.open(archive, 'wt') as stream:
            json.dump(document, stream, sort_keys=True)
        archives.append({'file': archive.name, 'sha256': digest(archive)})
    provenance['archives'] = archives
    provenance['completed'] = datetime.now(timezone.utc).isoformat()
    provenance_file.write_text(json.dumps(provenance, indent=2) + '\n')
    raw.unlink()
    print(json.dumps({'profile': args.profile, 'cases': len(cases), 'repetitions': repetitions,
                      'archives': archives, 'binary_sha256': provenance['binary_sha256']}), flush=True)



if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--benchmark-filter', required=True)
    parser.add_argument('--source-file', default='confirmation_benchmark.cc')
    parser.add_argument('--extra-source', action='append', default=[])
    parser.add_argument('--split-archives', action='store_true')
    parser.add_argument('--minimum-time', default='0.01s', help='Google Benchmark minimum sample time')
    parser.add_argument('--repetitions', type=int, default=9)
    parser.add_argument('--best-samples', type=int, default=3, help='record the analysis policy; retain all raw samples')
    parser.add_argument('--base-revision', help='explicit base for an archived source-only measurement checkout')
    parser.add_argument('--repo', type=Path, required=True)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--compiler', type=Path, required=True)
    parser.add_argument('--compile-command', required=True, help='exact compiler argv as a JSON array')
    parser.add_argument('--profile', required=True)
    parser.add_argument('--output', type=Path, required=True)
    capture(parser.parse_args())
