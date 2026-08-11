import json
from pathlib import Path
ROOT=Path(__file__).parents[2]
def test_identity_manifest_has_no_qor_fields():
 rows=[json.loads(x) for x in (ROOT/'artifacts/m5_4b1a/identity_only_manifest.jsonl').read_text().splitlines()]
 assert len(rows)==2960
 assert not any(any(s in k for s in ('area','mapped','winner','regret','proxy','predictor','gradient','s2','s3')) for r in rows for k in r)
def test_p1_p2_p3_frozen_membership():
 m=json.loads((ROOT/'artifacts/m5_4b1a/combined_split_manifest.json').read_text())
 assert sum(len(x['test_groups']) for x in m['P1_source_held_out'].values())==740
 assert len(m['P3_dataset_source_held_out']['P3-A']['test_groups'])==200
 assert len(m['P3_dataset_source_held_out']['P3-B']['test_groups'])==500
