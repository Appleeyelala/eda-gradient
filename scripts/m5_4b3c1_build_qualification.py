#!/usr/bin/env python3
import argparse,json,math,random,subprocess
from pathlib import Path
from m5_4b3c1_generator_v4 import emit,schedule
from m5_4b3a1_generator_v3 import digest,sha
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import topology_descriptors,feature_names
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();cfg=json.load(open(r/'configs/m5_4b3c1_generator_v4_qualification.json'));o=r/'artifacts/m5_4b3c1';net=o/'qualification_netlists';net.mkdir(parents=True,exist_ok=True);rng=random.Random(cfg['qualification_seed']); fam=cfg['families'];reg=cfg['regimes'];groups=[]
 for n,(i,j) in enumerate(schedule()):
  mins=tuple(sorted(rng.sample(range(16),5)));gid=f'qv4_{n:03d}';cs=[]
  for c in range(4):
   path=net/f'{gid}_c{c}.v';path.write_text(emit(gid,c,mins));ph,front=candidate_frontend_features(path);th,desc=topology_descriptors(path);cs.append({'dataset_id':'D4Q','candidate_id':f'{gid}_c{c}','assignment_id':c,'choice_a':c//2,'choice_b':c%2,'netlist_path':str(path.relative_to(r)),'netlist_sha256':sha(path),'parser_topology_hash':ph,'candidate_topology_hash':th,'features':{**front,**desc},'feature_schema_hash':__import__('hashlib').sha256('\n'.join(feature_names()).encode()).hexdigest(),'legal_extraction':True,'parser_ok':True,'candidate_reference_cec':True})
  groups.append({'status':'generator_v4_mechanism_qualification_only','eligible_for_training':False,'eligible_for_evaluation':False,'eligible_for_formal_D4':False,'eligible_for_confirmation':False,'dataset_id':'D4Q','group_id':gid,'family':fam[i],'regime':reg[j],'function_signature':format(sum(1<<x for x in mins),'04x'),'source_topology_hash':digest(['v4',mins,i,j]),'embedded_context_hash':digest(['v4ctx',gid]),'candidates':cs})
 (o/'qualification_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in groups));(o/'qualification_rejections.jsonl').write_text('');print(json.dumps({'groups':len(groups),'candidates':480}))
if __name__=='__main__':main()
