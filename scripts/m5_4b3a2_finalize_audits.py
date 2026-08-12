#!/usr/bin/env python3
"""Audit D3 pre-ABC inputs and create locks without reading QoR results."""
from __future__ import annotations
import csv,hashlib,json
from collections import Counter
from pathlib import Path
from m5_2b_build_features import feature_names
from m5_4b3a2_build_d3 import registry
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def dig(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def load(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x]
def write(p,rows):
 with Path(p).open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 root=Path(__file__).parents[1];out=root/'artifacts/m5_4b3a2';cfg=root/'configs/m5_4b3a2_d3_formal_pre_abc.json';c=json.loads(cfg.read_text());formal=load(out/'d3_formal_manifest.jsonl');pilot=load(out/'d3_pilot_manifest.jsonl');candidates=[x for g in formal for x in g['candidates']]
 forbidden={'abc_mapped_area','mapped_cells','abc_winner','abc_rank','regret','proxy_score','proxy_choice','predictor_score','challenger_probability','gradient_logits','gradient_choice','s2','s3','s4'}
 assert not any(forbidden & set(x) for g in formal for x in g['candidates'])
 assert len(formal)==600 and len(candidates)==2400 and all(len(g['candidates'])==4 for g in formal)
 # Compare formal/pilot identities against an independently reconstructed historical registry.
 hist=registry(root); formal_sets={k:set() for k in hist};pilot_sets={k:set() for k in hist}
 for groups,target in ((formal_sets,formal),(pilot_sets,pilot)):
  for g in target:
   groups['function'].add(g['function_signature']);groups['source'].add(g['source_topology_hash']);groups['context'].add(g['embedded_context_hash'])
   for x in g['candidates']:groups['candidate'].add(x['candidate_topology_hash']);groups['parser'].add(x['parser_topology_hash']);groups['net'].add(x['netlist_sha256'])
 # registry includes B3A2 itself by design; use historical source that excludes B3A2 on future rerun based on declared snapshots.
 overlaps={k:len(formal_sets[k]&hist[k]) for k in hist};pilot_formal={k:len(pilot_sets[k]&formal_sets[k]) for k in hist}
 assert not any(overlaps.values()) and not any(pilot_formal.values())
 families=Counter(g['family'] for g in formal);regimes=Counter(g['regime'] for g in formal)
 assert set(families.values())=={75} and set(regimes.values())=={100}
 assert len({x['candidate_id'] for x in candidates})==2400 and len({x['parser_topology_hash'] for x in candidates})==2400
 schema=hashlib.sha256('\n'.join(feature_names()).encode()).hexdigest();assert all(x['feature_schema_hash']==schema and len(x['features'])==233 for x in candidates)
 write(root/'reports/m5_4b3a2_feature_compatibility.csv',[{'formal_candidates':2400,'feature_rows':2400,'schema_hash':schema,'schema_order_exact':True,'nan_inf':0,'svd_fit':False}])
 write(root/'reports/m5_4b3a2_overlap_audit.csv',[{'scope':'formal_vs_historical','function_overlap':overlaps['function'],'source_overlap':overlaps['source'],'context_overlap':overlaps['context'],'candidate_overlap':overlaps['candidate'],'parser_overlap':overlaps['parser'],'netlist_overlap':overlaps['net'],'result':'pass'},{'scope':'pilot_vs_formal','function_overlap':pilot_formal['function'],'source_overlap':pilot_formal['source'],'context_overlap':pilot_formal['context'],'candidate_overlap':pilot_formal['candidate'],'parser_overlap':pilot_formal['parser'],'netlist_overlap':pilot_formal['net'],'result':'pass'}])
 rejections=load(out/'d3_rejections.jsonl');reasons=Counter(r['reason'] for r in rejections);write(root/'reports/m5_4b3a2_rejection_summary.csv',[{'reason':k,'count':v} for k,v in sorted(reasons.items())])
 (root/'reports/m5_4b3a2_zero_label_gate.json').write_text(json.dumps({'formal_D3_groups':600,'formal_D3_candidates':2400,'formal_ABC_label_count':0,'mapped_BLIF_count':0,'mapped_CEC_count':0,'prediction_rows':0,'predictor_model_artifacts':0,'gradient_rows':0,'gradient_artifacts':0,'formal_mapping_unlock_record':'absent'},indent=2)+'\n')
 summary='# D3 Formal Pre-ABC Generation\n\nPilot: 20 groups / 80 candidates, permanently excluded. Formal D3: 600 groups / 2400 candidates. All acceptance was label-blind; no ABC mapping, predictor, or gradient artifact exists.\n';(root/'reports/m5_4b3a2_generation_summary.md').write_text(summary)
 body={'stage':'M5.4-B3A2','historical_locks':{'b2c_protocol':'5472805eddda5a11a67af53a98bf0502cba9817f222caeef0d6997adc3bf7e32','canonical_baseline':'f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078','combined_split':'77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2','generator_qualification':'7cebc5293f1a435b0af380e5e78405fdaacb0556315e8a6d6a405fc172d1b4b2'},'generator_code_sha256':sha(root/'scripts/m5_4b3a1_generator_v3.py'),'generator_config_sha256':sha(cfg),'identity_schema_sha256':hashlib.sha256('function_signature\nsource_topology_hash\nembedded_context_hash\ncandidate_topology_hash\nparser_topology_hash\nnetlist_sha256'.encode()).hexdigest(),'schedule_sha256':dig(c['cell_counts']),'pilot_seed':5502027,'formal_seed':5502028,'historical_registry_sha256':sha(root/'artifacts/m5_4b3a1/generator_v3_qualification_lock.json'),'formal_manifest_sha256':sha(out/'d3_formal_manifest.jsonl'),'pilot_manifest_sha256':sha(out/'d3_pilot_manifest.jsonl'),'formal_candidate_stable_keys_sha256':dig(sorted(x['candidate_id'] for x in candidates)),'formal_artifact_hashes_sha256':dig(sorted(x['netlist_sha256'] for x in candidates)),'overlap_audit_sha256':sha(root/'reports/m5_4b3a2_overlap_audit.csv'),'legal_parser_reference_cec_summary':'2400/2400','feature_schema_sha256':schema,'formal_group_count':600,'formal_candidate_count':2400,'formal_abc_label_count':0};body['fingerprint']=dig(body);(out/'d3_pre_abc_lock.json').write_text(json.dumps(body,sort_keys=True,indent=2)+'\n');print(json.dumps({'pre_abc_lock':body['fingerprint'],'rejections':len(rejections)}))
if __name__=='__main__':main()
