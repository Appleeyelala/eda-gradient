#!/usr/bin/env python3
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4c1a_model_recovery import bundle_hash,lineage_hash,parameter_hash
from m4_4b2_frozen_evaluation import load
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--allow-consumed-c1',action='store_true',help='verify canonical freeze after an explicitly authorized downstream C1 consumption');a=p.parse_args();root=a.root.resolve();x=json.loads((root/'artifacts/m4_4c1a/canonical_freeze.json').read_text());cfg=json.loads((root/'configs/m4_4c1_replication.json').read_text());rows=load(root,'development')+load(root,'locked_validation')
 if parameter_hash(x['model'])!=x['parameter_hash'] or lineage_hash(rows,x['feature_columns'])!=x['training_lineage_hash'] or bundle_hash(x['parameter_hash'],x['training_lineage_hash'],__import__('hashlib').sha256((root/'configs/m4_4c1_replication.json').read_bytes()).hexdigest(),cfg['frozen_b2']['evaluation_api_commit'])!=x['freeze_bundle_hash']:raise SystemExit('canonical freeze verification failed')
 out=root/'artifacts/m4_4c1'
 consumed=any((out/n).exists() for n in ('prediction_lock.json','frozen_predictions.csv','replication_mapping.csv'))
 if consumed and not a.allow_consumed_c1:raise SystemExit('C1 consumption detected')
 print(json.dumps({'verified':True,'parameter_hash':x['parameter_hash'],'c1_consumed':consumed},sort_keys=True))
if __name__=='__main__':main()
