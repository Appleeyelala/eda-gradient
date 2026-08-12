import json, subprocess, sys
from pathlib import Path
ROOT=Path(__file__).parents[2]
def test_pre_unlock_and_default_refusal():
 assert subprocess.run([sys.executable,'scripts/m5_4b3b_verify_pre_unlock.py','--root',str(ROOT)],cwd=ROOT).returncode==0
 result=subprocess.run([sys.executable,'scripts/m5_4b3b_map_d3.py','--root',str(ROOT)],cwd=ROOT,capture_output=True,text=True)
 assert result.returncode != 0 and 'refused' in result.stderr
def test_config_is_frozen_one_shot_shape():
 c=json.loads((ROOT/'configs/m5_4b3b_d3_ground_truth_mapping.json').read_text())
 assert c['flow']==['read_library','read_verilog','strash','map -a','write_blif'] and c['retry_policy']=='no_retry_no_best_of' and len(c['stable_key_fields'])==10
def test_formal_manifest_remains_zero_label():
 rows=[json.loads(x) for x in (ROOT/'artifacts/m5_4b3a2/d3_formal_manifest.jsonl').read_text().splitlines()]
 assert len(rows)==600 and sum(len(x['candidates']) for x in rows)==2400
 assert not any('abc_mapped_area' in candidate for group in rows for candidate in group['candidates'])
