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


def generate(all_algorithms=False):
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
        f'struct Desc{index}: {cpp_type} {{static constexpr int kBits = 64; static constexpr std::string_view Name() {{return "{name}";}}}};'
        for index, (name, cpp_type) in enumerate(algorithms.items())))
    source = source.replace('@REGISTRATIONS@', '\n'.join(
        f'  Register<Desc{index}>(workloads);' for index in range(len(algorithms))))

    source = source.replace('@ALL_INCLUDES@', '#include <concepts>\n#include <tuple>\n#include "mbo/hash/hash_test_util.h"' if all_algorithms else '')
    helpers = r"""
template<typename Algo, int kWidth>
struct WidthDescriptor: Algo {
  static constexpr int kBits = kWidth;
  static std::string Name() {
    if constexpr (kWidth == 128) {
      if constexpr (std::same_as<Algo, mbo::hash::algo::MumboHash>) {
        return "jumbo";
      } else {
        return std::string(Algo::Name()) + "_128";
      }
    } else {
      return std::string(Algo::Name());
    }
  }
};
template<typename... Algos>
void RegisterAvailable(const std::vector<Workload>& workloads, std::tuple<Algos...> /*algorithms*/) {
  const auto register_one = [&]<typename Algo>() {
    // The original entries already include these two APIs.
    if (Algo::Name() != "fambo" && Algo::Name() != "rapidhash") {
      Register<WidthDescriptor<Algo,64>>(workloads);
    }
    if constexpr (mbo::hash::HasGetHash128<Algo>) {
      Register<WidthDescriptor<Algo,128>>(workloads);
    }
  };
  (register_one.template operator()<Algos>(), ...);
}
"""
    registrations = r"""
  RegisterAvailable(workloads,mbo::hash::algo::AllAlgorithms{});
  RegisterAvailable(workloads,mbo::hash::algo::TemboXorAlgorithms{});
  using mbo::hash::algo::TemboHash;
  using enum mbo::hash::tembo::SeedLengthMixing;
  RegisterAvailable(workloads,std::tuple<TemboHash<3,4,false,kEnabled>,TemboHash<4,4,false,kEnabled>,TemboHash<5,4,false,kEnabled>>{});
"""
    source = source.replace('@ALL_HELPERS@', helpers if all_algorithms else '')
    return source.replace('@ALL_REGISTRATIONS@', registrations if all_algorithms else '')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--all-algorithms', action='store_true', help='register all public native hashes and Tembo benchmark variants')
    parser.add_argument('--clang-format', required=True, help='cached repository compiler formatter')
    parser.add_argument('--output', type=Path, default=ROOT / 'confirmation_benchmark.cc')
    args = parser.parse_args()
    result = subprocess.run([args.clang_format, '--style=file', '--assume-filename=' + str(args.output)],
                            input=generate(args.all_algorithms), text=True, capture_output=True, check=True)
    args.output.write_text(result.stdout)
