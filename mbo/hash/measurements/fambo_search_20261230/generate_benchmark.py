# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate the candidate benchmark from its template and the root size sweep."""

import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
CONTROLS = {
    'rapidhash': 'mbo::hash::rapidhash::Algorithm',
    'rapid_inline': 'InlineRapidReference',
    'fambo': 'mbo::hash::fambo::Algorithm',
    'fambo_inline': 'InlineFamboReference',
    'tembo4_inline': 'InlineTemboReference<4,4,mbo::hash::tembo::LaneReduction::kXor>',
    'tembo5_inline': 'InlineTemboReference<5,4,mbo::hash::tembo::LaneReduction::kMultiply>',
    'tembo7_inline': 'InlineTemboReference<7,4,mbo::hash::tembo::LaneReduction::kXor>',
}


def generate():
    benchmark = (ROOT.parents[1] / 'hash_benchmark.cc').read_text()
    sizes_text = re.search(r'kFullSizes = \{(.*?)\};', benchmark, re.DOTALL)[1]
    sizes_text = re.sub(r'//[^\n]*', '', sizes_text).replace("'", '')
    sizes = [int(value) for value in re.findall(r'\d+', sizes_text)]
    if len(sizes) != 64 or sizes != sorted(set(sizes)):
        raise ValueError('expected the existing 64-size sweep')
    algorithms = dict(CONTROLS)
    for entry in json.loads((ROOT / 'confirmation-candidates.json').read_text()):
        algorithms[entry['name']] = entry['cpp_type']
    source = (ROOT / 'benchmark.cc.in').read_text()
    source = source.replace('@SIZES@', ','.join(map(str, sizes)))
    source = source.replace('@DESCRIPTORS@', '\n'.join(
        f'struct Desc{index}: {cpp_type} {{static constexpr std::string_view Name() {{return "{name}";}}}};'
        for index, (name, cpp_type) in enumerate(algorithms.items())))
    return source.replace('@REGISTRATIONS@', '\n'.join(
        f'  Register<Desc{index}>(workloads);' for index in range(len(algorithms))))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True, help='cached repository compiler formatter')
    parser.add_argument('--output', type=Path, default=ROOT / 'confirmation_benchmark.cc')
    args = parser.parse_args()
    result = subprocess.run([args.clang_format, '--style=file', '--assume-filename=' + str(args.output)],
                            input=generate(), text=True, capture_output=True, check=True)
    args.output.write_text(result.stdout)
