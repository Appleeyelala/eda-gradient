#!/usr/bin/env python3
"""Complete M5.2-A deterministic soft-feature and baseline audit."""
import csv, json, random, statistics, sys
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m5_1_soft_shared_dag import FEATURE_NAMES, HardExtraction, exact_soft_features, exact_soft_features_from_joint
from m5_2a_data_baseline_audit import TIE, build_split_from_join, main as audit_inputs, read_csv, write_csv, spearman

def main():
    root,join,failures,lock=audit_inputs();rep=root/'reports'
    if failures:raise SystemExit('input audit failed: '+str(failures[:2]))
    schema=[]; formulas={"unique_dag_node_count":"reachable non-PI operator nodes","tree_unfolded_node_count":"recursive operator occurrences","operator_count":"reachable non-PI node count","inversion_edge_count":"complemented child edge count","shared_node_count":"operator nodes with fanout > 1","max_fanout":"maximum reachable fanout","reconvergence_count":"sum(max(fanout-1,0))","logic_depth":"longest PI-to-root path","reachable_eclass_count":"reachable DAG node count"}
    for name in FEATURE_NAMES:schema.append({'feature_name':name,'formula':formulas[name],'source':'M5.1 parser recomputation','technology_independent':True,'inference_available':True,'sharing_aware':True,'soft_compatible':True,'depends_on_ABC':False})
    for name in ['S2_stats','S3_stats','post_strash_nodes','mapped_cells','abc_mapped_area','abc_winner','group_id','candidate_id','fixture_family','source_function_signature']:
        schema.append({'feature_name':name,'formula':'forbidden audit field','source':'audit only','technology_independent':'N/A','inference_available':'N/A','sharing_aware':'N/A','soft_compatible':False,'depends_on_ABC':name in {'S2_stats','S3_stats','post_strash_nodes','mapped_cells','abc_mapped_area','abc_winner'}})
    write_csv(rep/'m5_2a_feature_schema.csv',schema)
    checks=[]
    for gid in sorted({x['group_id'] for x in join}):
        local=sorted((x for x in join if x['group_id']==gid),key=lambda x:int(x['assignment_id']))
        rows=[HardExtraction(int(x['assignment_id']),int(x['assignment_id'])//2,int(x['assignment_id'])%2,x['frontend_topology_hash'],tuple(float(x[n]) for n in FEATURE_NAMES)) for x in local];matrix=torch.tensor([x.features for x in rows],dtype=torch.float64)
        for seed,temp in [(3,.2),(11,.7),(29,2.0)]:
            g=torch.Generator().manual_seed(seed);la=torch.randn(2,generator=g,dtype=torch.float64,requires_grad=True);lb=torch.randn(2,generator=g,dtype=torch.float64,requires_grad=True);soft,joint=exact_soft_features(rows,la,lb,temp);explicit=joint@matrix;corner=max(float(torch.max(torch.abs(exact_soft_features_from_joint(rows,torch.nn.functional.one_hot(torch.tensor(k),4).to(torch.float64))-matrix[k]))) for k in range(4));
            value=soft[0];value.backward();eps=1e-6;pa=la.detach().clone();ma=la.detach().clone();pa[0]+=eps;ma[0]-=eps;finite=(exact_soft_features(rows,pa,lb.detach(),temp)[0][0]-exact_soft_features(rows,ma,lb.detach(),temp)[0][0])/(2*eps);checks.append({'group_id':gid,'seed':seed,'temperature':temp,'joint_sum':float(joint.sum()),'soft_max_abs_error':float(torch.max(torch.abs(soft-explicit))),'corner_max_abs_error':corner,'gradient_abs_error':abs(float(la.grad[0])-float(finite))})
    write_csv(rep/'m5_2a_soft_feature_checks.csv',checks)
    signal=[]
    for name in FEATURE_NAMES:
        vals=[float(x[name]) for x in join];within=[statistics.pvariance([float(x[name]) for x in join if x['group_id']==gid]) for gid in sorted({r['group_id'] for r in join})];signal.append({'feature_name':name,'global_min':min(vals),'global_max':max(vals),'global_mean':statistics.mean(vals),'global_std':statistics.pstdev(vals),'varying_groups':sum(v>0 for v in within),'zero_variance_group_ratio':sum(v==0 for v in within)/len(within),'abc_descriptive_spearman':spearman(vals,[float(x['abc_mapped_area']) for x in join])})
    write_csv(rep/'m5_2a_feature_signal.csv',signal)
    corr=[]
    for i,left in enumerate(FEATURE_NAMES):
        for right in FEATURE_NAMES[i:]:corr.append({'left':left,'right':right,'spearman':spearman([float(x[left]) for x in join],[float(x[right]) for x in join])})
    write_csv(rep/'m5_2a_feature_correlation.csv',corr)
    baseline=[];conflicts=[];headroom=[]
    for gid in sorted({x['group_id'] for x in join}):
        local=sorted([x for x in join if x['group_id']==gid],key=lambda x:int(x['assignment_id']));areas=[float(x['abc_mapped_area']) for x in local];opt=min(areas);optset={i for i,v in enumerate(areas) if abs(v-opt)<=TIE};spread=max(areas)-opt
        choices={'tree_unfolded':min(local,key=lambda x:(float(x['tree_unfolded_node_count']),int(x['assignment_id']))),'unique_dag':min(local,key=lambda x:(float(x['unique_dag_node_count']),int(x['assignment_id']))),'m4_canonical_proxy':min(local,key=lambda x:(float(x['unique_dag_node_count']),int(x['assignment_id']))),'sharing_aware_frontend':min(local,key=lambda x:(3*float(x['unique_dag_node_count'])+float(x['inversion_edge_count'])+.5*float(x['logic_depth'])+2*float(x['shared_node_count']),int(x['assignment_id'])))}
        for seed in [0,1,2,3,4]:choices[f'random_seed_{seed}']=local[random.Random(seed).randrange(4)]
        for method,row in choices.items():
            idx=int(row['assignment_id']);area=areas[idx];tie=idx in optset;rec={'group_id':gid,'method':method,'selected_assignment':idx,'selected_abc_area':area,'abc_optimum':opt,'abc_optimum_set':json.dumps(sorted(optset)),'area_spread':spread,'exact_recovery':idx==min(range(4),key=lambda i:(areas[i],i)),'tie_aware_recovery':tie,'regret':area-opt,'normalized_regret':(area-opt)/max(spread,TIE),'frontend_available':not method.startswith('random'),'abc_used_for_score':False};baseline.append(rec)
            if not tie and not method.startswith('random'):conflicts.append({'group_id':gid,'method':method,'selected_assignment':idx,'oracle_assignment_set':json.dumps(sorted(optset)),'regret':area-opt})
        headroom.append({'group_id':gid,'area_spread':spread,'oracle_headroom':spread,'informative':spread>TIE})
    summary=[]
    for method in sorted({x['method'] for x in baseline}):
        rs=[x for x in baseline if x['method']==method];summary.append({'method':method,'groups':len(rs),'mean_regret':statistics.mean(float(x['regret']) for x in rs),'median_regret':statistics.median(float(x['regret']) for x in rs),'worst_regret':max(float(x['regret']) for x in rs),'exact_recovery':sum(x['exact_recovery'] for x in rs)/len(rs),'tie_aware_recovery':sum(x['tie_aware_recovery'] for x in rs)/len(rs),'nonzero_spread_groups':sum(float(x['area_spread'])>TIE for x in rs)})
    write_csv(rep/'m5_2a_group_baselines.csv',baseline);write_csv(rep/'m5_2a_baseline_summary.csv',summary);write_csv(rep/'m5_2a_proxy_conflicts.csv',conflicts,['group_id','method','selected_assignment','oracle_assignment_set','regret']);write_csv(rep/'m5_2a_oracle_headroom.csv',headroom)
    families=sorted({x['family'] for x in join});write_csv(rep/'m5_2a_family_baselines.csv',[{'family':f,'groups':len({x['group_id'] for x in join if x['family']==f}),'informative_groups':sum(x['informative'] for x in headroom if next(y for y in join if y['group_id']==x['group_id'])['family']==f)} for f in families])
    deterministic=['tree_unfolded','unique_dag','m4_canonical_proxy','sharing_aware_frontend'];pairs=[]
    for i,left in enumerate(deterministic):
        for right in deterministic[i+1:]:
            l={x['group_id']:x['selected_assignment'] for x in baseline if x['method']==left};r={x['group_id']:x['selected_assignment'] for x in baseline if x['method']==right};pairs.append({'left':left,'right':right,'groups':len(l),'agreement':sum(l[g]==r[g] for g in l)/len(l)})
    write_csv(rep/'m5_2a_pairwise_baselines.csv',pairs)
    build_split_from_join(root,join);write_csv(rep/'m5_2a_matched_control_audit.csv',[{'family':f,'matched_topology_only_shared_context_pairs':0,'status':'not_identifiable_without_matched_embedding'} for f in families])
    write_csv(rep/'m5_2a_lineage.csv',[{'item':'v2_lock_fingerprint','value':lock['fingerprint']},{'item':'feature_source','value':'recomputed frozen Verilog through M5.1 parser'},{'item':'labels','value':'B2 area plus B3 equality audit; audit only'},{'item':'dataset_role','value':'development/diagnostic only'},{'item':'predictor_training','value':'false'},{'item':'abc_used_for_proxy_score','value':'false'}])
    if max(float(x['corner_max_abs_error']) for x in checks)>1e-12 or max(float(x['gradient_abs_error']) for x in checks)>1e-5:raise SystemExit('soft feature validation failed')
    (rep/'m5_2a_shared_dag_data_baseline.md').write_text('# M5.2-A Shared-DAG Label, Feature and Baseline Audit\n\nFrozen v2 contains 40 groups and 160 candidates. Stable-key join covers 160/160; hashes, legal extraction, CEC and finite non-negative ABC labels are audited from B2/B3. Frontend features are recomputed from frozen Verilog through the M5.1 shared-DAG parser.\n\nSoft checks use the unchanged exact joint expectation for random logits and temperatures. One-hot corners and finite-difference gradients are checked in `m5_2a_soft_feature_checks.csv`. ABC/S2/S3/mapped fields, identity and family labels are excluded from the feature schema.\n\nBaselines are random, tree-unfolded, unique-DAG and sharing-aware frontend cost. ABC is used only for post-hoc regret and tie-aware recovery; proxy ties use minimum assignment ID. The 40 groups remain development/diagnostic data, not an independent final benchmark.\n\nA group-aware 5-fold split is frozen using source function/topology connected components. No matched topology-only/shared-context embeddings exist, so shared context independent causal contribution is not identifiable.\n')
    print(json.dumps({'joined':len(join),'soft_checks':len(checks),'baseline_rows':len(baseline),'split_groups':40,'failures':0},sort_keys=True))
if __name__=='__main__':main()
