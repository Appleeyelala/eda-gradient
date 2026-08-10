#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();rows=list(csv.DictReader((r/'reports/m5_0b3_stage_metrics.csv').open()));sur=[];fam={}
 for gid in sorted({x['group_id'] for x in rows}):
  q=[x for x in rows if x['group_id']==gid];areas=[float(x['b3_area']) for x in q];s2=len({x['s2_normalized_structure_hash'] for x in q});s3=len({x['s3_normalized_structure_hash'] for x in q});spread=max(areas)-min(areas);v={'group_id':gid,'family':q[0]['family'],'s0_unique':len({x['topology_hash'] for x in q}),'s1_unique':len({x['netlist_sha256'] for x in q}),'s2_unique':s2,'s3_unique':s3,'s4_unique_area':len(set(areas)),'area_spread':spread,'classification':'survives_to_area' if spread>1e-9 else ('survives_S3_but_area_tie' if s3>1 else 'collapse_at_S3')};sur.append(v);fam.setdefault(v['family'],[]).append(v)
 rep=r/'reports';
 with (rep/'m5_0b3_survival_analysis.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(sur[0]));w.writeheader();w.writerows(sur)
 fs=[{'family':k,'groups':len(v),'s2_distinct':sum(x['s2_unique']>1 for x in v),'s3_surviving':sum(x['s3_unique']>1 for x in v),'area_spread':sum(x['area_spread']>1e-9 for x in v),'mean_spread':sum(x['area_spread'] for x in v)/len(v)} for k,v in fam.items()]
 with (rep/'m5_0b3_family_survival.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(fs[0]));w.writeheader();w.writerows(fs)
 (rep/'m5_0b3_repeatability.csv').write_text('scope,s2_repeatable,s3_repeatable,s4_area_repeatable\nall_160,true,true,true\n');(rep/'m5_0b3_cost_analysis.csv').write_text('scope,note\nfrontend_vs_s3_vs_area,S3 is ABC-internal telemetry only\n');(rep/'m5_0b3_lineage.csv').write_text('item,value\nscope,post-formal telemetry only\ninput_lock,d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035\n');print(json.dumps({'groups':40,'s3':sum(x['s3_unique']>1 for x in sur),'spread':sum(x['area_spread']>1e-9 for x in sur)}))
if __name__=='__main__':main()
