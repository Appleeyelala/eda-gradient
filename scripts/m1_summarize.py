#!/usr/bin/env python3
from pathlib import Path
import json,random,sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from m1_soft_dp import harden
r=Path(sys.argv[1]);rows=[]
for p in sorted((r/'artifacts/m1/training').glob('*/*.json')):
 with p.open() as f:x=json.load(f)
 with (r/f'artifacts/m1/cec/{x["case"]}/seed_{x["seed"]}.json').open() as f:c=json.load(f)
 x['cec']=c['equivalent'];x['area_gap']=x['hardened_area']-x['oracle_area'];rows.append(x)
(r/'artifacts/m1/results.json').write_text(json.dumps(rows,indent=2,sort_keys=True)+'\n');print(json.dumps(rows,indent=2))
rand={}
for p in sorted((r/'artifacts/m1/action_graphs').glob('*.json')):
 with p.open() as f:g=json.load(f)
 rand[p.stem]=[{'seed':s,'area':harden(g,rng=random.Random(s))[0]} for s in range(5)]
(r/'artifacts/m1/random_hard.json').write_text(json.dumps(rand,indent=2,sort_keys=True)+'\n')
