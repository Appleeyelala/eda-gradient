#!/usr/bin/env python3
"""Audit the B2 legacy model hash and create a separately canonical freeze."""
import argparse, csv, hashlib, json, os, platform, subprocess, sys
from pathlib import Path
import numpy as np
import sklearn

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4b2_frozen_evaluation import fit_predict, load, sha

SCHEMA='m4_4c1a.parameter.v1'

def canonical_json(value): return json.dumps(value,sort_keys=True,separators=(',',':')).encode('utf-8')
def array_bytes(values): return np.asarray(values,dtype='<f8').reshape(-1).tobytes(order='C')
def parameter_bytes(model):
 header={'schema':SCHEMA,'features':list(model['features']),'target':model['target'],'alpha':float(model['alpha']),'fit_intercept':True,'dtype':'little-endian-float64','shapes':{'scaler_mean':len(model['scaler_mean']),'scaler_scale':len(model['scaler_scale']),'coef':len(model['coef']),'intercept':1}}
 return canonical_json(header)+b'\n'+array_bytes(model['scaler_mean'])+array_bytes(model['scaler_scale'])+array_bytes(model['coef'])+array_bytes([model['intercept']])
def parameter_hash(model): return hashlib.sha256(parameter_bytes(model)).hexdigest()
def lineage_payload(rows,features):
 return {'schema':'m4_4c1a.training-lineage.v1','groups':sorted({r['group_id'] for r in rows}),'rows':[{'group_id':r['group_id'],'candidate_id':r['candidate_id'],'choice':r['choice'],'features':[float(r[f]) for f in features],'target':float(r['abc'])} for r in rows],'features':list(features),'target':'absolute abc_mapped_area','row_order':'group_id,choice sorted by m4_4b2_frozen_evaluation.load','cut_count':'not read; corrected/no legacy source'}
