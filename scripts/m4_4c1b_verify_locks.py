#!/usr/bin/env python3
import argparse,csv,hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4c1a_model_recovery import parameter_hash,lineage_hash,bundle_hash
from m4_4b2_frozen_evaluation import load
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--require-prediction',action='store_true');p.add_argument('--pre-unlock',action='store_true');a=p.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m4_4c1b_confirmation.json').read_text());can=json.loads((root/'artifacts/m4_4c1a/canonical_freeze.json').read_text())
 rows=load(root,'development')+load(root,'locked_validation');ch=hashlib.sha256((root/'configs/m4_4c1_replication.json').read_bytes()).hexdigest()
 if parameter_hash(can['model'])!=cfg['canonical_hashes']['parameter_hash'] or lineage_hash(rows,cfg['features'])!=cfg['canonical_hashes']['training_lineage_hash'] or bundle_hash(cfg['canonical_hashes']['parameter_hash'],cfg['canonical_hashes']['training_lineage_hash'],ch,'570a1dff794c3262fad98f80731e8bc5b69de971')!=cfg['canonical_hashes']['freeze_bundle_hash']:raise SystemExit('canonical freeze hash mismatch')
 out=root/'artifacts/m4_4c1';lock=json.loads((out/'replication_lock.json').read_text())
 if lock['fingerprint']!=cfg['c1_lock']:raise SystemExit('C1 benchmark lock mismatch')
 for item in lock['artifacts']:
  if hashlib.sha256((root/item['path']).read_bytes()).hexdigest()!=item['sha256']:raise SystemExit('C1 artifact mutation')
 pred=out/'prediction_lock.json'
 if a.require_prediction or a.pre_unlock:
  if not pred.exists():raise SystemExit('prediction lock missing')
  x=json.loads(pred.read_text());csvp=out/'frozen_predictions.csv'
  if x['c1_lock']!=lock['fingerprint'] or hashlib.sha256(csvp.read_bytes()).hexdigest()!=x['prediction_sha256']:raise SystemExit('prediction lock mismatch')
  if a.pre_unlock:
   if (out/'replication_mapping.csv').exists():raise SystemExit('mapping already exists; C1 consumed')
   fields=next(csv.reader(csvp.open()));
   if any('abc' in f.lower() for f in fields):raise SystemExit('prediction contains ABC label')
 print(json.dumps({'verified':True,'c1_lock':lock['fingerprint'],'prediction_verified':pred.exists(),'pre_unlock':a.pre_unlock},sort_keys=True))
if __name__=='__main__':main()
