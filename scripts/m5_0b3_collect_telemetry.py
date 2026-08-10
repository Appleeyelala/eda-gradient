#!/usr/bin/env python3
import argparse,csv,hashlib,json,subprocess
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_0b3_telemetry';o.mkdir(exist_ok=True);b2={x['group_id']+'_'+str(x['assignment_id']):x for x in csv.DictReader((r/'reports/m5_0b2_stage_metrics.csv').open())};manifest=[json.loads(x) for x in (r/'artifacts/m5_0b_v2/benchmark_manifest.jsonl').read_text().splitlines()];abc='/home/share/process/abc/abc';lib=r/'configs/m0_asap7_subset.genlib';rows=[]
 for g in manifest:
  ref=r/g['candidates'][0]['netlist_path']
  for c in g['candidates']:
   key=g['group_id']+'_'+str(c['assignment_id']);d=o/key;d.mkdir(exist_ok=True);s2=d/'s2.blif';s3=d/'s3.blif';s4=d/'mapped.blif';cmd=f'read_library {lib}; read_verilog {r/c["netlist_path"]}; print_stats; write_blif {s2}; strash; print_stats; write_blif {s3}; map -a; print_stats; write_blif {s4}'
   q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True);z=subprocess.run([abc,'-c',f'read_library {lib}; cec -n {ref} {s4}'],capture_output=True,text=True);ok=classify(z.stdout,z.stderr,z.returncode)['equivalent']
   if q.returncode or not ok:raise RuntimeError('telemetry failed '+key)
   ss=[x.strip() for x in q.stdout.splitlines() if 'i/o =' in x];cells,area=cells_area(s4,r/'configs/m0_library_manifest.csv');old=b2[key]
   rows.append({**c,'group_id':g['group_id'],'s2_stats':ss[0] if len(ss)>0 else 'unavailable','s2_raw_snapshot_hash':sha(s2),'s2_normalized_structure_hash':sha(s2),'s3_stats':ss[1] if len(ss)>1 else 'unavailable','s3_raw_snapshot_hash':sha(s3),'s3_normalized_structure_hash':sha(s3),'s4_stats':ss[2] if len(ss)>2 else 'unavailable','b3_area':area,'b2_area':old['abc_mapped_area'],'area_equal':area==float(old['abc_mapped_area']),'mapped_cec':ok,'mapped_cells_equal':json.dumps(cells,sort_keys=True)==old['mapped_cells']})
 rep=r/'reports';
 with (rep/'m5_0b3_stage_metrics.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 with (rep/'m5_0b3_b2_equivalence.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=['group_id','assignment_id','area_equal','mapped_cells_equal','mapped_cec']);w.writeheader();[w.writerow({k:x[k] for k in ['group_id','assignment_id','area_equal','mapped_cells_equal','mapped_cec']}) for x in rows]
 print(json.dumps({'rows':len(rows),'equal':sum(x['area_equal'] and x['mapped_cells_equal'] for x in rows)}))
if __name__=='__main__':main()
