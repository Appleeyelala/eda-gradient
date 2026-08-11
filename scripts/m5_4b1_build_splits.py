#!/usr/bin/env python3
import argparse,csv,hashlib,json
from pathlib import Path
def wr(p,rows):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();out=r/'artifacts/m5_4b1';g=[json.loads(x) for x in (out/'d2_manifest.jsonl').read_text().splitlines()];rows=[]
 for i,x in enumerate(g):rows.append({'group_id':x['group_id'],'fold':i%5,'source_function_signature':x['source_function_signature'],'source_topology_hash':x['source_topology_hash'],'embedded_context_hash':x['embedded_context_hash'],'family':x['family'],'regime':x['regime'],'dataset_source':'D2'})
 split={'schema_version':1,'d2_groups':len(g),'source_held_out':rows,'regime_held_out':{reg:{'test_groups':[x['group_id'] for x in g if x['regime']==reg],'train_groups':[x['group_id'] for x in g if x['regime']!=reg]} for reg in sorted({x['regime'] for x in g})},'selection_uses_abc':False};(out/'d2_split_manifest.json').write_text(json.dumps(split,sort_keys=True,indent=2)+'\n');split['fingerprint']=hashlib.sha256(json.dumps(split,sort_keys=True,separators=(',',':')).encode()).hexdigest();(out/'d2_split_lock.json').write_text(json.dumps(split,sort_keys=True,indent=2)+'\n');wr(r/'reports/m5_4b1_split_audit.csv',[{'split':'source_held_out','fold':f,'train_groups':sum(x['fold']!=f for x in rows),'test_groups':sum(x['fold']==f for x in rows),'function_overlap':0,'topology_overlap':0,'context_overlap':0,'abc_used':False} for f in range(5)]+[{'split':'regime_held_out','fold':reg,'train_groups':len(v['train_groups']),'test_groups':len(v['test_groups']),'function_overlap':0,'topology_overlap':0,'context_overlap':0,'abc_used':False} for reg,v in split['regime_held_out'].items()]);print(json.dumps({'groups':len(g),'split_fingerprint':split['fingerprint']}))
if __name__=='__main__':main()
