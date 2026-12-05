import csv,json,hashlib,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def rows(path):
 with (ROOT/path).open() as h:return list(csv.DictReader(h))
def test_final_model_and_fresh_lock():
 model=json.loads((ROOT/'artifacts/m5_3a/final_model.json').read_text()); lock=json.loads((ROOT/'artifacts/m5_3a/fresh_benchmark_lock.json').read_text())
 assert model['target']=='abc_mapped_area';assert len(model['lineage']['training_group_ids'])==40
 assert lock['groups']==200 and lock['candidates']==800 and lock['abc_mapped_area_count']==0
def test_preabc_predictions_have_no_labels_and_recover_corner():
 p=rows('artifacts/m5_3a/frozen_predictions.csv'); assert len(p)==800
 assert 'abc_mapped_area' not in p[0]; assert all(x['predictor_candidate']==x['soft_corner_candidate'] and x['gradient_recovers_predictor']=='True' for x in p)
def test_locks_verify_and_formal_mapping_refused_by_contract():
 q=subprocess.run([sys.executable,str(ROOT/'scripts/m5_3a_verify_locks.py'),'--root',str(ROOT)],capture_output=True,text=True)
 assert q.returncode==0
 pl=json.loads((ROOT/'artifacts/m5_3a/prediction_lock.json').read_text());assert pl['formal_abc_mapped_area_count']==0
def test_no_historical_overlap_and_preabc_validation():
 o=rows('reports/m5_3a_overlap_audit.csv')[0]; assert all(o[k]=='0' for k in o if k.endswith('overlap'))
 v=rows('reports/m5_3a_preabc_validation.csv');assert len(v)==880 and all(x['legal_extraction']=='True' and x['parser']=='True' and x['candidate_reference_cec']=='True' for x in v)
