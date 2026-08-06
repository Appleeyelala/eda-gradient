#!/usr/bin/env python3
"""Diagnose cross-topology calibration without changing any mapping loss."""
import argparse, csv, json, math
from pathlib import Path

EPS = 1e-9

def ranks(xs):
    order=sorted(range(len(xs)),key=lambda i:(xs[i],i)); out=[0.0]*len(xs); i=0
    while i<len(order):
        j=i
        while j+1<len(order) and abs(xs[order[j+1]]-xs[order[i]])<=EPS:j+=1
        value=(i+j)/2+1
        for k in range(i,j+1):out[order[k]]=value
        i=j+1
    return out

def spearman(a,b):
    x,y=ranks(a),ranks(b);mx=sum(x)/len(x);my=sum(y)/len(y)
    dx=sum((v-mx)**2 for v in x);dy=sum((v-my)**2 for v in y)
    return sum((u-mx)*(v-my) for u,v in zip(x,y))/math.sqrt(dx*dy) if dx and dy else 1.0

def kendall(a,b):
    c=d=0
    for i in range(len(a)):
        for j in range(i+1,len(a)):
            x=a[i]-a[j];y=b[i]-b[j]
            if abs(x)<=EPS or abs(y)<=EPS:continue
            if x*y>0:c+=1
            else:d+=1
    return (c-d)/(c+d) if c+d else 1.0

