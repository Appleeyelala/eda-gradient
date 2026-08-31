import json
from pathlib import Path
ROOT=Path(__file__).parents[2]
def test_frozen_split_primary_configuration():
 c=json.loads((ROOT/'configs/m5_4b2_predictor_targets.json').read_text());assert c['primary']=='B_proxy_residual_wl';assert c['bootstrap']['seed']==2026052
def test_split_lock_available():
 l=json.loads((ROOT/'artifacts/m5_4b1a/combined_split_lock.json').read_text());assert l['groups']==740 and l['candidates']==2960
