import subprocess,sys,json,csv
from pathlib import Path
ROOT=Path(__file__).parents[2]
def test_fixtures_and_qualification_shape():
 assert subprocess.run([sys.executable,'scripts/m5_4b3c1_verify_mechanism_fixtures.py','--root',str(ROOT)],cwd=ROOT).returncode==0
 g=[json.loads(x) for x in open(ROOT/'artifacts/m5_4b3c1/qualification_manifest.jsonl')];assert len(g)==120 and sum(len(x['candidates']) for x in g)==480
 assert all(x['status']=='generator_v4_mechanism_qualification_only' and not x['eligible_for_formal_D4'] for x in g)
def test_s3_survival_and_zero_qor_gate():
 s=list(csv.DictReader(open(ROOT/'reports/m5_4b3c1_s3_survival_by_group.csv')));assert len(s)==120 and sum(x['s3_surviving']=='True' for x in s)>=60
 z=json.load(open(ROOT/'reports/m5_4b3c1_zero_qor_label_gate.json'));assert all(v==0 for v in z.values())
def test_lock():
 assert subprocess.run([sys.executable,'scripts/m5_4b3c1_verify_generator_qualification.py','--root',str(ROOT)],cwd=ROOT).returncode==0