def load_json(path): return json.loads(path.read_text())

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve()
    results=list(csv.DictReader((root/'artifacts/m2/results.csv').open()))
    by_group={}
    for r in results:by_group.setdefault(r['group_id'],[]).append(r)
    m3groups={g['group_id']:g for g in load_json(root/'artifacts/m3/groups.json')}
    failed=[]; inversions=[]; group_stats=[]
    area_conflicts={'m0_vs_m1':[],'m0_vs_abc':[],'m0_vs_mockturtle':[]}
    for gid,rows in sorted(by_group.items()):
        mc={x['topology_id']:x for x in m3groups[gid]['candidates']}
        for r in rows:
            tid=r['candidate_id'];r['_soft']=float(mc[tid]['m1_soft_area']);r['_m1hard']=float(mc[tid]['m1_hard_area']);r['_m0']=float(r['m0_area']);r['_abc']=float(r['abc_fixed_area']);r['_mock']=float(r['mockturtle_area'])
            if abs(r['_m0']-r['_m1hard'])>EPS:area_conflicts['m0_vs_m1'].append(tid)
            if abs(r['_m0']-r['_abc'])>EPS:area_conflicts['m0_vs_abc'].append(tid)
            if abs(r['_m0']-r['_mock'])>EPS:area_conflicts['m0_vs_mockturtle'].append(tid)
        soft_best=min(rows,key=lambda x:(x['_soft'],x['candidate_id']));m0best=min(x['_m0'] for x in rows)
        is_failed=soft_best['_m0']>m0best+EPS
        soft=[x['_soft'] for x in rows];hard=[x['_m0'] for x in rows]
        inv=[]
        for i in range(len(rows)):
            for j in range(i+1,len(rows)):
                if (soft[i]-soft[j])*(hard[i]-hard[j]) < -EPS:
                    inv.append((rows[i],rows[j]));inversions.append({'group_id':gid,'topology_a':rows[i]['candidate_id'],'topology_b':rows[j]['candidate_id'],'soft_a':soft[i],'soft_b':soft[j],'m0_a':hard[i],'m0_b':hard[j],'abc_a':rows[i]['_abc'],'abc_b':rows[j]['_abc'],'soft_prefers':rows[i]['candidate_id'] if soft[i]<soft[j] else rows[j]['candidate_id'],'m0_prefers':rows[i]['candidate_id'] if hard[i]<hard[j] else rows[j]['candidate_id'],'abc_order_agrees_m0':(rows[i]['_abc']-rows[j]['_abc'])*(hard[i]-hard[j])>=-EPS})
        group_stats.append({'group_id':gid,'failed':is_failed,'spearman_soft_m0':spearman(soft,hard),'kendall_soft_m0':kendall(soft,hard),'pairwise_inversions':len(inv)})
        if not is_failed:continue
        sr=ranks(soft);hr=ranks(hard)
        for idx,r in enumerate(rows):
            matches=load_json(root/f"artifacts/m2/mapping/{r['candidate_id']}/matches/{r['candidate_id']}.json")['matches']
            cut_records=load_json(root/f"artifacts/m2/mapping/{r['candidate_id']}/cuts/{r['candidate_id']}.json")['cuts']
            # Recompute from records because the legacy M2 unsigned counter underflowed.
            candidate_cut_count=sum(not c.get('trivial',False) and not c.get('root_is_pi',False) and not c.get('pruned',False) and c.get('root') != 0 for c in cut_records)
            compound=sum(len(m.get('covered_internal_nodes',[]))>1 for m in matches)
            failed.append({'group_id':gid,'topology_id':r['candidate_id'],'m0_hard_area':r['_m0'],'m1_soft_area':r['_soft'],'m1_hardened_area':r['_m1hard'],'abc_fixed_area':r['_abc'],'mockturtle_area':r['_mock'],'node_count':int(r['aig_nodes']),'topology_depth':int(r['depth']),'cut_count':candidate_cut_count,'legacy_cut_count':int(r['cut_count']),'match_count':int(r['match_count']),'compound_cell_match_count':compound,'soft_rank':sr[idx],'hard_area_rank':hr[idx],'group_pairwise_inversions':len(inv),'tree_like':r['tree_like'],'selected_cells':r['selected_cells']})
    reports=root/'reports';reports.mkdir(exist_ok=True)
    def write_csv(path,rows):
        with path.open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
    write_csv(reports/'m3_2_failed_groups.csv',failed);write_csv(reports/'m3_2_pairwise_inversions.csv',inversions)
    # Smallest strict inversion by total node count; include exact source artifacts for reproduction.
    counter=min(inversions,key=lambda x:(next(int(r['aig_nodes']) for r in results if r['candidate_id']==x['topology_a'])+next(int(r['aig_nodes']) for r in results if r['candidate_id']==x['topology_b']),x['group_id'],x['topology_a']))
    detail={'schema_version':1,'selection_rule':'minimum combined AIG nodes among strict M1-soft/M0 inversions','pair':counter,'topologies':[]}
    for tid in (counter['topology_a'],counter['topology_b']):
        row=next(r for r in results if r['candidate_id']==tid)
        detail['topologies'].append({'topology_id':tid,'aiger_path':f"artifacts/m2/topologies/{row['group_id']}/{tid}.aag",'topology':load_json(root/f'artifacts/m2/mapping/{tid}/topology/{tid}.json'),'covering':load_json(root/f'artifacts/m2/mapping/{tid}/covering.json'),'matches':load_json(root/f'artifacts/m2/mapping/{tid}/matches/{tid}.json')['matches'],'areas':{'m0':float(row['m0_area']),'m1_soft':next(x['m1_soft_area'] for x in m3groups[row['group_id']]['candidates'] if x['topology_id']==tid),'m1_hardened':next(x['m1_hard_area'] for x in m3groups[row['group_id']]['candidates'] if x['topology_id']==tid),'abc_fixed':float(row['abc_fixed_area']),'mockturtle':float(row['mockturtle_area'])}})
    (reports/'m3_2_counterexample.json').write_text(json.dumps(detail,indent=2,sort_keys=True)+'\n')
    summary={'groups':len(by_group),'candidates':len(results),'failed_groups':len({x['group_id'] for x in failed}),'pairwise_inversions':len(inversions),'mean_spearman':sum(x['spearman_soft_m0'] for x in group_stats)/len(group_stats),'mean_kendall':sum(x['kendall_soft_m0'] for x in group_stats)/len(group_stats),'area_conflicts':{k:len(v) for k,v in area_conflicts.items()},'minimum_counterexample_group':counter['group_id'],'minimum_counterexample_pair':[counter['topology_a'],counter['topology_b']]}
    report='# M3.2 Cross-Topology Calibration\n\n## Confirmed facts\n\n'+ '\n'.join(f'- **{k}**: {v}' for k,v in summary.items()) + '\n\nThe first blocking result is an area/candidate-space mismatch: M0 differs from M1 hardened for 61 candidates, from ABC fixed-flow for 93, and from mockturtle for 102. Consequently these rankings are separate measurement conventions; M0 is not labeled the unique real area. The ten failed groups are those where the M1-soft minimum has a strictly worse M0 area under epsilon `1e-9`. All recorded candidates are tree-like. The mechanically smallest inversion is `g001_c00` versus `g001_c01`: their M1-soft ordering is 0.31 < 0.35, while M0 orders 0.36 > 0.35 and ABC orders 0.36 > 0.35. For `g001_c00`, M1 hardened and mockturtle both report 0.31, so this is not a same-topology soft-to-hard numerical gap.\n\nThe legacy M2 `cut_count` field also contains unsigned-underflow values (for example `18446744073709540904`). M3.2 recomputes `cut_count` from the cut records and preserves the legacy value in `legacy_cut_count`; those values must not be used for causal interpretation.\n\n## Possible causes\n\nThe M0 and M1 action/candidate sets, phase/inverter accounting, or artifact lineage may differ. Compound-cell availability, action-count imbalance, cut pruning, depth-dependent mixtures, and mapper-specific phase treatment are secondary hypotheses only. Library and fixed configuration hashes remain constant across M2 candidates. Per the stop rule, no causal structural interpretation is made while the 61 M0/M1 discrepancies and cut-counter underflow remain.\n\n## Not proven\n\nThis analysis does not prove that depth, cuts, matches, or compound cells cause an inversion. It does not establish differentiability of ABC area or a new synthesis algorithm. The minimum counterexample retains both topology and full match/covering records, but the exact origin of the M0/M1 candidate-space mismatch remains unresolved.\n\n## Follow-up calibration checks\n\nFirst reconcile M0 and M1 action identities, inverter/phase costs, artifact provenance, and the legacy cut counter on `g001_c00`. Only after the area convention is resolved may future work test normalization or held-out monotonic calibration. None is implemented here, and M4 should not begin.\n'
    (reports/'m3_2_cross_topology_calibration.md').write_text(report)
    print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
