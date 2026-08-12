#!/usr/bin/env python3
"""Label-blind D3 pilot/formal builder. It never invokes ABC mapping."""
from __future__ import annotations
import argparse, hashlib, json, math, random, shutil, time
from pathlib import Path
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import feature_names, topology_descriptors
from m5_4b1_build_larger_development import cec
from m5_4b3a1_generator_v3 import digest, emit, sha

KEYMAP={"function_signature":"function","source_function_signature":"function","source_topology_hash":"source","embedded_context_hash":"context","candidate_topology_hash":"candidate","topology_hash":"candidate","parser_topology_hash":"parser","frontend_topology_hash":"parser","netlist_sha256":"net","netlist_hash":"net"}
def append(path,row):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('a') as h:h.write(json.dumps(row,sort_keys=True)+'\n');h.flush()
def registry(root):
 out={x:set() for x in ('function','source','context','candidate','parser','net')}
 def visit(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if k in KEYMAP and not isinstance(v,(dict,list)):out[KEYMAP[k]].add(str(v))
    if isinstance(v,(dict,list)):visit(v)
  elif isinstance(x,list):
   for y in x:visit(y)
 for p in root.glob('artifacts/**/*.jsonl'):
  if 'm5_4b3a2' in str(p):continue
  try: visit([json.loads(x) for x in p.read_text().splitlines() if x])
  except Exception:pass
 for p in root.glob('artifacts/m5_4b3a*/**/*.v'):
  if 'm5_4b3a2' not in str(p):out['net'].add(sha(p))
 return out
def schedule(cfg):
 return [(cfg['families'][i],cfg['regimes'][j]) for i,row in enumerate(cfg['cell_counts']) for j,n in enumerate(row) for _ in range(n)]
def build(root,cfg,scope,count,seed,sched,seen,rejections):
 rng=random.Random(seed); base=root/'artifacts/m5_4b3a2'; netdir=base/'netlists'/scope;netdir.mkdir(parents=True,exist_ok=True)
 progress=base/f'{scope}_progress.jsonl';progress.unlink(missing_ok=True); groups=[]; consecutive=0; started=time.monotonic(); schema=hashlib.sha256('\n'.join(feature_names()).encode()).hexdigest()
 for index in range(count):
  family,regime=sched[index%len(sched)]
  for attempt in range(1,cfg['max_attempts_per_group']+1):
   token=rng.getrandbits(63); terms=tuple(sorted(rng.sample(range(16),cfg['source_minterm_count'])));fsig=format(sum(1<<x for x in terms),'04x');gid=('d3_p%03d'%index if scope=='pilot' else 'd3_f%03d'%index)
   source=digest(['v3-source',token,terms,family,regime]);context=digest(['v3-context',token,family,regime])
   if fsig in seen['function'] or source in seen['source'] or context in seen['context']:
    append(rejections,{'scope':scope,'group_index':index,'attempt':attempt,'attempt_seed':token,'family':family,'regime':regime,'failure_layer':'group_identity','reason':'historical_group_identity','function_signature':fsig,'source_topology_hash':source,'embedded_context_hash':context});continue
   cs=[];paths=[];reason=None
   for assignment in range(4):
    path=netdir/f'{gid}_a{attempt:03d}_c{assignment}.v';path.write_text(emit(gid,assignment,terms,token));paths.append(path);net=sha(path)
    try:
     parser,front=candidate_frontend_features(path);topo,desc=topology_descriptors(path);finite=all(math.isfinite(float(x)) for x in {**front,**desc}.values())
    except Exception:parser=topo='';front=desc={};finite=False
    if not finite:reason='parser_or_feature_failure';break
    if topo in seen['candidate'] or parser in seen['parser'] or net in seen['net'] or topo in {x['candidate_topology_hash'] for x in cs} or parser in {x['parser_topology_hash'] for x in cs}:reason='parser_candidate_identity';break
    cs.append({'dataset_id':'D3','group_id':gid,'candidate_id':f'{gid}_c{assignment}','assignment_id':assignment,'choice_a':assignment//2,'choice_b':assignment%2,'family':family,'regime':regime,'function_signature':fsig,'source_topology_hash':source,'embedded_context_hash':context,'candidate_topology_hash':topo,'parser_topology_hash':parser,'netlist_sha256':net,'netlist_path':str(path.relative_to(root)),'generation_seed':seed,'legal_extraction':True,'parser_ok':True,'candidate_reference_cec':False,'feature_schema_hash':schema,'features':desc})
   if reason:
    for p in paths:p.unlink(missing_ok=True)
    append(rejections,{'scope':scope,'group_index':index,'attempt':attempt,'attempt_seed':token,'family':family,'regime':regime,'failure_layer':'candidate_identity','reason':reason,'function_signature':fsig,'source_topology_hash':source,'embedded_context_hash':context});consecutive+=reason=='parser_candidate_identity'
    if consecutive>=cfg['max_consecutive_parser_identity_rejections']:raise RuntimeError('stagnation parser identity')
    continue
   ref=root/cs[0]['netlist_path'];ok=all(cec(root,ref,root/c['netlist_path']) for c in cs)
   if not ok:
    for p in paths:p.unlink(missing_ok=True)
    append(rejections,{'scope':scope,'group_index':index,'attempt':attempt,'attempt_seed':token,'family':family,'regime':regime,'failure_layer':'reference_cec','reason':'candidate_reference_cec','function_signature':fsig});continue
   for c in cs:c['candidate_reference_cec']=True
   g={'dataset_id':'D3','status':'permanently_excluded_pilot' if scope=='pilot' else 'fresh_development_evaluation','eligible_for_training':False if scope=='pilot' else True,'eligible_for_evaluation':False if scope=='pilot' else True,'eligible_for_formal_d3':False if scope=='pilot' else True,'group_id':gid,'family':family,'regime':regime,'function_signature':fsig,'source_topology_hash':source,'embedded_context_hash':context,'generation_seed':seed,'candidates':cs}
   groups.append(g);append(progress,{'accepted_groups':len(groups),'family':family,'regime':regime,'attempts_for_group':attempt,'rejections':sum(1 for _ in rejections.open()) if rejections.exists() else 0,'elapsed_seconds':time.monotonic()-started})
   seen['function'].add(fsig);seen['source'].add(source);seen['context'].add(context);seen['candidate'].update(c['candidate_topology_hash'] for c in cs);seen['parser'].update(c['parser_topology_hash'] for c in cs);seen['net'].update(c['netlist_sha256'] for c in cs);consecutive=0;break
  else:raise RuntimeError(f'capacity failure {scope} group {index}')
 return groups
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m5_4b3a2_d3_formal_pre_abc.json').read_text());assert sum(map(sum,cfg['cell_counts']))==600
 out=root/'artifacts/m5_4b3a2';out.mkdir(exist_ok=True);rej=out/'d3_rejections.jsonl';rej.unlink(missing_ok=True);seen=registry(root);pilot_sched=[(cfg['families'][i%8],cfg['regimes'][(i//8)%6]) for i in range(20)]
 pilot=build(root,cfg,'pilot',20,cfg['pilot_master_seed'],pilot_sched,seen,rej);(out/'d3_pilot_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in pilot))
 formal=build(root,cfg,'formal',600,cfg['formal_master_seed'],schedule(cfg),seen,rej);tmp=out/'d3_formal_manifest.tmp.jsonl';tmp.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in formal));shutil.move(tmp,out/'d3_formal_manifest.jsonl');print(json.dumps({'pilot_groups':len(pilot),'formal_groups':len(formal),'formal_candidates':sum(len(x['candidates']) for x in formal)}))
if __name__=='__main__':main()
