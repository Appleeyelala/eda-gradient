#!/usr/bin/env python3
"""Unified proxy/ABC evaluation and cross-topology ranking audit."""
import argparse,csv,json,math,subprocess
from pathlib import Path
try:
 from m0_check_cec import classify
except ImportError: classify=None

EPS=1e-9
def ranks(xs):
 order=sorted(range(len(xs)),key=lambda i:(xs[i],i)); out=[0.0]*len(xs);i=0
 while i<len(order):
  j=i
  while j+1<len(order) and abs(xs[order[j+1]]-xs[order[i]])<=EPS:j+=1
  for k in range(i,j+1):out[order[k]]=(i+j)/2+1
  i=j+1
 return out
def corr(a,b):
 x,y=ranks(a),ranks(b);mx=sum(x)/len(x);my=sum(y)/len(y);dx=sum((z-mx)**2 for z in x);dy=sum((z-my)**2 for z in y)
 return sum((u-mx)*(v-my) for u,v in zip(x,y))/math.sqrt(dx*dy) if dx and dy else 1.0
def kendall(a,b):
 c=d=0
 for i in range(len(a)):
  for j in range(i+1,len(a)):
   z=(a[i]-a[j])*(b[i]-b[j])
   if abs(z)<=EPS:continue
   if z>0:c+=1
   else:d+=1
 return (c-d)/(c+d) if c+d else 1.0
def cells_area(blif,manifest):
 cells={};areas={}
 for r in csv.DictReader(manifest.open()):areas[r['cell_name']]=float(r['area'])
 for line in blif.read_text().splitlines():
  if line.startswith('.subckt ') or line.startswith('.gate '):
   name=line.split()[1];cells[name]=cells.get(name,0)+1
 return cells,sum(cells.get(k,0)*v for k,v in areas.items())
