# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate the bounded Fambo layout and algorithm comparison."""

import argparse
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / 'fambo_search_20261230'
ALGORITHMS = {
    'fambo_api': 'mbo::hash::fambo::Algorithm',
    'fambo_facade_control': 'OriginalFamboFacade',
    'fambo_inline': 'InlineFamboReference',
    'rapid_inline': 'InlineRapidReference',
    'rapidhash': 'mbo::hash::rapidhash::Algorithm',
    'tembo4_inline': 'InlineTemboReference<4,4,mbo::hash::tembo::LaneReduction::kXor>',
    'tembo4_mul_inline': 'InlineTemboReference<4,4,mbo::hash::tembo::LaneReduction::kMultiply>',
    'tembo5_inline': 'InlineTemboReference<5,4,mbo::hash::tembo::LaneReduction::kMultiply>',
    'fambo_next6': 'search::FamboNext6',
    'fambo_next7': 'search::FamboNext7',
    'fambo6_u1': 'finalists::Fambo6Unroll1',
    'fambo6_u2': 'finalists::Fambo6Unroll2',
    'fambo6_separate': 'finalists::Fambo6Separate',
    'fambo6_dispatch': 'finalists::Fambo6Dispatch',
    'fambo7_u1': 'finalists::Fambo7Unroll1',
    'fambo7_u2': 'finalists::Fambo7Unroll2',
    'fambo7_separate': 'finalists::Fambo7Separate',
    'fambo7_dispatch': 'finalists::Fambo7Dispatch',
    'fambo6_split': 'finalists::Fambo6Split',
    'fambo7_split': 'finalists::Fambo7Split',
    'fambo8_bulk': 'finalists::Fambo8Bulk',
    'fambo12_bulk': 'finalists::Fambo12Bulk',
}
LARGE_SIZES = (8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576)
DEFAULT_NAMES = ('fambo_api', 'fambo_facade_control', 'fambo_inline', 'rapid_inline', 'tembo4_inline',
                 'tembo5_inline', 'fambo_next6', 'fambo_next7', 'fambo6_u1', 'fambo6_dispatch',
                 'fambo8_bulk', 'fambo12_bulk')


def generate(names, large=False, reverse=False):
    source = (PREVIOUS / 'benchmark.cc.in').read_text()
    sizes_text = re.search(r'kFullSizes = \{(.*?)\};', (ROOT.parents[1] / 'hash_benchmark.cc').read_text(), re.DOTALL)[1]
    sizes = re.findall(r'\d+', re.sub(r'//[^\n]*', '', sizes_text).replace("'", ''))
    if large:
        sizes += [str(value) for value in LARGE_SIZES]
    source = source.replace('@SIZES@', ','.join(sizes))
    source = source.replace('@ALL_INCLUDES@', '')
    source = source.replace('@ALL_HELPERS@', '')
    source = source.replace('@ALL_REGISTRATIONS@', '')
    source = source.replace('#include "mbo/hash/measurements/fambo_search_20261230/fambo_candidate.h"',
                            '#include "mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h"')
    source = source.replace('using search::benchmark_internal::Workload;', '''using search::benchmark_internal::Workload;
namespace finalists = mbo::hash::measurements::fambo_finalists;

// Reproduce the previous unannotated facade against the unchanged Fambo kernel.
// Code-generation records establish whether each actual call is outlined.
struct OriginalFamboFacade {
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed) noexcept {
    return mbo::hash::fambo::GetHash64(key, seed);
  }
};''')
    source = source.replace("constexpr std::uint64_t kSeed = 5'381;", '''#if defined(MBO_FINALIST_SEED_ZERO)
constexpr std::uint64_t kSeed = 0;
#else
constexpr std::uint64_t kSeed = 5'381;
#endif''')
    descriptors = []
    for index, name in enumerate(names):
        descriptors.append(f'''struct Desc{index}: {ALGORITHMS[name]} {{
          static constexpr int kBits = 64;
          static constexpr std::string_view Name() {{ return "{name}"; }}
        }};''')
    source = source.replace('@DESCRIPTORS@', '\n'.join(descriptors))
    indices = list(range(len(names)))
    if reverse:
        indices.reverse()
    return source.replace('@REGISTRATIONS@', '\n'.join(
        f'Register<Desc{index}>(workloads);' for index in indices))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True)
    parser.add_argument('--names', help='comma-separated subset; default is the twelve-entry confirmation registry')
    parser.add_argument('--large', action='store_true', help='extend exact sizes from 4 KiB to 1 MiB')
    parser.add_argument('--reverse', action='store_true', help='reverse registration order for independent layout confirmation')
    parser.add_argument('--output', type=Path, default=ROOT / 'confirmation_benchmark.cc')
    args = parser.parse_args()
    names = args.names.split(',') if args.names else list(DEFAULT_NAMES)
    if len(names) > 20 or len(names) != len(set(names)) or any(name not in ALGORITHMS for name in names):
        parser.error('algorithm subset must contain at most twenty unique registered names')
    result = subprocess.run([args.clang_format, '--style=file', '--assume-filename=' + str(args.output)],
                            input=generate(names, args.large, args.reverse), text=True, capture_output=True, check=True)
    args.output.write_text(result.stdout)
    args.output.with_suffix('.algorithms.json').write_text(json.dumps(names, indent=2) + '\n')
