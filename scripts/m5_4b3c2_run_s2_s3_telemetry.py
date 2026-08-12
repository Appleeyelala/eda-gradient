#!/usr/bin/env python3
import argparse,csv,json,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from m5_4b3b1_common import sha,norm_blif_hash
def one(r,g,c):
 o=r/'artifacts/m5_4b3c2';s2=o/'s2'/(c['candidate_id']+'.blif');s3=o/'s3'/(c['candidate_id']+'.blif');s2.parent.mkdir(parents=True,exist_ok=True);s3.parent.mkdir(parents=True,exist_ok=True);t=time.time();subprocess.run(['/home/share/process/abc/abc','-c',f'read_verilog {r/c["netlist_path"]}; print_stats; write_blif {s2}; strash; print_stats; write_blif {s3}'],capture_output=True,text=True,check=True);return {**{k:c[k] for k in ('dataset_id','candidate_id','assignment_id','candidate_topology_hash','parser_topology_hash','netlist_sha256')},'group_id':g['group_id'],'family':g['family'],'regime':g['regime'],'txr_cell':g['txr_cell'],'s2_blif_sha256':sha(s2),'s2_structure_hash':norm_blif_hash(s2),'s3_blif_sha256':sha(s3),'s3_structure_hash':norm_blif_hash(s3),'telemetry_status':'completed','runtime_seconds':time.time()-t,'slurm_job_id':os.getenv('SLURM_JOB_ID','unknown'),'ABC_internal_mechanism_diagnostic_only':True,'eligible_as_frontend_predictor_feature':False}
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3c2';gs=[json.loads(x) for x in (o/'d4_formal_manifest.jsonl').read_text().splitlines()];rows=[]
 with ThreadPoolExecutor(max_workers=16) as ex:
  fs=[ex.submit(one,r,g,c) for g in gs for c in g['candidates']]
  for f in as_completed(fs):rows.append(f.result())
 with (o/'d4_stage_telemetry.csv').open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
 print(json.dumps({'telemetry_rows':len(rows)}))
if __name__=='__main__':main()
