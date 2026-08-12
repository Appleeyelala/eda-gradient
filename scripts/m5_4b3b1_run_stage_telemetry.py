#!/usr/bin/env python3
from __future__ import annotations
import argparse,csv,json,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
from m3_4_evaluate import cells_area
from m5_4b3b_common import *
from m5_4b3b1_common import sha,norm_blif_hash,verilog_stats
def stats(raw):
 line=next((x.strip() for x in raw.splitlines() if 'i/o =' in x),'')
 import re;m=re.search(r'i/o =\s*(\d+)\s*/\s*(\d+).*?nd =\s*(\d+)',line)
 return {'raw':line,'pi':int(m.group(1)) if m else '', 'po':int(m.group(2)) if m else '', 'nodes':int(m.group(3)) if m else ''}
def one(root,cfg,row,job):
 out=root/'artifacts/m5_4b3b1'; paths={s:out/s/(row['candidate_id']+'.blif') for s in ('s2','s3','s4')};[x.parent.mkdir(parents=True,exist_ok=True) for x in paths.values()];started=time.time();base={f:row[f] for f in KEY_FIELDS};base.update({'family':row['family'],'regime':row['regime'],**verilog_stats(root/row['netlist_path']),'ABC_hash':sha(cfg['abc_executable']),'library_hash':sha(root/cfg['technology_library']),'telemetry_flow_hash':digest(cfg['flow']),'runtime_seconds':'','slurm_job_id':job,'telemetry_status':'completed','failure_category':''})
 cmd=f"read_library {root/cfg['technology_library']}; read_verilog {root/row['netlist_path']}; print_stats; write_blif {paths['s2']}; strash; print_stats; write_blif {paths['s3']}; map -a; print_stats; write_blif {paths['s4']}"
 try:
  p=subprocess.run([cfg['abc_executable'],'-c',cmd,capture_output=True,text=True,timeout=cfg['timeout_seconds']);
  if p.returncode or not all(x.exists() for x in paths.values()):raise RuntimeError('abc flow')
  lines=[x for x in p.stdout.splitlines() if 'i/o =' in x]
  for index,stage in enumerate(('s2','s3','s4')):
   z=stats(lines[index] if index<len(lines) else '');base.update({f'{stage}_print_stats_raw':z['raw'],f'{stage}_pi_count':z['pi'],f'{stage}_po_count':z['po'],f'{stage}_node_count':z['nodes'],f'{stage}_blif_sha256':sha(paths[stage]),f'{stage}_structure_hash':norm_blif_hash(paths[stage])})
  cells,area=cells_area(paths['s4'],root/cfg['library_manifest']);base.update({'s4_area':format(area,'.12g'),'s4_mapped_cells':json.dumps(cells,sort_keys=True),'s4_mapped_cec':True})
 except Exception as e:base.update({'telemetry_status':'failed','failure_category':str(e)})
 base['runtime_seconds']=format(time.time()-started,'.6f');return base
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--telemetry-code-freeze-commit',required=True);a=p.parse_args();r=a.root.resolve();cfg=json.load(open(r/'configs/m5_4b3b1_d3_stage_telemetry.json'));head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=r,text=True).strip();
 if a.telemetry_code_freeze_commit!=head:raise SystemExit('telemetry refused: code freeze commit mismatch')
 subprocess.run(['python','scripts/m5_4b3b1_verify_inputs.py','--root',str(r)],cwd=r,check=True);out=r/'artifacts/m5_4b3b1';
 if (out/'stage_telemetry.csv').exists():raise SystemExit('telemetry refused: completed telemetry exists')
 groups,candidates=flatten_formal(r);rows=[]
 with ThreadPoolExecutor(max_workers=cfg['workers']) as ex:
  fs=[ex.submit(one,r,cfg,x,os.environ.get('SLURM_JOB_ID','unknown')) for x in candidates]
  for f in as_completed(fs):
   row=f.result();rows.append(row);(out/'stage_status.jsonl').parent.mkdir(parents=True,exist_ok=True)
   with (out/'stage_status.jsonl').open('a') as h:h.write(json.dumps(row,sort_keys=True)+'\n')
 if len(rows)!=2400 or not all(x['telemetry_status']=='completed' for x in rows):raise SystemExit('telemetry incomplete')
 write_csv(out/'stage_telemetry.csv',sorted(rows,key=key));print(json.dumps({'rows':len(rows),'completed':sum(x['telemetry_status']=='completed' for x in rows)}))
if __name__=='__main__':main()
