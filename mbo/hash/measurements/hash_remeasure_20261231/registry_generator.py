# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate a fresh complete-registry sweep without changing historical sources."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('fresh_legacy_registry', ROOT.parent/'fambo_search_20261230/generate_benchmark.py')
legacy = importlib.util.module_from_spec(spec)
spec.loader.exec_module(legacy)
EXTRA = {
 'fambo_api':'mbo::hash::fambo::Algorithm',
 'fambo6_u1':'mbo::hash::measurements::fambo_finalists::Fambo6Unroll1',
 'fambo7_u1':'mbo::hash::measurements::fambo_finalists::Fambo7Unroll1',
 'fambo_next5_u1':'mbo::hash::measurements::fambo_tembo_layout::FamboNext5Unroll1',
 'fambo_next5_u4':'mbo::hash::measurements::fambo_tembo_layout::FamboNext5Unroll4',
 'tembo5_flat_u1':'mbo::hash::measurements::fambo_tembo_layout::Tembo5FlatUnroll1',
 'tembo5_lean_short':'mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort',
 'tembo5_end_bulk':'mbo::hash::measurements::tembo5_optimization::Tembo5EndBulk',
 'tembo5_end_large':'mbo::hash::measurements::tembo5_optimization::Tembo5EndLarge',
 'tembo5_preload_final':'mbo::hash::measurements::tembo5_optimization::Tembo5PreloadFinal',
 'tembo5_outline_bulk':'mbo::hash::measurements::tembo5_optimization::Tembo5OutlineBulk',
 'fambo_fuse_d211s':'mbo::hash::measurements::fambo_fuse::fuse_internal::DomainAlgorithm<mbo::hash::measurements::fambo_fuse::fuse_internal::DomainOptions{.mode=6,.left_secret=10,.right_secret=11,.first_rotation=13,.second_rotation=37,.preserve_short=true}>',
 'fambo_fuse_l102':'mbo::hash::measurements::fambo_fuse::fuse_internal::LeanAlgorithm<mbo::hash::measurements::fambo_fuse::fuse_internal::LeanOptions{.pairs=3,.right_secret=40,.first_rotation=23,.second_rotation=41,.length_mode=0}>',
}

def generate():
 source = legacy.generate(all_algorithms=True)
 source = source.replace('#include <cstdint>', '#include <cstdint>\n#include "mbo/hash/measurements/tembo5_optimization_20261231/tembo5_layout.h"\n#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_domain.h"\n#include "mbo/hash/measurements/fambo_fuse_20261231/fambo_fuse_lean.h"')
 core = json.loads((ROOT.parent/'fambo_tembo_layout_20261231/confirmation_benchmark.manifest.json').read_text())['core_sizes']
 match = re.search(r'kExactSizes = std::to_array<std::size_t>\(\{(.*?)\}\);',source,re.DOTALL)
 source = source[:match.start(1)]+','.join(map(str,core))+source[match.end(1):]
 rows=json.loads((ROOT.parent/'fambo_search_20261230/all_algorithms.json').read_text())
 basic=['dumbo','fambo','mumbo','fnv1a','xxh64','xxh3','rapidhash','siphash24','murmur3','tembo_3_4','tembo_4_4','tembo_5_4','tembo_6_4','tembo_7_4','tembo_8_4','tembo_12_4','tembo_16_4','tembo_8_8','tembo_12_8','tembo_16_8']
 mapping={name:f'std::tuple_element_t<{index},mbo::hash::algo::AllAlgorithms>' for index,name in enumerate(basic)}
 mapping.update(legacy.CONTROLS)
 for e in json.loads((ROOT.parent/'fambo_search_20261230/confirmation-candidates.json').read_text()):mapping[e['name']]=e['cpp_type']
 mapping.update({'jumbo':mapping['mumbo'],'xxh3_128':mapping['xxh3'],'murmur3_128':mapping['murmur3']})
 for e in rows:
  name=e['name']
  if name.endswith('_X'):
   lanes,constants=name.removeprefix('tembo_').removesuffix('_X').split('_');mapping[name]=f'mbo::hash::algo::TemboXorHash<{lanes},{constants}>'
  elif name.endswith('_L'):
   lanes,constants=name.removeprefix('tembo_').removesuffix('_L').split('_');mapping[name]=f'mbo::hash::algo::TemboHash<{lanes},{constants},false,mbo::hash::tembo::SeedLengthMixing::kEnabled>'
 entries=[(e['name'],mapping[e['name']],e['bits']) for e in rows]+[(name,cpp,64) for name,cpp in EXTRA.items()]
 descriptors='\n'.join(f'struct Desc{index}: {cpp} {{static constexpr int kBits={bits}; static constexpr std::string_view Name() {{return "{name}";}}}};' for index,(name,cpp,bits) in enumerate(entries))
 start=source.index('struct Desc0:');end=source.index('int main(',start);source=source[:start]+descriptors+'\n'+source[end:]
 source=re.sub(r'Register<Desc0>\(workloads\);.*?(?=\s*benchmark::Initialize)', '\n'.join(f'Register<Desc{index}>(workloads);' for index in range(len(entries))),source,flags=re.DOTALL)
 names=[e[0] for e in entries]
 return source,{'algorithms':names,'bits':{name:bits for name,_,bits in entries},'core_sizes':core,'exact_sizes':core,'cases':len(names)*(len(core)+18),'repetitions':11,'kept':7,'caller':'std::string conversion inside timed loop'}

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--clang-format',required=True);p.add_argument('--output',type=Path,default=ROOT/'registry_benchmark.cc');a=p.parse_args();source,manifest=generate()
 result=subprocess.run([a.clang_format,'--style=file','--assume-filename='+str(a.output)],input=source,text=True,capture_output=True,check=True)
 a.output.write_text(result.stdout);a.output.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');a.output.with_suffix('.algorithms.json').write_text(json.dumps(manifest['algorithms'],indent=2)+'\n')
