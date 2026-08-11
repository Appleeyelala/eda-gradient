import csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def jl(p):return [json.loads(x) for x in (ROOT/p).read_text().splitlines() if x.strip()]
def rd(p):
 with (ROOT/p).open() as h:return list(csv.DictReader(h))
def test_d2_preabc_and_split_locks():
 l=json.loads((ROOT/'artifacts/m5_4b1/d2_preabc_lock.json').read_text());s=json.loads((ROOT/'artifacts/m5_4b1/d2_split_lock.json').read_text());assert l['groups']==500 and l['candidates']==2000 and s['d2_groups']==500
def test_d2_mapping_and_cec():
 x=jl('artifacts/m5_4b1/d2_mapping.jsonl');assert len(x)==2000 and all(y['mapped_cec'] and float(y['abc_mapped_area'])>=0 for y in x)
def test_combined_pool_preserves_consumed_status():
 l=json.loads((ROOT/'artifacts/m5_4b1/combined_development_lock.json').read_text());assert l['groups']==740 and l['candidates']==2960 and l['m5_3_status_preserved']
 assert any(x['dataset_source']=='D1' and x['original_status']=='consumed_confirmation' for x in rd('reports/m5_4b1_combined_summary.csv'))
def test_d2_preabc_feature_schema_and_group_shape():
 x=rd('reports/m5_4b1_preabc_feature_coverage.csv');assert len(x)==2000 and all(y['schema_233_or_more']=='True' and y['feature_finite']=='True' for y in x)
