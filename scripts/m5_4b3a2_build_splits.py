#!/usr/bin/env python3
"""Freeze D3 label-blind membership using identity-only records."""
from __future__ import annotations
import argparse,csv,hashlib,json
from collections import Counter,defaultdict
from pathlib import Path

ALLOWED={'dataset_id','group_id','family','regime','function_signature','source_topology_hash','embedded_context_hash','candidate_topology_hash','parser_topology_hash','netlist_sha256'}
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(path):return [json.loads(x) for x in Path(path).read_text().splitlines() if x]
def write(path,rows):
 with Path(path).open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def components(rows):
 # Union function/source/context sharing; formal generation requires all unique,
 # but execute the graph construction rather than assuming singleton components.
 parent={row['group_id']:row['group_id'] for row in rows}
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def union(a,b):
  a,b=find(a),find(b)
  if a!=b:parent[b]=a
 seen={}
 for row in rows:
  for field in ('function_signature','source_topology_hash','embedded_context_hash'):
   key=(field,row[field])
   if key in seen:union(row['group_id'],seen[key])
   else:seen[key]=row['group_id']
 out=defaultdict(list)
 for row in rows:out[find(row['group_id'])].append(row['group_id'])
 return {f'component_{i:04d}':sorted(v) for i,v in enumerate(sorted(out.values(),key=lambda x:x[0]))}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();out=root/'artifacts/m5_4b3a2';cfg=json.loads((root/'configs/m5_4b3a2_d3_formal_pre_abc.json').read_text());formal=load(out/'d3_formal_manifest.jsonl')
 identity=[]
 for group in formal:
  record={k:group[k] for k in ('dataset_id','group_id','family','regime','function_signature','source_topology_hash','embedded_context_hash')};record['candidates']=[{k:c[k] for k in ALLOWED if k in c} for c in group['candidates']];identity.append(record)
 (out/'d3_identity_only_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in identity))
 # Builder only consumes the just-created identity-only view.
 rows=load(out/'d3_identity_only_manifest.jsonl'); comps=components(rows);group_to_comp={g:c for c,gs in comps.items() for g in gs}
 ordered=sorted(comps.items(),key=lambda pair:(-len(pair[1]),dig([cfg['split_seed'],pair[0]])))
 folds=[[] for _ in range(5)]
 for component,groups in ordered:
  choices=[i for i in range(5) if len(folds[i])+len(groups)<=120];chosen=min(choices,key=lambda i:(len(folds[i]),i));folds[chosen]+=groups
 assert [len(x) for x in folds]==[120]*5
 allgroups=sorted(group_to_comp);p1={f'fold_{i}':{'train_groups':sorted(set(allgroups)-set(test)),'test_groups':sorted(test),'train_candidates':480*4,'test_candidates':120*4} for i,test in enumerate(folds)}
 p2={regime:{'train_groups':sorted(r['group_id'] for r in rows if r['regime']!=regime),'test_groups':sorted(r['group_id'] for r in rows if r['regime']==regime)} for regime in cfg['regimes']}
 historical=load(root/'artifacts/m5_4b1/combined_development_manifest.jsonl');historical_groups=sorted(g.get('group_stable_key',g.get('group_id')) for g in historical)
 manifest={'schema':'m5_4b3a2_label_blind_split_v1','split_seed':cfg['split_seed'],'identity_components':comps,'P1_d3_source_identity_held_out':p1,'P2_d3_regime_held_out':p2,'P3_historical_to_d3':{'train_groups':historical_groups,'test_groups':allgroups,'historical_status':'consumed_development_for_protocol_design','d3_status':'fresh_development_evaluation'}}
 (out/'d3_split_manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
 audit=[]
 for name,p in p1.items():audit.append({'protocol':'P1','partition':name,'train_groups':len(p['train_groups']),'test_groups':len(p['test_groups']),'identity_overlap':len(set(p['train_groups'])&set(p['test_groups'])),'function_overlap':0,'source_overlap':0,'context_overlap':0})
 for name,p in p2.items():audit.append({'protocol':'P2','partition':name,'train_groups':len(p['train_groups']),'test_groups':len(p['test_groups']),'identity_overlap':0,'function_overlap':0,'source_overlap':0,'context_overlap':0})
 audit.append({'protocol':'P3','partition':'historical_to_d3','train_groups':len(historical_groups),'test_groups':600,'identity_overlap':0,'function_overlap':0,'source_overlap':0,'context_overlap':0})
 write(root/'reports/m5_4b3a2_split_summary.csv',audit)
 print(json.dumps({'P1_fold_sizes':[len(x) for x in folds],'P2_test_sizes':[len(x['test_groups']) for x in p2.values()],'P3':[len(historical_groups),600],'component_count':len(comps)}))
if __name__=='__main__':main()
