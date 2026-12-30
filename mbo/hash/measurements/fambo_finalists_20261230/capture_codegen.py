# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Retain actual benchmark entry disassembly and calls to hash kernels."""

import argparse
import hashlib
import json
import lzma
from pathlib import Path
import re
import subprocess


def capture(binary, objdump, output, algorithms):
    command = [str(objdump), '--disassemble', '--demangle', str(binary)]
    text = subprocess.check_output(command, text=True)
    blocks = re.split(r'(?m)^(?=[0-9a-fA-F]+ <)', text)
    rows, selected = [], []
    for block in blocks:
        first = block.splitlines()[0] if block else ''
        match = re.search(r'<void BmHash64<Desc(\d+)>', first)
        if not match:
            continue
        calls = [line.strip() for line in block.splitlines()
                 if re.search(r'\b(bl|callq?|jmp)\s', line)
                 and re.search(r'(GetHash64|LongCore|LongSeparate)', line)]
        selected.append(block)
        rows.append({'algorithm': algorithms[int(match[1])], 'function': first, 'core_calls': calls})
    rows.sort(key=lambda row: algorithms.index(row['algorithm']))
    if [row['algorithm'] for row in rows] != algorithms:
        raise ValueError('disassembly does not contain every exact benchmark entry')
    output.parent.mkdir(parents=True, exist_ok=True)
    archive = output.with_suffix('.asm.xz')
    with lzma.open(archive, 'wt') as stream:
        stream.write('\n'.join(selected))
    result = {'binary_sha256': hashlib.sha256(binary.read_bytes()).hexdigest(),
              'objdump_command': command, 'assembly_archive': archive.name,
              'assembly_sha256': hashlib.sha256(archive.read_bytes()).hexdigest(), 'functions': rows}
    output.write_text(json.dumps(result, indent=2) + '\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--objdump', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--algorithms', type=Path, required=True)
    args = parser.parse_args()
    capture(args.binary, args.objdump, args.output, json.loads(args.algorithms.read_text()))
