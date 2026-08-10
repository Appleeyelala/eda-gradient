#!/usr/bin/env python3
import argparse,csv,hashlib,json,subprocess,time
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_0b_v2';m=[json.loads(x) for x in (o/'benchmark_manifest.jsonl').read_text().splitlines()];out=o/'formal_mapping';out.mkdir(exist_ok=True);abc='/home/share/process/abc/abc';lib=r/'configs/m0_asap7_subset.genlib';rows=[];status=[]
 for g in m:
  ref=r/g['candidates'][0]['netlist_path']
  for c in g['candidates']:
   t=time.time();b=out/(g['group_id']+'_'+str(c['assignment_id'])+'.blif');cmd=f'read_library {lib}; read_verilog {r/c["netlist_path"]}; strash; map -a; write_blif {b}'
   q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True);z=subprocess.run([abc,'-c',f'read_library {lib}; cec -n {ref} {b}'],capture_output=True,text=True) if q.returncode==0 else None;cec=bool(z and classify(z.stdout,z.stderr,z.returncode)['equivalent'])
   if q.returncode or not cec:raise RuntimeError('mapping/CEC failed '+g['group_id']+' '+str(c['assignment_id']))
   cells,area=cells_area(b,r/'configs/m0_library_manifest.csv');rows.append({**c,'group_id':g['group_id'],'abc_mapped_area':area,'mapped_cells':json.dumps(cells,sort_keys=True),'mapping_command':cmd,'library_sha256':hashlib.sha256(lib.read_bytes()).hexdigest(),'mapped_cec':cec});status.append({'group_id':g['group_id'],'assignment_id':c['assignment_id'],'status':'completed','mapped_cec':cec,'area':area,'elapsed_seconds':time.time()-t})
 (r/'artifacts/m5_0b_v2/mapping_status.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in status));rep=r/'reports';
 with (rep/'m5_0b2_mapping_status.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(status[0]));w.writeheader();w.writerows(status)
 with (rep/'m5_0b2_stage_metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps({'attempted':160,'completed':len(rows),'mapped_cec':sum(x['mapped_cec'] for x in status)}))
if __name__=='__main__':main()
