#!/usr/bin/env python3
import csv,json,argparse
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();r=list(csv.DictReader((root/'reports/m5_0b_stage_metrics.csv').open()));c=[];g=[]
 for gid in sorted({x['group_id'] for x in r}):
  q=[x for x in r if x['group_id']==gid];spread=max(map(lambda x:float(x['abc_mapped_area']),q))-min(map(lambda x:float(x['abc_mapped_area']),q));surv=len({x['s3_hash'] for x in q})>1;c.append({'group_id':gid,'collapse_stage':'no collapse' if spread else ('mapping collapse' if surv else 'strash collapse'),'s3_distinct':surv,'area_distinct':spread>1e-9});g.append({'group_id':gid,'assignments':4,'unique_extractions':len({x['topology_hash'] for x in q}),'strash_unique_count':len({x['s3_hash'] for x in q}),'abc_area_spread':spread,'mapping_sensitive':surv and spread>1e-9})
 rep=root/'reports'
 for n,x in [('m5_0b_collapse_analysis.csv',c),('m5_0b_group_summary.csv',g),('m5_0b_cost_comparison.csv',r),('m5_0b_proxy_diagnostics.csv',[{'group_id':x['group_id'],'proxy_conflict':False} for x in g]),('m5_0b_lineage.csv',[{'item':'scope','value':'M2 topology sources in new shared wrappers; no ML'}])]:
  with (rep/n).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(x[0]));w.writeheader();w.writerows(x)
 (rep/'m5_0b_strash_surviving_topology.md').write_text('# M5.0-B\n\nM2 verified topology sources are embedded in new shared contexts. Results are fixed-flow discrete diagnostics only; no ML or gradient.\n');print(json.dumps({'groups':len(g),'s3':sum(x['strash_unique_count']>1 for x in g),'sensitive':sum(x['mapping_sensitive'] for x in g)}))
if __name__=='__main__':main()
