import csv,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def rd(p):
 with (ROOT/p).open() as h:return list(csv.DictReader(h))
def jl(p):return [json.loads(x) for x in (ROOT/p).read_text().splitlines() if x.strip()]
def locks():
 b=json.loads((ROOT/'artifacts/m5_3a/fresh_benchmark_lock.json').read_text());p=json.loads((ROOT/'artifacts/m5_3a/prediction_lock.json').read_text());m=json.loads((ROOT/'artifacts/m5_3a/final_model_freeze.json').read_text());return b,p,m
def test_default_formal_mapping_refuses_without_unlock():
 q=subprocess.run([sys.executable,str(ROOT/'scripts/m5_3b_unlock_and_map.py'),'--root',str(ROOT)],capture_output=True,text=True);assert q.returncode!=0 and 'unlock' in (q.stdout+q.stderr)
def test_preunlock_and_explicit_locks():
 b,p,m=locks();assert b['abc_mapped_area_count']==0 and p['formal_abc_mapped_area_count']==0;assert b['groups']==200 and b['candidates']==800
 assert len(rd('artifacts/m5_3a/frozen_predictions.csv'))==800
def test_formal_ground_truth_complete_and_joined():
 m=jl('artifacts/m5_3b/formal_mapping.jsonl');j=rd('reports/m5_3b_candidate_results.csv');assert len(m)==800 and len(j)==800
 assert all(x['mapping_status']=='completed' and x['mapped_cec']=='True' and float(x['abc_mapped_area'])>=0 for x in m)
 assert all(x['gradient_candidate']==x['predictor_candidate'] for x in j)
def test_no_pilot_and_prediction_area_integrity():
 j=rd('reports/m5_3b_candidate_results.csv');assert not any(x['group_id'].startswith('m5_3a_p') for x in j)
 assert 'abc_mapped_area' not in rd('artifacts/m5_3a/frozen_predictions.csv')[0]
def test_evaluation_has_all_methods():
 s=rd('reports/m5_3b_method_summary.csv');assert {x['method'] for x in s}=={'random_expectation','proxy','predictor','soft_corner','gradient'}
 assert len(rd('reports/m5_3b_group_results.csv'))==200
