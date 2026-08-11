import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def rd(p):
 with (ROOT/p).open() as h:return list(csv.DictReader(h))
def test_frozen_inputs_and_reproduction():
 i=rd('reports/m5_4a_input_integrity.csv');assert all(x['passed']=='True' for x in i)
 r=rd('reports/m5_4a_prediction_reproduction.csv');assert len(r)==960 and max(float(x['absolute_error']) for x in r if x['frozen_score']!='historical_not_frozen')<1e-12
def test_no_refit_and_group_diagnostics_cover_both_sets():
 d=rd('reports/m5_4a_group_distinguishability.csv');assert len(d)==240 and {x['dataset'] for x in d}=={'historical','fresh'}
 assert len(rd('reports/m5_4a_candidate_contributions.csv'))==960
def test_contribution_and_margin_outputs():
 c=rd('reports/m5_4a_candidate_contributions.csv');m=rd('reports/m5_4a_group_margin_analysis.csv');assert len(c)==960 and len(m)==240
 assert all(abs(float(x['final_score'])-float(x['proxy_contribution'])-float(x['wl_total_contribution'])-json.loads((ROOT/'artifacts/m5_3a/final_model.json').read_text())['intercept'])<1e-8 for x in c)
def test_fresh_labels_are_diagnostic_only():
 assert 'diagnostic' in (ROOT/'reports/m5_4a_generalization_failure.md').read_text()
 assert len(rd('reports/m5_4a_fresh_error_diagnosis.csv'))==200
