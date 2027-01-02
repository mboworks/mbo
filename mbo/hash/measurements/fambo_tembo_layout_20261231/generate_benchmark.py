# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate matched, bounded Fambo dispatch and Tembo organization experiments."""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import textwrap

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / 'fambo_finalists_20261230'
spec = importlib.util.spec_from_file_location('finalist_benchmark_generator', PREVIOUS / 'generate_benchmark.py')
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)

ALGORITHMS = {
    **previous.ALGORITHMS,
    'fambo6_dispatch_u1': 'layout::Fambo6DispatchUnroll1',
    'fambo6_dispatch_u4': 'layout::Fambo6DispatchUnroll4',
    'fambo7_dispatch_u4': 'layout::Fambo7DispatchUnroll4',
    'fambo_next5_u1': 'layout::FamboNext5Unroll1',
    'fambo_next5_u4': 'layout::FamboNext5Unroll4',
    'tembo5_api': 'mbo::hash::tembo::Algorithm<5,4>',
    'tembo5_flat_u1': 'layout::Tembo5FlatUnroll1',
    'tembo5_flat_u2': 'layout::Tembo5FlatUnroll2',
    'tembo5_flat_u4': 'layout::Tembo5FlatUnroll4',
    'tembo5_dispatch_u1': 'layout::Tembo5DispatchUnroll1',
    'tembo5_dispatch_u4': 'layout::Tembo5DispatchUnroll4',
    'tembo5_lean_u4': 'layout::Tembo5LeanUnroll4',
    'fambo5_mask_u1': 'layout::Fambo5MaskedUnroll1',
    'fambo5_mask_u4': 'layout::Fambo5MaskedUnroll4',
    'fambo6_mask_u1': 'layout::Fambo6MaskedUnroll1',
    'fambo6_mask_u4': 'layout::Fambo6MaskedUnroll4',
    'fambo7_mask_u4': 'layout::Fambo7MaskedUnroll4',
    'tembo5_mask_u1': 'layout::Tembo5MaskedUnroll1',
    'tembo5_mask_u4': 'layout::Tembo5MaskedUnroll4',
}
DEFAULT_NAMES = (
    'fambo_api', 'fambo_inline', 'rapid_inline', 'fambo_next6', 'fambo6_u1', 'fambo6_dispatch',
    'fambo6_dispatch_u1', 'fambo6_dispatch_u4', 'fambo_next7', 'fambo7_dispatch_u4',
    'tembo5_api', 'tembo5_inline', 'tembo5_flat_u1', 'tembo5_flat_u2', 'tembo5_flat_u4',
    'tembo5_dispatch_u1', 'tembo5_dispatch_u4', 'tembo5_lean_u4', 'fambo_next5_u1', 'fambo_next5_u4',
)
BOUNDARIES = (64, 80, 96, 112, 128, 160, 192, 224, 240, 256, 288, 320, 336, 384, 448, 512, 1024)

for lanes, constants, reduction in ((3, 4, 'kMultiply'), (4, 4, 'kXor'), (5, 4, 'kMultiply'),
                                     (6, 4, 'kMultiply'), (7, 4, 'kXor'), (8, 8, 'kXor'),
                                     (12, 8, 'kXor'), (16, 8, 'kXor')):
    prefix = f'tembo{lanes}'
    ALGORITHMS[prefix + '_api'] = (
        f'mbo::hash::tembo::Algorithm<{lanes},{constants},false,'
        f'mbo::hash::tembo::tembo_internal::DefaultSeedLengthMixing({lanes},{constants},false),'
        f'mbo::hash::tembo::LaneReduction::{reduction}>')
    ALGORITHMS[prefix + '_old_facade'] = (
        f'PreviousTemboFacade<{lanes},{constants},mbo::hash::tembo::LaneReduction::{reduction}>')
    ALGORITHMS.setdefault(prefix + '_inline',
        f'InlineTemboReference<{lanes},{constants},mbo::hash::tembo::LaneReduction::{reduction}>')
    for unroll in (1, 2, 4):
        options = ('layout::layout_internal::TemboOptions{'
            f'.lanes={lanes},.constants={constants},.unroll={unroll},'
            '.length_mixing=mbo::hash::tembo::tembo_internal::DefaultSeedLengthMixing('
            f'{lanes},{constants},false),.reduction=mbo::hash::tembo::LaneReduction::{reduction}' + '}')
        ALGORITHMS.setdefault(prefix + f'_flat_u{unroll}', f'layout::layout_internal::TemboLayout<{options}>')


