# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Derive viewer algorithm names and widths from the actual benchmark registry."""

import argparse
import json
from pathlib import Path
import re
import subprocess

PATTERN = re.compile(r'BmHash(?P<bits>64|128)(?:Throughput)?<(?P<name>[^>]+)>/')


def registry(binary):
    text = subprocess.check_output([str(binary), '--benchmark_list_tests=true'], text=True)
    names = {}
    cases = {}
    for line in text.splitlines():
        match = PATTERN.match(line)
        if match is None:
            continue
        name, bits = match['name'], int(match['bits'])
        if name in names and names[name] != bits:
            raise ValueError('one algorithm identifier has two widths')
        names[name] = bits
        cases.setdefault(name, set()).add(line)
    if not names or any(len(value) != 82 for value in cases.values()):
        raise ValueError('each algorithm must register all 64 exact and 18 mixed cases')
    result = []
    for name, bits in names.items():
        if bits == 128:
            group = 'native128'
        elif name.startswith('fambo_next'):
            group = 'candidates'
        elif name.endswith('_inline'):
            group = 'inlining'
        elif name.startswith('tembo_'):
            group = 'tembo_length' if name.endswith(('_L', '_NL')) else 'tembo_xor' if name.endswith('_X') else 'tembo_multiply'
        elif name in ('mumbo', 'fambo', 'dumbo'):
            group = 'mbo'
        else:
            group = 'references'
        result.append({'name': name, 'bits': bits, 'group': group})
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--binary', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('all_algorithms.json'))
    args = parser.parse_args()
    args.output.write_text(json.dumps(registry(args.binary.resolve()), indent=2) + '\n')
