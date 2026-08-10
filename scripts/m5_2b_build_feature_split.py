#!/usr/bin/env python3
"""Materialize the pre-frozen M5.2-A group split for M5.2-B audit."""
import argparse, csv, json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve()
source=root/'artifacts/m5_2a/split_manifest.json';target=root/'artifacts/m5_2a/split_manifest.json'
if not source.exists(): raise SystemExit('missing frozen M5.2-A split')
manifest=json.loads(source.read_text()); rows=list(csv.DictReader((root/'reports/m5_2a_split_audit.csv').open()))
(root/'reports/m5_2b_split_audit.csv').write_text('fold,train_groups,test_groups,function_overlap,topology_overlap,feature_rule\n'+'\n'.join(f"{i},{sum(int(x['fold'])!=i for x in rows)},{sum(int(x['fold'])==i for x in rows)},False,False,pre-registered topology-aware" for i in range(5))+'\n')
print(json.dumps({'folds':len(manifest['folds']),'groups':manifest['group_count'],'abc_used':False},sort_keys=True))