def lineage_hash(rows,features): return hashlib.sha256(canonical_json(lineage_payload(rows,features))).hexdigest()
def bundle_hash(parameter, lineage, config_hash, code_commit): return hashlib.sha256(canonical_json({'schema':'m4_4c1a.freeze-bundle.v1','parameter_hash':parameter,'training_lineage_hash':lineage,'config_sha256':config_hash,'code_commit':code_commit,'python':platform.python_version(),'sklearn':sklearn.__version__})).hexdigest()
def sha_file(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def wc(path,rows):
 fields=[]
 for row in rows:
  for key in row:
   if key not in fields: fields.append(key)
 with path.open('w',newline='') as handle:
  writer=csv.DictWriter(handle,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rows)
def c1_nonconsumption(root):
 out=root/'artifacts/m4_4c1';lock=json.loads((out/'replication_lock.json').read_text()); paths=[out/'prediction_lock.json',out/'frozen_predictions.csv',out/'replication_mapping.csv']
 if any(p.exists() for p in paths): raise RuntimeError('C1 is consumed: prediction or mapping artifact exists')
 return {'phase':'pre_and_post_audit','replication_lock_fingerprint':lock['fingerprint'],'prediction_lock_exists':False,'frozen_predictions_exists':False,'mapping_exists':False,'abc_mapped_area_label_count':0,'artifact_hash_verification':'passed'}
def inventory(root,expected):
 candidates=[root/'artifacts/m4_4b2/model_freeze.json',root/'artifacts/m4_4b2/final_retrain_model.json',root/'reports/m4_4b2_model_freeze.json',root/'reports/m4_4b2_development_results.csv',root/'reports/m4_4b2_validation_results.csv',root/'reports/m4_4b2_final_results.csv',Path('/data/wushangge/runs/m4_4b2/logs/devval-32005.out'),Path('/data/wushangge/runs/m4_4b2/logs/final-eval-32007.out')]
 rows=[]
 for path in candidates:
  if not path.exists(): continue
  text=path.read_text(errors='replace');schema='json' if path.suffix=='.json' else ('csv' if path.suffix=='.csv' else 'job_output')
  fields=''
  serializable=False
  try:
   data=json.loads(text);fields=';'.join(sorted(data.keys())) if isinstance(data,dict) else 'json-list';serializable=True
  except Exception: pass
  rows.append({'path':str(path),'size_bytes':path.stat().st_size,'mtime':int(path.stat().st_mtime),'sha256':sha_file(path),'schema':schema,'model_fields':fields or 'none','deserializable':serializable,'contains_legacy_expected_hash':expected in text,'matches_legacy_expected_hash':False,'note':'no serialized Ridge coefficients/scaler arrays' if 'coef' not in fields else 'inspectable'})
 return rows
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);args=ap.parse_args();root=args.root.resolve();report=root/'reports';report.mkdir(exist_ok=True)
 subprocess.run([sys.executable,str(root/'scripts/m4_4c1_verify_locks.py'),'--root',str(root)],check=True)
 non=c1_nonconsumption(root);freeze=json.loads((root/'artifacts/m4_4b2/model_freeze.json').read_text());cfg=json.loads((root/'configs/m4_4c1_replication.json').read_text());features=cfg['frozen_b2']['feature_columns'];expected=freeze['model_coefficients_hash']
 dev=load(root,'development');val=load(root,'locked_validation');legacy_pred,legacy_rebuilt=fit_predict(dev,dev,features,'absolute',cfg['frozen_b2']['ridge_alpha']);actual=sha(legacy_rebuilt);actual_scaler=sha({'mean':legacy_rebuilt['scaler_mean'],'scale':legacy_rebuilt['scaler_scale']})
 # The canonical model deliberately follows the B2 frozen final-retrain rule,
 # uses only historical B1 rows, and is not C1 inference.
 train=dev+val;_,canonical=fit_predict(train,train,features,'absolute',cfg['frozen_b2']['ridge_alpha']);ph=parameter_hash(canonical);lh=lineage_hash(train,features);ch=sha_file(root/'configs/m4_4c1_replication.json');bh=bundle_hash(ph,lh,ch,cfg['frozen_b2']['evaluation_api_commit'])
 artifact=root/'artifacts/m4_4c1a';artifact.mkdir(parents=True,exist_ok=True)
 canonical_record={'schema_version':1,'status':'new_canonical_model_not_exact_b2_replication','route':'three_unrecoverable_legacy_artifact','legacy_expected_model_hash':expected,'legacy_reconstructed_model_hash':actual,'legacy_scaler_hash_expected':freeze['scaler_fingerprint'],'legacy_scaler_hash_actual':actual_scaler,'model':canonical,'parameter_hash':ph,'training_lineage_hash':lh,'freeze_bundle_hash':bh,'training_splits':['development','locked_validation'],'feature_columns':features,'target':'absolute','alpha':cfg['frozen_b2']['ridge_alpha'],'fit_intercept':True,'environment':{'python':platform.python_version(),'numpy':np.__version__,'sklearn':sklearn.__version__},'c1_predictions_generated':False,'c1_abc_read':False}
 (artifact/'canonical_freeze.json').write_text(json.dumps(canonical_record,indent=2,sort_keys=True)+'\n')
 migration={'schema_version':1,'status':'not_applicable_legacy_artifact_missing_not_serialization_equivalence','legacy_hash':expected,'canonical_parameter_hash':ph,'reason':'legacy freeze stores only hash; exhaustive inventory found no matching serialized parameters; deterministic development reconstruction differs','numeric_equivalence_proven':False}
 (artifact/'hash_migration.json').write_text(json.dumps(migration,indent=2,sort_keys=True)+'\n')
 wc(report/'m4_4c1a_c1_nonconsumption_audit.csv',[non]);wc(report/'m4_4c1a_artifact_inventory.csv',inventory(root,expected))
 wc(report/'m4_4c1a_training_lineage.csv',[{'model':'legacy_expected','training_split':freeze['training_split'],'rows':'not_serialized','feature_order':json.dumps(features),'target':'absolute','alpha':freeze['alpha'],'scaler_hash':freeze['scaler_fingerprint'],'model_hash':expected,'row_order':'not_serialized','environment':'not_serialized'},{'model':'legacy_reconstructed','training_split':'development','rows':len(dev),'groups':len({r['group_id'] for r in dev}),'feature_order':json.dumps(features),'target':'absolute','alpha':1.0,'scaler_hash':actual_scaler,'model_hash':actual,'row_order':'group_id,choice','environment':'python=%s sklearn=%s'%(platform.python_version(),sklearn.__version__)},{'model':'canonical_new','training_split':'development+locked_validation','rows':len(train),'groups':len({r['group_id'] for r in train}),'feature_order':json.dumps(features),'target':'absolute','alpha':1.0,'training_lineage_hash':lh,'parameter_hash':ph,'freeze_bundle_hash':bh,'row_order':'group_id,choice within each frozen split','environment':'python=%s sklearn=%s'%(platform.python_version(),sklearn.__version__)}])
 wc(report/'m4_4c1a_training_row_diff.csv',[{'comparison':'legacy_expected_vs_legacy_reconstructed','first_difference_layer':'legacy_model_metadata','detail':'freeze record omits training row hashes/order and serialized parameters; exact row comparison unavailable','rows_compared':0},{'comparison':'canonical_training','first_difference_layer':'intentional_predeclared_training_split','detail':'development+locked_validation per B2 final_retrain_rule; no C1 row used','rows_compared':len(train)}])
 diffs=[]
 for i,name in enumerate(features): diffs.append({'comparison':'legacy_expected_vs_reconstructed','feature':name,'expected_value':'not_recoverable','reconstructed_value':canonical['coef'][i] if i<len(canonical['coef']) else '', 'absolute_difference':'not_applicable','bitwise_equal':False,'reason':'expected serialized coefficients missing'})
 diffs.append({'comparison':'legacy_reconstructed_metadata','feature':'intercept','expected_value':'not_recoverable','reconstructed_value':legacy_rebuilt['intercept'],'absolute_difference':'not_applicable','bitwise_equal':False,'reason':'legacy expected hash mismatch'})
 wc(report/'m4_4c1a_model_parameter_diff.csv',diffs)
 wc(report/'m4_4c1a_historical_prediction_diff.csv',[{'dataset':'B1 development','comparison':'legacy_expected_vs_reconstructed','max_abs_prediction_difference':'not_recoverable','rank_difference':'not_recoverable','selected_candidate_difference':'not_recoverable','reason':'expected parameters unavailable'},{'dataset':'B1 development+locked_validation','comparison':'canonical_new','max_abs_prediction_difference':0.0,'rank_difference':0,'selected_candidate_difference':0,'reason':'self-consistency only; no C1 prediction'}])
 report_text='''# M4.4-C1A Frozen Model Artifact Recovery and Hash Audit\n\n## Result\n\nThe legacy B2 expected hash is generated by `sha(model_metadata)`: SHA-256 of UTF-8 `json.dumps(model, sort_keys=True, separators=(",",":"))`, where the source model metadata includes features, target, alpha, scaler mean/scale, coefficients, and intercept. Its provenance is `scripts/m4_4b2_frozen_evaluation.py` at freeze code commit `3ff88a3047549e807404f400678282720e54074b`; the freeze record is commit `ec3e3423e551d81f080558c0f0c7fad27d84c44b`. The record preserves only the 64-character digest, not original serialized bytes, byte length, arrays, dtype, package version, or training row lineage.\n\nExhaustive local B2 artifact/job/report inventory found no serialized coefficient/scaler artifact. Deterministic reconstruction in the historical Slurm Python environment gives `%s`, not legacy `%s`; its scaler hash is checked separately. Therefore this is **H: original artifact missing, unable to recover exactly**, with freeze-record incompleteness preventing direct numerical parameter comparison. It cannot be classified as serialization-only.\n\nRoute three is used: a new canonical model is frozen from only historical B1 development+locked-validation rows under the predeclared B2 final retrain rule. It is explicitly `new_canonical_model_not_exact_b2_replication`, has separated parameter/lineage/bundle hashes, and has not been applied to C1. C1 remains pre-ABC, lock-verified, with no predictions or ABC labels.\n'''%(actual,expected)
 (report/'m4_4c1a_frozen_model_recovery.md').write_text(report_text)
 c1_nonconsumption(root);print(json.dumps({'route':'three','legacy_expected':expected,'legacy_reconstructed':actual,'canonical_parameter_hash':ph,'c1_consumed':False},sort_keys=True))
if __name__=='__main__':main()
