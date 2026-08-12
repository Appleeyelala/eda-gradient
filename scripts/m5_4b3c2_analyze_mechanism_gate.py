#!/usr/bin/env python3
import argparse,csv,json
from collections import Counter,defaultdict
from pathlib import Path
def write(p,rows):
 with Path(p).open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();cfg=json.load(open(r/'configs/m5_4b3c2_d4_formal_pre_abc.json'));rows=list(csv.DictReader(open(r/'artifacts/m5_4b3c2/d4_stage_telemetry.csv')));d=defaultdict(list)
 for x in rows:d[x['group_id']].append(x)
 gr=[]
 for gid,xs in d.items():
  u2=len({x['s2_structure_hash'] for x in xs});u3=len({x['s3_structure_hash'] for x in xs});gr.append({'group_id':gid,'family':xs[0]['family'],'regime':xs[0]['regime'],'txr_cell':xs[0]['txr_cell'],'s2_unique':u2,'s3_unique':u3,'s2_diverse':u2>=2,'s3_surviving':u3>=2,'full':u3==4,'partial':u3 in (2,3),'collapse':u2>=2 and u3==1})
 write(r/'reports/m5_4b3c2_group_s3_survival.csv',gr)
 def agg(key,path):
  x=defaultdict(list)
  for z in gr:x[z[key]].append(z)
  out=[{key:k,'groups':len(v),'surviving':sum(q['s3_surviving'] for q in v),'ratio':sum(q['s3_surviving'] for q in v)/len(v),'full':sum(q['full'] for q in v),'partial':sum(q['partial'] for q in v),'collapsed':sum(q['collapse'] for q in v)} for k,v in sorted(x.items())];write(path,out);return out
 fam=agg('family',r/'reports/m5_4b3c2_family_survival.csv');reg=agg('regime',r/'reports/m5_4b3c2_regime_survival.csv');txr=agg('txr_cell',r/'reports/m5_4b3c2_txr_survival.csv');g=cfg['s3_gate'];passed=sum(x['s2_diverse'] for x in gr)>=g['s2_diverse_min'] and sum(x['s3_surviving'] for x in gr)>=g['s3_surviving_min'] and sum(x['ratio']>=.25 for x in fam)>=6 and sum(x['ratio']>=.25 for x in reg)>=5 and sum(x['surviving']>0 for x in txr)>=36
 (r/'reports/m5_4b3c2_mechanism_gate.json').write_text(json.dumps({'status':'passed' if passed else 'mechanism_ineligible_strash_survival','s2_diverse_groups':sum(x['s2_diverse'] for x in gr),'s3_surviving_groups':sum(x['s3_surviving'] for x in gr),'full_groups':sum(x['full'] for x in gr),'partial_groups':sum(x['partial'] for x in gr),'collapse_groups':sum(x['collapse'] for x in gr),'family_gate':sum(x['ratio']>=.25 for x in fam)>=6,'regime_gate':sum(x['ratio']>=.25 for x in reg)>=5,'txr_gate':sum(x['surviving']>0 for x in txr)>=36},indent=2)+'\n');print(json.dumps({'groups':len(gr),'passed':passed}))
if __name__=='__main__':main()
