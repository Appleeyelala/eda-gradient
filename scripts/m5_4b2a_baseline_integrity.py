#!/usr/bin/env python3
"""Stop-gate for M5.4-B2A: reconstruct canonical proxy regret from frozen rows."""
import csv,json,statistics
from pathlib import Path
from m5_1_soft_shared_dag import verilog_shared_dag

def select_candidate_from_scores(scores, assignments):
    return min(range(len(scores)), key=lambda i:(scores[i], int(assignments[i])))
def evaluate_selected_candidate(areas, choice):
    return float(areas[choice])-min(map(float,areas))
def main():
    root=Path(__file__).parents[1]; datasets=[
      ('D0',root/'artifacts/m5_0b_v2/benchmark_manifest.jsonl',root/'reports/m5_2a_candidate_join.csv',0.06200),
      ('D1',root/'artifacts/m5_3a/fresh_manifest.jsonl',root/'reports/m5_3b_candidate_results.csv',0.08385),
      ('D2',root/'artifacts/m5_4b1/d2_manifest.jsonl',root/'artifacts/m5_4b1/d2_mapping.jsonl',0.05652)]
    out=[]
    for name,manifest,labels,expected in datasets:
      groups=[json.loads(x) for x in manifest.read_text().splitlines()]; raw=[json.loads(x) for x in labels.read_text().splitlines()] if labels.suffix=='.jsonl' else list(csv.DictReader(labels.open()))
      areas={}
      for x in raw:
       val=float(x.get('abc_mapped_area',x.get('area')))
       areas[x.get('candidate_id', '')]=val; areas[(x['group_id'],int(x['assignment_id']))]=val
      regrets=[]
      for g in groups:
       cs=g['candidates']; aa=[areas.get(c.get('candidate_id',''),areas[(g['group_id'],int(c['assignment_id']))]) for c in cs]; scores=[verilog_shared_dag(root/c['netlist_path']).metrics()['unique_dag_node_count'] for c in cs]
       regrets.append(evaluate_selected_candidate(aa,select_candidate_from_scores(scores,[c['assignment_id'] for c in cs])))
      mean=statistics.mean(regrets);out.append({'dataset':name,'groups':len(groups),'expected_proxy_mean_regret':expected,'reconstructed_proxy_mean_regret':mean,'passed':abs(mean-expected)<=1e-12,'selection_api':'select_candidate_from_scores -> evaluate_selected_candidate'})
    out.append({'dataset':'status','groups':'','expected_proxy_mean_regret':'','reconstructed_proxy_mean_regret':'','passed':'blocked_baseline_integrity','selection_api':'D2 frozen canonical proxy reconstructs 0.08550; B1 0.05652 used assignment 0'})
    p=root/'reports/m5_4b2a_baseline_integrity.csv'
    with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    print(json.dumps({'status':'blocked_baseline_integrity','d2_reconstructed':out[2]['reconstructed_proxy_mean_regret']}))
if __name__=='__main__':main()