def generate(names, reverse=False):
    previous.ALGORITHMS.update(ALGORITHMS)
    source = previous.generate(names, large=True, reverse=reverse)
    source = source.replace('mbo/hash/measurements/fambo_finalists_20261230/fambo_split.h',
                            'mbo/hash/measurements/fambo_tembo_layout_20261231/masked_medium.h')
    source = source.replace('namespace finalists = mbo::hash::measurements::fambo_finalists;',
        'namespace finalists = mbo::hash::measurements::fambo_finalists;\n'
        '''namespace layout = mbo::hash::measurements::fambo_tembo_layout;

template<std::uint64_t kLanes, std::uint64_t kConstants, mbo::hash::tembo::LaneReduction kReduction>
struct PreviousTemboFacade {
  static constexpr std::uint64_t GetHash64(std::string_view key, std::uint64_t seed) noexcept {
    return mbo::hash::tembo::GetHash64<kLanes,kConstants,false,
        mbo::hash::tembo::tembo_internal::DefaultSeedLengthMixing(kLanes,kConstants,false),kReduction>(key,seed);
  }
};''')
    pattern = r'kExactSizes = std::to_array<std::size_t>\(\{(.*?)\}\);'
    match = re.search(pattern, source, re.DOTALL)
    core_sizes = [int(value) for value in re.findall(r'\d+', match[1])]
    sizes = sorted(set(core_sizes) | {value + delta for value in BOUNDARIES for delta in (-1, 0, 1)})
    source = source[:match.start(1)] + ','.join(map(str, sizes)) + source[match.end(1):]
    source = source.replace('"constant 5381"', '"constant " + std::to_string(kSeed)')
    return source, {'algorithms': names, 'core_sizes': core_sizes, 'exact_sizes': sizes,
                    'cases': len(names) * (len(sizes) + 18)}


def manifest_json(value):
    """Keep the generated numeric size lists in the repository's JSON format."""
    text = json.dumps(value, indent=2)
    for key in ('core_sizes', 'exact_sizes'):
        numbers = ', '.join(map(str, value[key]))
        lines = textwrap.wrap(numbers, width=80, initial_indent='    ', subsequent_indent='    ',
                              break_long_words=False, break_on_hyphens=False)
        text = re.sub(r'("' + key + r'": \[)\n.*?\n  \]',
                      lambda match: match[1] + '\n' + '\n'.join(lines) + '\n  ]', text, flags=re.DOTALL)
    return text + '\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--clang-format', required=True)
    parser.add_argument('--names', help='comma-separated subset of at most twenty unique entries')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--output', type=Path, default=ROOT / 'screen_benchmark.cc')
    args = parser.parse_args()
    names = args.names.split(',') if args.names else list(DEFAULT_NAMES)
    if len(names) > 20 or len(names) != len(set(names)) or any(name not in ALGORITHMS for name in names):
        parser.error('use at most twenty unique registered algorithms')
    source, manifest = generate(names, args.reverse)
    result = subprocess.run([args.clang_format, '--style=file', '--assume-filename=' + str(args.output)],
                            input=source, text=True, capture_output=True, check=True)
    args.output.write_text(result.stdout)
    args.output.with_suffix('.algorithms.json').write_text(json.dumps(names, indent=2) + '\n')
    args.output.with_suffix('.manifest.json').write_text(manifest_json(manifest))
