#!/usr/bin/env python3
import argparse,json,subprocess,time
from pathlib import Path
from m0_check_cec import classify
from m2_common import load_areas, blif_cells_and_area
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--groups',type=Path,required=True);ap.add_argument('--training',type=Path,required=True);ap.add_argument('--abc',required=True);ap.add_argument('--library',type=Path,required=True);ap.add_argument('--manifest',type=Path);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--logs',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();groups=json.load(a.groups.open());rows=json.load((a.training/'all_results.json').open());areas=load_areas(a.manifest or root/'configs/m0_library_manifest.csv');out=[]
 for r in rows:
  c=next(x for g in groups if g['group_id']==r['group_id'] for x in g['candidates'] if x['topology_id']==r['selected_topology']);d=a.output/r['group_id']/f"seed_{r['seed']}";d.mkdir(parents=True,exist_ok=True);log=a.logs/r['group_id'];log.mkdir(parents=True,exist_ok=True);inp=root/c['m1_netlist_path'];net=d/'mapped.v';blif=d/'mapped.blif';original=root/c['verification_aig_path'];cmd=f'read_library {a.library}; read_verilog {inp}; strash; map -a; write_verilog {net}; write_blif {blif}'
  t=time.monotonic();p=subprocess.run([a.abc,'-c',cmd],text=True,capture_output=True);(log/f"seed_{r['seed']}_map.stdout.log").write_text(p.stdout);(log/f"seed_{r['seed']}_map.stderr.log").write_text(p.stderr);(log/f"seed_{r['seed']}_map.command.txt").write_text(cmd+'\n')
  if p.returncode:raise RuntimeError(f'ABC mapping failed {r["group_id"]} seed {r["seed"]}')
  q=subprocess.run([a.abc,'-c',f'read_library {a.library}; cec -n {original} {blif}'],text=True,capture_output=True);decision=classify(q.stdout,q.stderr,q.returncode);(d/'cec.json').write_text(json.dumps(decision,indent=2,sort_keys=True)+'\n')
  if not decision['equivalent']:raise RuntimeError(f'CEC failed {r["group_id"]} seed {r["seed"]}')
  cells,real_area=blif_cells_and_area(blif,areas);out.append({'group_id':r['group_id'],'seed':r['seed'],'selected_topology':r['selected_topology'],'m1_soft_area':c['m1_soft_area'],'m0_area':c['m0_area'],'m2_abc_fixed_area':c['abc_fixed_area'],'abc_fixed_area':real_area,'mapped_cells':cells,'cec':True,'netlist':str(net.relative_to(root)),'final_entropy':r['final_entropy'],'final_max_probability':r['final_max_probability'],'runtime_seconds':time.monotonic()-t})
 (a.output/'results.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps({'runs':len(out),'cec':sum(x['cec'] for x in out)},sort_keys=True))
if __name__=='__main__':main()
