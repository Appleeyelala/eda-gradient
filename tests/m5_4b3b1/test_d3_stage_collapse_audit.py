import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from m5_4b3b1_common import norm_blif_hash
def test_inputs_and_fail_closed_telemetry():
 assert subprocess.run([sys.executable,'scripts/m5_4b3b1_verify_inputs.py','--root',str(ROOT)],cwd=ROOT).returncode==0
 assert subprocess.run([sys.executable,'scripts/m5_4b3b1_run_stage_telemetry.py','--root',str(ROOT),'--telemetry-code-freeze-commit','wrong'],cwd=ROOT).returncode!=0
def test_blif_structure_hash_name_insensitive_and_graph_sensitive(tmp_path):
 a=tmp_path/'a.blif';b=tmp_path/'b.blif';c=tmp_path/'c.blif'
 a.write_text('.model a\n.inputs x y\n.outputs z\n.names x y n\n11 1\n.names n z\n1 1\n.end\n')
 b.write_text('.model b\n.inputs x y\n.outputs z\n.names x y q\n11 1\n.names q z\n1 1\n.end\n')
 c.write_text('.model c\n.inputs x y\n.outputs z\n.names x y q\n01 1\n10 1\n.names q z\n1 1\n.end\n')
 assert norm_blif_hash(a)==norm_blif_hash(b) and norm_blif_hash(a)!=norm_blif_hash(c)

def test_telemetry_lock_and_stage_results():
 result=subprocess.run([sys.executable,'scripts/m5_4b3b1_verify_telemetry.py','--root',str(ROOT)],cwd=ROOT)
 assert result.returncode==0
 result=subprocess.run([sys.executable,'scripts/m5_4b3b1_verify_telemetry_lock.py','--root',str(ROOT)],cwd=ROOT)
 assert result.returncode==0
 import csv
 stages=list(csv.DictReader(open(ROOT/'reports/m5_4b3b1_stage_transition_summary.csv')))
 assert [(x['stage'],x['sensitive_groups']) for x in stages]==[('S0','600'),('S1','600'),('S2','600'),('S3','0'),('S4','0')]