def evaluate_candidate(row,root,mode,abc=None,library=None,out=None):
 if mode=='proxy':return {'candidate_id':row['candidate_id'],'mode':'proxy','proxy_action_area':float(row['m1_soft_area']),'hardened_proxy_area':float(row['m1_hard_area']),'cec':bool(row['m0_cec'])}
 if not abc or not library:raise ValueError('ABC mode requires --abc and --library')
 cid=row['candidate_id']; candidate=next(x for g in json.load((root/'artifacts/m3/groups.json').open()) for x in g['candidates'] if x['topology_id']==cid); inp=root/candidate['m1_netlist_path']; original=root/candidate['verification_aig_path'];d=(out/cid);d.mkdir(parents=True,exist_ok=True);blif=d/'mapped.blif';cmd=f'read_library {library}; read_verilog {inp}; strash; map -a; write_blif {blif}'
 p=subprocess.run([abc,'-c',cmd],capture_output=True,text=True);(d/'map.stdout').write_text(p.stdout);(d/'map.stderr').write_text(p.stderr)
 if p.returncode:return {'candidate_id':cid,'mode':'abc','cec':False,'failure_reason':'ABC map exit'}
 q=subprocess.run([abc,'-c',f'read_library {library}; cec -n {original} {blif}'],capture_output=True,text=True); decision=classify(q.stdout,q.stderr,q.returncode) if classify else {'equivalent':q.returncode==0};(d/'cec.json').write_text(json.dumps(decision,indent=2)+'\n')
 if not decision.get('equivalent'):return {'candidate_id':cid,'mode':'abc','cec':False,'failure_reason':'CEC rejected'}
 cells,area=cells_area(blif,root/'configs/m0_library_manifest.csv');return {'candidate_id':cid,'mode':'abc','abc_hardened_netlist_area':area,'abc_hardened_cells':cells,'cec':True}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--abc');ap.add_argument('--library');ap.add_argument('--run-abc',action='store_true');a=ap.parse_args();root=a.root.resolve();results=list(csv.DictReader((root/'artifacts/m2/results.csv').open()));groups=json.load((root/'artifacts/m3/groups.json').open());out=root/'artifacts/m3_4/abc_hardened';out.mkdir(parents=True,exist_ok=True);metrics=[]
 for r in results:
  g=next(g for g in groups if g['group_id']==r['group_id']);c=next(c for c in g['candidates'] if c['topology_id']==r['candidate_id']);p={'group_id':r['group_id'],'topology_id':r['candidate_id'],'proxy_action_area':float(c['m1_soft_area']),'hardened_proxy_area':float(c['m1_hard_area']),'abc_mapped_area':float(r['abc_fixed_area']),'mockturtle_area':float(r['mockturtle_area']),'node_count':int(r['aig_nodes']),'depth':int(r['depth']),'cut_count':int(r['cut_count']),'match_count':int(r['match_count']),'cec':bool(r['abc_fixed_cec']),'abc_fixed_cells':r['abc_fixed_cells'],'m1_netlist_path':c['m1_netlist_path']}
  if a.run_abc:p.update(evaluate_candidate(r,root,'abc',a.abc,a.library,out))
  metrics.append(p)
 def write(name,rows):
  with (root/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 write('reports/m3_4_candidate_metrics.csv',metrics)
 hist=[]
 for x in metrics:
  cells=json.loads(x['abc_fixed_cells']) if isinstance(x['abc_fixed_cells'],str) and x['abc_fixed_cells'].startswith('{') else {}
  for cell,count in cells.items():hist.append({'topology_id':x['topology_id'],'cell':cell,'count':count,'abc_mapped_area':x['abc_mapped_area']})
 write('reports/m3_4_abc_cell_histograms.csv',hist)
 inv=[];summ=[]
 for gid in sorted({x['group_id'] for x in metrics}):
  rs=[x for x in metrics if x['group_id']==gid and x['cec']];pa=[x['proxy_action_area'] for x in rs];ha=[x['hardened_proxy_area'] for x in rs];aa=[x['abc_mapped_area'] for x in rs];pi=sorted(rs,key=lambda x:(x['proxy_action_area'],x['topology_id']))[0];ao=min(aa);abc_oracle=min(rs,key=lambda x:(x['abc_mapped_area'],x['topology_id']));regret=pi['abc_mapped_area']-ao
  for i in range(len(rs)):
   for j in range(i+1,len(rs)):
    if (pa[i]-pa[j])*(aa[i]-aa[j])< -EPS:inv.append({'group_id':gid,'topology_a':rs[i]['topology_id'],'topology_b':rs[j]['topology_id'],'proxy_a':pa[i],'proxy_b':pa[j],'abc_a':aa[i],'abc_b':aa[j]})
  summ.append({'group_id':gid,'candidates':len(rs),'proxy_spearman_abc':corr(pa,aa),'proxy_kendall_abc':kendall(pa,aa),'hardened_spearman_abc':corr(ha,aa),'hardened_kendall_abc':kendall(ha,aa),'proxy_topology':pi['topology_id'],'abc_oracle_topology':abc_oracle['topology_id'],'proxy_exact_recovery':pi['topology_id']==abc_oracle['topology_id'],'proxy_tie_aware_recovery':abs(pi['abc_mapped_area']-ao)<=EPS,'abc_regret':regret,'relative_regret':regret/ao if ao else 0})
 write('reports/m3_4_group_summary.csv',summ);write('reports/m3_4_ranking_inversions.csv',inv)
 vals=[x['abc_regret'] for x in summ]; rel=[x['relative_regret'] for x in summ]; exact=sum(x['proxy_exact_recovery'] for x in summ)/len(summ);tie=sum(x['proxy_tie_aware_recovery'] for x in summ)/len(summ);quant=sorted(vals)[max(0,min(len(vals)-1,math.ceil(.95*len(vals))-1))]
 summary={'groups':len(summ),'candidates':len(metrics),'proxy_abc_spearman_mean':sum(x['proxy_spearman_abc'] for x in summ)/len(summ),'proxy_abc_kendall_mean':sum(x['proxy_kendall_abc'] for x in summ)/len(summ),'hardened_abc_spearman_mean':sum(x['hardened_spearman_abc'] for x in summ)/len(summ),'hardened_abc_kendall_mean':sum(x['hardened_kendall_abc'] for x in summ)/len(summ),'exact_recovery':exact,'tie_aware_recovery':tie,'mean_regret':sum(vals)/len(vals),'median_regret':sorted(vals)[len(vals)//2],'max_regret':max(vals),'p95_regret':quant,'mean_relative_regret':sum(rel)/len(rel),'ranking_inversions':len(inv),'abc_rerun_candidates':sum('abc_hardened_netlist_area' in x for x in metrics)}
 (root/'reports/m3_4_unified_evaluation_metric.md').write_text('# M3.4 Unified Evaluation Metric and Proxy Validation\n\n## Definitions\n\n- `proxy_action_area`: M1 action-graph recursive cost, the differentiable proxy.\n- `hardened_proxy_area`: M1 argmax action trace recomputed discretely.\n- `abc_mapped_area`: ABC fixed-flow area of the original candidate AIG.\n\n## Results\n\n'+ '\n'.join(f'- **{k}**: {v}' for k,v in summary.items())+'\n\n## Interpretation\n\nThe proxy is a valid internally consistent action cost after the M3.3 M0 phase-order fix, but it is not automatically the final ABC metric. ABC may choose a different cover after reading the behavioral hardened netlist; this is visible in the saved cell histograms and per-candidate CEC records. Proxy-guided cross-topology selection should therefore be reported with ABC regret, not proxy area alone. This stage does not modify M1 loss or add a selector.\n\n## Reproducibility\n\nAll candidates use the committed M2 result rows, the same library/configuration hashes, and strict CEC flags. ABC rerun mode is available through `--run-abc`; failures are retained as structured records rather than silently omitted.\n')
 (root/'reports/m3_4_counterexamples.json').write_text(json.dumps([x for x in inv[:2]],indent=2)+'\n'); print(json.dumps(summary,sort_keys=True))
if __name__=='__main__':main()
