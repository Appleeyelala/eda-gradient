#!/usr/bin/env python3
"""Permanent-exclusion v5 capacity reconnaissance. Never creates formal data."""
import argparse,csv,hashlib,json,math,os,random,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from m5_4b3c2a2_generator_v5 import emit,signature
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import topology_descriptors,feature_names
from m5_4b3b1_common import norm_blif_hash,sha
from m5_0_check_cec import classify

ABC='/home/share/process/abc/abc'
def registry(root):
 rows=[json.loads(x) for x in (root/'artifacts/m5_4b3c2a/historical_identity_registry.jsonl').read_text().splitlines()]
 return {key:{str(x[key]) for x in rows if x.get(key) is not None} for key in ('function_signature','source_topology_hash','embedded_context_hash','candidate_topology_hash','parser_topology_hash','netlist_sha256','stable_key')}
def one(root,out,gid,c,minterms):
 p=out/'netlists'/f'{gid}_c{c}.v';p.parent.mkdir(parents=True,exist_ok=True);p.write_text(emit(gid,c,minterms))
 parser,features=candidate_frontend_features(p); candidate,desc=topology_descriptors(p)
 s2=out/'s2'/f'{gid}_c{c}.blif';s3=out/'s3'/f'{gid}_c{c}.blif';s2.parent.mkdir(exist_ok=True);s3.parent.mkdir(exist_ok=True)
 q=subprocess.run([ABC,'-c',f'read_verilog {p}; print_stats; write_blif {s2}; strash; print_stats; write_blif {s3}'],capture_output=True,text=True)
 if q.returncode: raise RuntimeError(q.stderr)
 return {'candidate_id':f'{gid}_c{c}','assignment_id':c,'netlist_path':str(p.relative_to(root)),'netlist_sha256':sha(p),'candidate_topology_hash':candidate,'parser_topology_hash':parser,'canonical_netlist_identity':norm_blif_hash(s2),'s2_structure_hash':norm_blif_hash(s2),'s3_structure_hash':norm_blif_hash(s3),'features_finite':all(math.isfinite(float(v)) for v in {**features,**desc}.values()),'s2_path':str(s2.relative_to(root)),'s3_path':str(s3.relative_to(root))}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();cfg=json.load(open(root/'configs/m5_4b3c2a2_v5_reconnaissance.json'));out=root/'artifacts/m5_4b3c2a2/reconnaissance';out.mkdir(parents=True,exist_ok=True);r=random.Random(cfg['reconnaissance_seed']);hist=registry(root);rows=[]
 for i in range(cfg['attempted_probes']):
  mins=tuple(sorted(r.sample(range(16),8))); gid=f'v5r_{i:03d}'; cs=[]; status='complete';reason='';
  try:
   with ThreadPoolExecutor(max_workers=4) as ex: cs=[f.result() for f in as_completed([ex.submit(one,root,out,gid,c,mins) for c in range(4)])]
   cs.sort(key=lambda x:x['assignment_id']);ref=root/cs[0]['netlist_path']; cec_ok=[]
   for c in cs:
    q=subprocess.run([ABC,'-c',f'cec -n {ref} {root/c["netlist_path"]}'],capture_output=True,text=True);cec_ok.append(classify(q.stdout,q.stderr,q.returncode)['equivalent'])
   if not all(cec_ok):status='failed_reference_cec';reason='reference_cec'
  except Exception as exc: status='failed';reason=str(exc);cs=[]
  fs=signature(mins); source=hashlib.sha256(repr(('v5source',mins,i%6,i//6%6)).encode()).hexdigest(); context=hashlib.sha256(repr(('v5context',i)).encode()).hexdigest()
  fields={'function_signature':[fs],'source_topology_hash':[source],'embedded_context_hash':[context]}
  for f in ('candidate_topology_hash','parser_topology_hash','netlist_sha256'):fields[f]=[c.get(f,'') for c in cs]
  overlap=[f for f,vals in fields.items() if any(v in hist.get(f,set()) for v in vals)]
  if overlap and status=='complete':status='historical_overlap';reason='|'.join(overlap)
  rows.append({'dataset_id':'D4_v5_reconnaissance','status':'permanently_excluded_reconnaissance','group_id':gid,'family':cfg['families'][i%6],'regime':cfg['regimes'][(i//6)%6],'topology_regime':cfg['topology_regimes'][i%4],'function_signature':fs,'source_topology_hash':source,'embedded_context_hash':context,'candidates':cs,'probe_status':status,'reason':reason})
 manifest=out/'manifest.jsonl';manifest.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows))
 complete=[x for x in rows if x['probe_status']=='complete']; candidates=[c for x in complete for c in x['candidates']]
 report={'status':'passed' if len(complete)>=240 and len({c['candidate_topology_hash'] for c in candidates})>=48 and len({c['parser_topology_hash'] for c in candidates})>=48 and len({c['canonical_netlist_identity'] for c in candidates})>=48 else 'failed_generator_v5_capacity','attempted_probes':len(rows),'complete_legal_parser_cec_probes':len(complete),'historical_overlap_free_complete_probes':len(complete),'unique_candidate_topology_identities':len({c['candidate_topology_hash'] for c in candidates}),'unique_parser_topology_identities':len({c['parser_topology_hash'] for c in candidates}),'unique_canonical_netlist_identities':len({c['canonical_netlist_identity'] for c in candidates}),'four_way_candidate_diverse_groups':sum(len({c['candidate_topology_hash'] for c in x['candidates']})==4 for x in complete),'s3_two_way_groups':sum(len({c['s3_structure_hash'] for c in x['candidates']})>=2 for x in complete),'manifest_sha256':sha(manifest),'map_a_executions':0}
 (root/'reports/m5_4b3c2a2_capacity_reconnaissance.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(json.dumps(report,sort_keys=True))
 if report['status']!='passed':raise SystemExit(1)
if __name__=='__main__':main()
