"""Capture nine interleaved baseline/candidate Tembo benchmark rounds."""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import platform
import random
import subprocess

p=argparse.ArgumentParser()
p.add_argument('--baseline',required=True)
p.add_argument('--candidate',required=True)
p.add_argument('--output',required=True)
p.add_argument('--base-commit',default='3db5527edd')
p.add_argument('--header-sha',required=True)
p.add_argument('--min-time',default='0.01s')
p.add_argument('--order-seed',type=int,default=20261229)
p.add_argument('--filter',default='^BmHash64(Throughput)?<tembo_[0-9]+_[0-9]+>/')
a=p.parse_args()
out=Path(a.output)
out.mkdir(parents=True,exist_ok=True)
env=os.environ.copy()
env['MBO_HASH_BENCHMARK_FULL']='1'
meta={'host':platform.platform(),'architecture':platform.machine(),'started':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base_commit':a.base_commit,'candidate_header_sha256':a.header_sha,'repetitions':9,'aggregation':'mean of fastest 3 CPU-time samples; throughput highest 3 samples','commands':[],'binaries':{}}
for key in ['baseline','candidate']:
 binary=Path(getattr(a,key))
 meta['binaries'][key]={'path':str(binary),'sha256':hashlib.sha256(binary.read_bytes()).hexdigest()}
randomness=random.Random(a.order_seed)
for repetition in range(9):
 order=['baseline','candidate']
 randomness.shuffle(order)
 for variant in order:
  filename=f'{variant}-{repetition}.json'
  command=[getattr(a,variant),'--benchmark_filter='+a.filter,'--benchmark_repetitions=1','--benchmark_min_time='+a.min_time,'--benchmark_min_warmup_time=0.002','--benchmark_enable_random_interleaving=true','--benchmark_out_format=json','--benchmark_out='+str(out/filename)]
  with (out/f'{variant}-{repetition}.log').open('w') as log:
   subprocess.run(command,stdout=log,stderr=subprocess.STDOUT,env=env,check=True)
  meta['commands'].append({'round':repetition,'variant':variant,'command':command,'raw':filename})
  print(variant,repetition,flush=True)
meta['ended']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/'provenance.json').write_text(json.dumps(meta,indent=2)+'\n')
