import json,subprocess,sys
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).parents[2]
def groups(name):return [json.loads(x) for x in (ROOT/'artifacts/m5_4b3a2'/name).read_text().splitlines() if x]
def test_locks_and_zero_gate():
 for s in ('m5_4b3a1_verify_generator_qualification.py','m5_4b3a2_verify_pre_abc_lock.py','m5_4b3a2_verify_splits.py'):
  assert subprocess.run([sys.executable,'scripts/'+s]+(['--root',str(ROOT)] if 'b3a1' in s else []),cwd=ROOT).returncode==0
 gate=json.loads((ROOT/'reports/m5_4b3a2_zero_label_gate.json').read_text());assert gate['formal_ABC_label_count']==gate['mapped_BLIF_count']==gate['prediction_rows']==gate['gradient_rows']==0
def test_sizes_schedule_and_assignments():
 p,f=groups('d3_pilot_manifest.jsonl'),groups('d3_formal_manifest.jsonl');assert len(p)==20 and sum(map(lambda x:len(x['candidates']),p))==80 and len(f)==600 and sum(map(lambda x:len(x['candidates']),f))==2400
 assert set(Counter(x['family'] for x in f).values())=={75};assert set(Counter(x['regime'] for x in f).values())=={100}
 for g in f:assert [(x['assignment_id'],x['choice_a'],x['choice_b']) for x in g['candidates']]==[(0,0,0),(1,0,1),(2,1,0),(3,1,1)]
def test_identity_features_and_pilot_exclusion():
 p,f=groups('d3_pilot_manifest.jsonl'),groups('d3_formal_manifest.jsonl');pc=[x for g in p for x in g['candidates']];fc=[x for g in f for x in g['candidates']]
 for field in ('function_signature','source_topology_hash','embedded_context_hash') :assert not {g[field] for g in p}&{g[field] for g in f}
 assert not {x['parser_topology_hash'] for x in pc}&{x['parser_topology_hash'] for x in fc};assert len({x['candidate_id'] for x in fc})==2400;assert all(len(x['features'])==233 for x in fc);assert all(g['status']=='permanently_excluded_pilot' and not g['eligible_for_formal_d3'] for g in p)
def test_splits_are_label_blind_shape():
 m=json.loads((ROOT/'artifacts/m5_4b3a2/d3_split_manifest.json').read_text());assert all(len(x['test_groups'])==120 for x in m['P1_d3_source_identity_held_out'].values());assert len(set().union(*(set(x['test_groups']) for x in m['P1_d3_source_identity_held_out'].values())))==600;assert all(len(x['test_groups'])==100 for x in m['P2_d3_regime_held_out'].values());assert [len(m['P3_historical_to_d3']['train_groups']),len(m['P3_historical_to_d3']['test_groups'])]==[740,600]
