#!/usr/bin/env python3
import argparse,csv,hashlib,json,re,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from m0_check_cec import classify
from m3_4_evaluate import cells_area
def dig(x):return hashlib.sha256(x.encode()).hexdigest()
def stat(text):
 m=re.findall(r'(?:and|edge|lev|i/o)\s*=\s*\d+',text,re.I);return ';'.join(m) or 'unavailable'
def write(p,r):
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();out=root/'artifacts/m5_0a';lock=json.loads((out/'benchmark_lock.json').read_text());cfg=json.loads((root/'configs/m5_0a_mapping_sensitivity.json').read_text());abc=cfg['abc']['binary'];lib=root/cfg['abc']['library'];maps=out/'mapping';maps.mkdir(exist_ok=True);stage=[];assign=[]
 groups=[json.loads(x) for x in (out/'benchmark_manifest.jsonl').read_text().splitlines()]
 for g in groups:
  ref=root/g['candidates'][0]['netlist_path'];seen={}
  for c in g['candidates']:
   h=c['topology_hash'];
   if h not in seen:
    blif=maps/(g['group_id']+'_'+h[:12]+'.blif');cmd=f'read_library {root/lib}; read_verilog {root/c["netlist_path"]}; print_stats; strash; print_stats; map -a; print_stats; write_blif {blif}'
    q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True); 
    if q.returncode:raise RuntimeError(q.stderr)
    z=subprocess.run([abc,'-c',f'read_library {root/lib}; cec -n {ref} {blif}'],capture_output=True,text=True);ok=classify(z.stdout,z.stderr,z.returncode)['equivalent'];
    if not ok:raise RuntimeError('mapped CEC')
    snapshots=[line.strip() for line in q.stdout.splitlines() if 'i/o =' in line]
    s2=stat(snapshots[0] if len(snapshots)>0 else q.stdout);s3=stat(snapshots[1] if len(snapshots)>1 else q.stdout);s4=stat(snapshots[2] if len(snapshots)>2 else q.stdout);cells,area=cells_area(blif,root/'configs/m0_library_manifest.csv');seen[h]=(s2,s3,s4,area,json.dumps(cells,sort_keys=True))
   s2,s3,s4,area,cells=seen[h];stage.append({'group_id':g['group_id'],'assignment_id':c['assignment_id'],'topology_hash_s0':h,'netlist_sha256_s1':c['netlist_sha256'],'s2_stats':s2,'s2_digest':dig(s2),'s3_stats':s3,'s3_digest':dig(s3),'s4_stats':s4,'mapped_area':area,'mapped_cells':cells,'cec':True,**{k:c[k] for k in ('unique_dag_node_count','tree_unfolded_node_count','shared_node_count','reconvergence_count','logic_depth')}});assign.append({**c,'abc_mapped_area':area})
 rep=root/'reports';write(rep/'m5_0a_stage_metrics.csv',stage);write(rep/'m5_0a_assignment_results.csv',assign);print(json.dumps({'rows':len(stage),'mapping':len(seen)}))
if __name__=='__main__':main()
