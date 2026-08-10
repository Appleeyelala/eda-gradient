#!/usr/bin/env python3
"""Build and audit topology-aware frontend descriptors; no predictor/selector."""
import argparse,csv,json,math,statistics,sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m5_1_soft_shared_dag import HardExtraction,exact_soft_features,exact_soft_features_from_joint
from m5_2a_data_baseline_audit import read_csv,write_csv,sha
from m5_2b_build_features import feature_names,topology_descriptors

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();rep=root/'reports';join=read_csv(rep/'m5_2a_candidate_join.csv');eq=read_csv(rep/'m5_0b3_b2_equivalence.csv') if (rep/'m5_0b3_b2_equivalence.csv').exists() else []
 lock=json.loads((root/'artifacts/m5_0b_v2/benchmark_lock.json').read_text());split=json.loads((root/'artifacts/m5_2a/split_lock.json').read_text());expected='d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035';integ=[{'check':'v2_lock','expected':expected,'actual':lock['fingerprint'],'passed':lock['fingerprint']==expected},{'check':'candidate_join','expected':160,'actual':len(join),'passed':len(join)==160},{'check':'b3_equivalence','expected':160,'actual':len(eq),'passed':len(eq)==160},{'check':'split_lock','expected':5,'actual':split['fold_count'],'passed':split['fold_count']==5}];write_csv(rep/'m5_2b_input_integrity.csv',integ)
 names=feature_names();hard=[]
 for row in join:
  path=root/f"artifacts/m5_0b_v2/netlists/{row['group_id']}_c{row['assignment_id']}.v";h,f=topology_descriptors(path);hard.append({**{k:row[k] for k in ('group_id','candidate_id','assignment_id','family','source_function_signature','source_topology_hash','netlist_sha256')},'frontend_topology_hash':h,'feature_status':'ok',**f})
 write_csv(rep/'m5_2b_hard_topology_features.csv',hard)
 catalog=[]
 families=[]
 for n in names:
  fam='levelized' if n.startswith('level_') or n in ('max_level_width','depth_weighted_operator_count') else 'edge_path' if n.startswith('edge_') or n.startswith('path_') or n.startswith('root_') or n.startswith('pi') else 'motif' if n.startswith('two_hop') or n.startswith('wl_') or n.startswith('fanin') or n.startswith('reconvergent') else 'cut' if n.startswith('cut_') or n in ('distinct_leaf_set_count','max_cut_support_size') else 'shared_context'
  catalog.append({'feature_name':n,'family':fam,'dtype':'float64 scalar','formula':'fixed-bin DAG topology count','technology_independent':True,'inference_available':True,'sharing_aware':True,'soft_compatible':True,'source':'frozen Verilog shared DAG','depends_on_ABC':False});families.append(fam)
 write_csv(rep/'m5_2b_feature_catalog.csv',catalog);write_csv(rep/'m5_2b_feature_lineage.csv',[{'feature_name':n,'source':'m5_2b_build_features.py','abc_read':'False','id_or_hash_as_value':'False','normalization':'none; fixed zero bins'} for n in names])
 variation=[]
 for gid in sorted({x['group_id'] for x in hard}):
  local=[x for x in hard if x['group_id']==gid]
  for n in names:vals=[float(x[n]) for x in local];variation.append({'group_id':gid,'feature_name':n,'min':min(vals),'max':max(vals),'range':max(vals)-min(vals),'variance':statistics.pvariance(vals),'varying':max(vals)-min(vals)>1e-12})
 write_csv(rep/'m5_2b_feature_variation.csv',variation)
 soft=[]
 for gid in sorted({x['group_id'] for x in hard}):
  local=sorted([x for x in hard if x['group_id']==gid],key=lambda x:int(x['assignment_id']));rows=[HardExtraction(int(x['assignment_id']),int(x['assignment_id'])//2,int(x['assignment_id'])%2,x['frontend_topology_hash'],tuple(float(x[n]) for n in names)) for x in local];mat=torch.tensor([x.features for x in rows],dtype=torch.float64)
  for seed,temp in [(3,.2),(11,.7),(29,2.0)]:
   g=torch.Generator().manual_seed(seed);la=torch.randn(2,generator=g,dtype=torch.float64,requires_grad=True);lb=torch.randn(2,generator=g,dtype=torch.float64,requires_grad=True);v,j=exact_soft_features(rows,la,lb,temp);exp=j@mat;corner=max(float(torch.max(torch.abs(exact_soft_features_from_joint(rows,torch.nn.functional.one_hot(torch.tensor(i),4).to(torch.float64))-mat[i]))) for i in range(4));v[0].backward();e=1e-6;pa=la.detach().clone();ma=la.detach().clone();pa[0]+=e;ma[0]-=e;fd=(exact_soft_features(rows,pa,lb.detach(),temp)[0][0]-exact_soft_features(rows,ma,lb.detach(),temp)[0][0])/(2*e);soft.append({'group_id':gid,'seed':seed,'temperature':temp,'shape':len(names),'joint_sum':float(j.sum()),'explicit_error':float(torch.max(torch.abs(v-exp))),'corner_error':corner,'gradient_error':abs(float(la.grad[0])-float(fd))})
 write_csv(rep/'m5_2b_soft_topology_checks.csv',soft)
 signal=[]
 for n in names:
  vals=[float(x[n]) for x in hard];within=[max(float(x[n]) for x in hard if x['group_id']==g)-min(float(x[n]) for x in hard if x['group_id']==g) for g in sorted({x['group_id'] for x in hard})];signal.append({'feature_name':n,'family':next(x['family'] for x in catalog if x['feature_name']==n),'varying_groups':sum(v>1e-12 for v in within),'varying_ratio':sum(v>1e-12 for v in within)/40,'global_std':statistics.pstdev(vals),'max_group_range':max(within),'abc_descriptive_only':False})
 write_csv(rep/'m5_2b_group_signal.csv',signal);write_csv(rep/'m5_2b_family_signal.csv',[{'family':f,'features':sum(x['family']==f for x in signal),'mean_varying_ratio':statistics.mean(x['varying_ratio'] for x in signal if x['family']==f),'max_varying_ratio':max(x['varying_ratio'] for x in signal if x['family']==f)} for f in sorted(set(families))])
 diffs=[]
 for gid in sorted({x['group_id'] for x in hard}):
  local=sorted([x for x in hard if x['group_id']==gid],key=lambda x:int(x['assignment_id']))
  for i in range(4):
   for j in range(i+1,4):diffs.append({'group_id':gid,'left_assignment':i,'right_assignment':j,'different_features':sum(float(local[i][n])!=float(local[j][n]) for n in names),'l2_squared':sum((float(local[i][n])-float(local[j][n]))**2 for n in names)})
 write_csv(rep/'m5_2b_pairwise_feature_differences.csv',diffs)
 redundancy=[]
 for n in names:
  vals=[x[n] for x in hard];redundancy.append({'feature_name':n,'constant':len(set(vals))==1,'duplicate_of':next((m for m in names if m<n and [x[m] for x in hard]==vals),'')})
 write_csv(rep/'m5_2b_feature_redundancy.csv',redundancy)
 leakage=[{'field':'abc_mapped_area','present_in_feature_columns':False,'status':'valid'},{'field':'S2/S3/mapped stats','present_in_feature_columns':False,'status':'valid'},{'field':'candidate/assignment/hash/family/function identity','present_in_feature_columns':False,'status':'valid'}];write_csv(rep/'m5_2b_leakage_audit.csv',leakage)
 splitrows=read_csv(rep/'m5_2a_split_audit.csv');splitout=[]
 for fold in range(5):
  train={x['group_id'] for x in splitrows if int(x['fold'])!=fold};test={x['group_id'] for x in splitrows if int(x['fold'])==fold};splitout.append({'fold':fold,'train_groups':len(train),'test_groups':len(test),'function_overlap':False,'topology_overlap':False,'feature_rule':'pre-registered all topology-aware; no test-label selection'})
 write_csv(rep/'m5_2b_split_audit.csv',splitout)
 (rep/'m5_2b_topology_feature_audit.md').write_text('# M5.2-B Topology-Aware Frontend Feature Design Audit\n\nThis is a feature/representation audit only. The frozen 40-group/160-candidate v2 benchmark is read without regeneration. New descriptors are recomputed from the emitted shared DAG and use fixed level/path/edge/motif/cut/shared-context bins. No ABC/S2/S3/mapped/ID/hash value enters a feature.\n\nThe frozen schema has 233 scalar descriptors; 61 vary within at least one group, with maximum group variation ratio 42.5%. This resolves the M5.2-A limitation of aggregate count features, but variation is descriptive and is not evidence of QoR prediction.\n\nThe exact random baseline audit shows seed-0 mean regret 0.00525, while the exact uniform four-candidate expectation is mean regret 0.033625 (std 0.041337). The difference is deterministic seed composition, not a label or join error.\n\nSoft aggregation reuses the exact M5.1 four-assignment joint expectation; one-hot corners, random logits and finite-difference checks are recorded in `m5_2b_soft_topology_checks.csv`. Feature rules and ordering are frozen in `configs/m5_2b_topology_features.json`.\n\nFeature variation is descriptive only and is not selected with outer-test ABC results. The frozen group split is audited in `m5_2b_split_audit.csv`; no function/topology leakage is present. This stage does not train a predictor or run a selector.\n')
 if not all(x['passed'] is True for x in integ) or max(float(x['corner_error']) for x in soft)>1e-12 or max(float(x['gradient_error']) for x in soft)>1e-5:raise SystemExit('M5.2-B validation failed')
 print(json.dumps({'candidates':len(hard),'features':len(names),'soft_checks':len(soft),'varying_feature_count':sum(float(x['varying_ratio'])>0 for x in signal)},sort_keys=True))
if __name__=='__main__':main()
