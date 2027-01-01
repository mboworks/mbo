# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Bind complete benchmark-entry assembly and hash-helper calls to each executable."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import re
import subprocess


def hash_target(line):
    # Ignore argument types after the function name. Mixed benchmark signatures
    # contain Workload's namespace even when a branch stays inside the benchmark.
    head = line.partition(' <')[2].split('(', 1)[0]
    return ('mbo::hash::' in head and '::benchmark_internal::' not in head
            or head.startswith(('PreviousTemboFacade<', 'OriginalFamboFacade::')))


def capture(binary, objdump, output, algorithms):
    command = [str(objdump), '--disassemble', '--demangle', str(binary)]
    assembly = subprocess.check_output(command, text=True)
    blocks = re.split(r'(?m)^(?=[0-9a-fA-F]+ <)', assembly)
    selected, rows, helpers = [], [], []
    for block in blocks:
        first = block.splitlines()[0] if block else ''
        match = re.search(r'<void BmHash(?:64|128)(Throughput)?<Desc(\d+)>', first)
        if match is None:
            if hash_target(first):
                selected.append(block)
                helpers.append(first)
            continue
        instructions = [line.strip() for line in block.splitlines()
                        if re.match(r'\s*[0-9a-fA-F]+:', line)]
        calls = [line for line in instructions if re.search(r'\b(bl|blr|callq?|jmp)\s', line)]
        core_calls = [line for line in calls if hash_target(line)]
        rows.append({
            'algorithm': algorithms[int(match[2])], 'workload': 'mixed' if match[1] else 'exact',
            'function': first,
            # Full demangled call targets remain in the assembly archive. Avoid
            # repeating long standard-library template names in the JSON index.
            'instruction_lines': len(instructions),
            'calls': [line.partition(' <')[0] for line in calls],
            'core_calls': core_calls,
            'indirect_calls': [line for line in calls if re.search(r'\bblr\b|\bcallq?\s+\*', line)],
        })
        selected.append(block)
    rows.sort(key=lambda row: (algorithms.index(row['algorithm']), row['workload']))
    if [(row['algorithm'], row['workload']) for row in rows] != [
            (name, workload) for name in algorithms for workload in ('exact', 'mixed')]:
        raise ValueError('missing exact-size or mixed-size benchmark entry in disassembly')
    output.parent.mkdir(parents=True, exist_ok=True)
    raw = '\n'.join(selected).encode()
    archives = []
    for index, offset in enumerate(range(0, len(raw), 256 * 1024)):
        archive = output.with_suffix(f'.asm.{index:03}.xz')
        archive.write_bytes(lzma.compress(raw[offset:offset + 256 * 1024]))
        archives.append({'file': archive.name, 'sha256': hashlib.sha256(archive.read_bytes()).hexdigest()})
    record = {'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
              'tool_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'objdump_command': command, 'assembly_archives': archives,
              'assembly_sha256': hashlib.sha256(raw).hexdigest(),
              'functions': rows, 'retained_hash_helpers': helpers}
    output.write_text(json.dumps(record, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--objdump', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--algorithms', type=Path, required=True)
    args = parser.parse_args()
    capture(args.binary, args.objdump, args.output, json.loads(args.algorithms.read_text()))
