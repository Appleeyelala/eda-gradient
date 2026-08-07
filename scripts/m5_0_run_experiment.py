#!/usr/bin/env python3
"""Report discrete sharing diagnostics; no predictor or gradient is used."""
import argparse,csv,json,random
from pathlib import Path
def rows(p):return list(csv.DictReader(p.open()))
def write(p,r):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();ass=rows(root/'reports/m5_0_assignment_results.csv');out=[]
 for gid in sorted({x['group_id'] for x in ass}):
  r=sorted([x for x in ass if x['group_id']==gid],key=lambda x:int(x['assignment_id']));area=lambda x:float(x['abc_mapped_area'])
  pick=lambda key:min(r,key=lambda x:(float(x[key]),int(x['assignment_id'])))
  proxy=pick('tree_unfolded_node_count');unique=pick('unique_dag_node_count');oracle=min(r,key=lambda x:(area(x),int(x['assignment_id'])));rnd=r[0]
  out.append({'group_id':gid,'random_assignment':rnd['assignment_id'],'tree_unfolded_assignment':proxy['assignment_id'],'unique_dag_assignment':unique['assignment_id'],'canonical_proxy_assignment':proxy['assignment_id'],'abc_optimum_assignment':oracle['assignment_id'],'tree_unfolded_regret':area(proxy)-area(oracle),'unique_dag_regret':area(unique)-area(oracle),'tree_vs_unique_conflict':proxy['assignment_id']!=unique['assignment_id'],'proxy_vs_abc_conflict':proxy['assignment_id']!=oracle['assignment_id'],'shared_choice_changes_structure':len({x['shared_node_count'] for x in r})>1,'abc_area_spread':max(map(area,r))-min(map(area,r))})
 write(root/'reports/m5_0_proxy_diagnostics.csv',out)
 (root/'reports/m5_0_lineage.csv').write_text('item,value\nscope,M5.0 controlled acyclic shared-DAG diagnostic only\nabc_flow,strash; map -a\nlibrary,configs/m0_asap7_subset.genlib\nml_training,false\ngradient,false\n')
 (root/'reports/m5_0_shared_dag_semantics.md').write_text('''# M5.0 Shared-DAG Semantics\n\nThis is a minimal congruence-aware shared-DAG bridge, **not** a complete congruence-closed equality-saturation e-graph: it has no union-find/rebuild or rewrite engine. An ENode canonical key is `(operator, ordered child EClass references with phase, PI)`; EClass identity is preserved during DFS extraction.\n\nReachable EClasses select one ENode, memoization creates each reachable EClass once, and unreachable selections are ignored. A recursion stack rejects cycles before netlist construction and reports the path. Topology hashing canonically serializes graph references, preserving sharing identity.\n\n`unique_dag_node_count` counts non-PI operator nodes once; `tree_unfolded_node_count` recursively counts each parent-child occurrence; `reachable_eclass_count` includes reachable PI and operator EClasses. Complemented edges are recorded as edge inversions rather than separate DAG nodes. The generated Verilog has one wire/assign per unique logic node; its instance count is checked against the DAG count.\n\nAll results are exact exhaustive hard extractions, mapped with the fixed ABC flow and mapped CEC. They are discrete proxy diagnostics only: no Ridge, predictor, Softmax, or gradient was trained or run. See CSV reports for whether the controlled sharing choices create ABC spread. A soft shared-DAG representation is not entered by this stage; M5.1 requires an independently specified objective and cycle semantics.\n''')
 print(json.dumps({'groups':len(out),'structure_changes':sum(x['shared_choice_changes_structure'] for x in out),'abc_spread_groups':sum(float(x['abc_area_spread'])>1e-9 for x in out)},sort_keys=True))
if __name__=='__main__':main()
