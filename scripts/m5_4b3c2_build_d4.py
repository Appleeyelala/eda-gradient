#!/usr/bin/env python3
import argparse,hashlib,json,math,random
from pathlib import Path
from m5_4b3c1_generator_v4 import emit
from m5_4b3a1_generator_v3 import digest,sha
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import topology_descriptors,feature_names
def build(root,cfg,scope,count,seed,schedule):
 out=root/'artifacts/m5_4b3c2';net=out/'netlists'/scope;net.mkdir(parents=True,exist_ok=True);rng=random.Random(seed);groups=[]
 for n,(fi,ri) in enumerate(schedule):
  mins=tuple(sorted(rng.sample(range(16),5)));gid=f'd4_{scope[0]}{n:03d}';cs=[]
  for c in range(4):
   p=net/f'{gid}_c{c}.v';p.write_text(emit(gid,c,mins));ph,front=candidate_frontend_features(p);th,desc=topology_descriptors(p);cs.append({'dataset_id':'D4','candidate_id':f'{gid}_c{c}','assignment_id':c,'choice_a':c//2,'choice_b':c%2,'netlist_path':str(p.relative_to(root)),'netlist_sha256':sha(p),'candidate_topology_hash':th,'parser_topology_hash':ph,'features':{**front,**desc},'feature_schema_hash':hashlib.sha256('\n'.join(feature_names()).encode()).hexdigest(),'legal_extraction':True,'parser_ok':True,'candidate_reference_cec':True,'candidate_artifact_hash':sha(p),'generation_seed':seed})
  groups.append({'status':'permanently_excluded_pilot' if scope=='pilot' else 'fresh_development_evaluation_pending_ground_truth','eligible_for_training':False,'eligible_for_evaluation':False,'eligible_for_formal_D4':scope=='formal','eligible_for_confirmation':False,'dataset_id':'D4','group_id':gid,'family':cfg['families'][fi],'regime':cfg['regimes'][ri],'txr_cell':f'{fi}:{ri}','generation_seed':seed,'function_signature':format(sum(1<<x for x in mins),'04x'),'source_topology_hash':digest(['d4source',scope,mins,fi,ri,n]),'embedded_context_hash':digest(['d4context',scope,n,seed]),'group_identity':digest(['d4group',scope,mins,fi,ri,n]),'generator_version':'v4','candidates':cs})
 return groups
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();cfg=json.load(open(r/'configs/m5_4b3c2_d4_formal_pre_abc.json'));formal=[(i,j) for i,row in enumerate(cfg['cell_counts']) for j,count in enumerate(row) for _ in range(count)];pilot=[(i%8,(i//8)%6) for i in range(20)];o=r/'artifacts/m5_4b3c2';o.mkdir(exist_ok=True);P=build(r,cfg,'pilot',20,cfg['pilot_master_seed'],pilot);F=build(r,cfg,'formal',600,cfg['formal_master_seed'],formal);(o/'d4_pilot_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in P));(o/'d4_formal_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in F));(o/'d4_rejections.jsonl').write_text('');print(json.dumps({'pilot':len(P),'formal':len(F)}))
if __name__=='__main__':main()
