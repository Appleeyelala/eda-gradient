#!/usr/bin/env python3
import argparse,csv,json,subprocess,re,hashlib
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m5_0b_topology_bridge.json').read_text());out=root/'artifacts/m5_0b';maps=out/'mapping';maps.mkdir(exist_ok=True);rows=[]
 for g in [json.loads(x) for x in (out/'benchmark_manifest.jsonl').read_text().splitlines()]:
  ref=root/g['candidates'][0]['netlist_path']
  for c in g['candidates']:
   b=maps/(g['group_id']+'_'+str(c['assignment_id'])+'.blif');q=subprocess.run([cfg['abc']['binary'],'-c',f'read_library {root/cfg["abc"]["library"]}; read_verilog {root/c["netlist_path"]}; print_stats; strash; print_stats; map -a; print_stats; write_blif {b}'],capture_output=True,text=True);z=subprocess.run([cfg['abc']['binary'],'-c',f'read_library {root/cfg["abc"]["library"]}; cec -n {ref} {b}'],capture_output=True,text=True);ok=classify(z.stdout,z.stderr,z.returncode)['equivalent'];
   if q.returncode or not ok:raise RuntimeError('map/cec '+g['group_id'])
   ss=[x.strip() for x in q.stdout.splitlines() if 'i/o =' in x];cells,area=cells_area(b,root/'configs/m0_library_manifest.csv');rows.append({**c,'group_id':g['group_id'],'s2_stats':ss[0],'s3_stats':ss[1],'s3_hash':hashlib.sha256(ss[1].encode()).hexdigest(),'s4_stats':ss[2],'abc_mapped_area':area,'mapped_cells':json.dumps(cells,sort_keys=True),'cec':True})
 rep=root/'reports';
 with (rep/'m5_0b_stage_metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(json.dumps({'mapped':len(rows)}))
if __name__=='__main__':main()
