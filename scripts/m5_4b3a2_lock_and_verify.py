#!/usr/bin/env python3
from __future__ import annotations
import hashlib,json
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def root():return Path(__file__).parents[1]
def make_split_lock():
 r=root();o=r/'artifacts/m5_4b3a2';m=json.loads((o/'d3_split_manifest.json').read_text());body={'stage':'M5.4-B3A2 label-blind split lock','formal_manifest_sha256':sha(o/'d3_formal_manifest.jsonl'),'identity_only_manifest_sha256':sha(o/'d3_identity_only_manifest.jsonl'),'split_seed':5502038,'split_manifest_sha256':sha(o/'d3_split_manifest.json'),'identity_component_sha256':dig(m['identity_components']),'label_blind_audit_sha256':sha(r/'reports/m5_4b3a2_split_summary.csv'),'split_builder_code_sha256':sha(r/'scripts/m5_4b3a2_build_splits.py'),'P1_groups':600,'P2_regimes':6,'P3_membership':[740,600]};body['fingerprint']=dig(body);(o/'d3_split_lock.json').write_text(json.dumps(body,sort_keys=True,indent=2)+'\n');return body
def verify_pre():
 r=root();o=r/'artifacts/m5_4b3a2';lock=json.loads((o/'d3_pre_abc_lock.json').read_text());b=dict(lock);fp=b.pop('fingerprint');assert fp==dig(b);assert b['formal_manifest_sha256']==sha(o/'d3_formal_manifest.jsonl');assert b['formal_group_count']==600 and b['formal_candidate_count']==2400 and b['formal_abc_label_count']==0;return fp
def verify_split():
 r=root();o=r/'artifacts/m5_4b3a2';lock=json.loads((o/'d3_split_lock.json').read_text());b=dict(lock);fp=b.pop('fingerprint');assert fp==dig(b);assert b['formal_manifest_sha256']==sha(o/'d3_formal_manifest.jsonl');m=json.loads((o/'d3_split_manifest.json').read_text());p1=m['P1_d3_source_identity_held_out'];assert len(p1)==5 and sorted(len(x['test_groups']) for x in p1.values())==[120]*5;assert len(set().union(*(set(x['test_groups']) for x in p1.values())))==600;assert all(len(x['test_groups'])==100 for x in m['P2_d3_regime_held_out'].values());assert [len(m['P3_historical_to_d3']['train_groups']),len(m['P3_historical_to_d3']['test_groups'])]==[740,600];return fp
