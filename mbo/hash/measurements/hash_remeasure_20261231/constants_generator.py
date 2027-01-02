# SPDX-FileCopyrightText: Copyright (c) M. Boerger, the MBO Works authors
# SPDX-License-Identifier: Apache-2.0
"""Generate matched constant-placement and string_view-caller sweeps."""
import argparse,importlib.util,json,re,subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('fresh_registry',ROOT/'registry_generator.py');registry=importlib.util.module_from_spec(spec);spec.loader.exec_module(registry)
POLICIES={
 'f6_c_lit':'F6Literal','f6_c_entry':'F6Entry','f6_c_table':'F6Table','f6_c_table_entry':'F6TableEntry',
 't5_c_lit':'T5Literal','t5_c_entry':'T5Entry','t5_c_table':'T5Table','t5_c_table_entry':'T5TableEntry',
}
CONTROLS={
 'fambo_api':'mbo::hash::fambo::Algorithm','fambo_next6':'search::FamboNext6',
 'tembo5_inline':'InlineTemboReference<5,4,mbo::hash::tembo::LaneReduction::kMultiply>',
 'tembo5_lean_short':'mbo::hash::measurements::tembo5_optimization::Tembo5LeanShort','rapid_inline':'InlineRapidReference',
}

def generate(view=False):
 source,old=registry.generate();mapping={**CONTROLS,**{n:'mbo::hash::measurements::hash_remeasure::'+t for n,t in POLICIES.items()}}
 source=source.replace('#include <cstdint>','#include <cstdint>\n#include "mbo/hash/measurements/hash_remeasure_20261231/constants.h"')
 sizes=sorted(set(json.loads((ROOT.parent/'tembo5_optimization_20261231/screen_benchmark.manifest.json').read_text())['exact_sizes'])|set(range(1,257)))
 match=re.search(r'kExactSizes = std::to_array<std::size_t>\(\{(.*?)\}\);',source,re.DOTALL);source=source[:match.start(1)]+','.join(map(str,sizes))+source[match.end(1):]
 start=source.index('struct Desc0:');end=source.index('int main(',start)
 source=source[:start]+'\n'.join(f'struct Desc{i}: {cpp} {{static constexpr int kBits=64;static constexpr std::string_view Name(){{return "{name}";}}}};' for i,(name,cpp) in enumerate(mapping.items()))+'\n'+source[end:]
 source=re.sub(r'Register<Desc0>\(workloads\);.*?(?=\s*benchmark::Initialize)','\n'.join(f'Register<Desc{i}>(workloads);' for i in range(len(mapping))),source,flags=re.DOTALL)
 if view:
  source=source.replace('for (const auto _ : state) {','const std::string_view view(data);\n  for (const auto _ : state) {',1)
  source=source.replace('Algo::GetHash64(data,','Algo::GetHash64(view,').replace('Algo::GetHash128(data,','Algo::GetHash128(view,')
  source=source.replace('std::size_t counter = 0;','std::vector<std::string_view> views; views.reserve(keys.size());\n  for(const auto& key:keys)views.emplace_back(key);\n  std::size_t counter = 0;')
  source=source.replace('keys[counter++ & 1\'023]','views[counter++ & 1\'023]')
 manifest={**old,'algorithms':list(mapping),'bits':{n:64 for n in mapping},'exact_sizes':sizes,'cases':len(mapping)*(len(sizes)+18),'caller':'preconstructed string_view' if view else 'std::string conversion inside timed loop'}
 return source,manifest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--clang-format',required=True);p.add_argument('--view',action='store_true');p.add_argument('--output',type=Path);a=p.parse_args();output=a.output or ROOT/('views_benchmark.cc' if a.view else 'constants_benchmark.cc');source,manifest=generate(a.view)
 result=subprocess.run([a.clang_format,'--style=file','--assume-filename='+str(output)],input=source,text=True,capture_output=True,check=True);output.write_text(result.stdout);output.with_suffix('.manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');output.with_suffix('.algorithms.json').write_text(json.dumps(manifest['algorithms'],indent=2)+'\n')
