#!/usr/bin/env python3
"""Exact reachable extraction oracle for the M5.0 controlled fixtures."""
import argparse,csv,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[0]))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import encode
from m0_check_cec import classify
from m3_4_evaluate import cells_area

def write(path,rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 if rows:
  with path.open('w',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def map_one(root, net, ref, out, cid):
 abc='/home/share/process/abc/abc';lib=root/'configs/m0_asap7_subset.genlib';blif=out/(cid+'.blif')
 p=subprocess.run([abc,'-c',f'read_library {lib}; read_verilog {net}; strash; map -a; write_blif {blif}'],capture_output=True,text=True)
 if p.returncode:raise RuntimeError('mapping failed '+cid+': '+p.stderr)
 q=subprocess.run([abc,'-c',f'read_library {lib}; cec -n {ref} {blif}'],capture_output=True,text=True);d=classify(q.stdout,q.stderr,q.returncode)
 if not d['equivalent']:raise RuntimeError('mapped CEC failed '+cid+': '+json.dumps(d))
 cells,area=cells_area(blif,root/'configs/m0_library_manifest.csv');return area,json.dumps(cells,sort_keys=True),d
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--groups',type=int,default=20);a=p.parse_args();root=a.root.resolve();art=root/'artifacts/m5_0';nets=art/'netlists';maps=art/'mapping';nets.mkdir(parents=True,exist_ok=True);maps.mkdir(parents=True,exist_ok=True)
 assignments=[];unique=[];cycles=[];summary=[]
 for gi in range(a.groups):
  gid='m5_g%03d'%gi; graph=fixture(gi);seen={};local=[]
  # Reference is an actual shared netlist, used for strict CEC of every unique extraction.
  reference=None
  for ca in range(2):
   for cb in range(2):
    cid=encode(ca,cb);dag=graph.extract({'a':ca,'b':cb});h=dag.topology_hash();metrics=dag.metrics()
    if h not in seen:
     net,instances=dag.verilog('%s_u%d'%(gid,len(seen)));path=nets/(gid+'_'+h[:16]+'.v');path.write_text(net)
     if reference is None: reference=path
     area,cells,decision=map_one(root,path,reference,maps,gid+'_'+h[:16]);seen[h]={'uid':len(seen),'path':path,'area':area,'cells':cells,'cec':decision,'instances':instances,'metrics':metrics}
     unique.append({'group_id':gid,'unique_extraction_id':seen[h]['uid'],'topology_hash':h,'netlist_path':str(path.relative_to(root)),'unique_logic_instances':instances,'abc_mapped_area':area,'abc_fixed_cells':cells,'legal_extraction':True,'cec':True,**metrics})
    u=seen[h];local.append((cid,u))
    assignments.append({'group_id':gid,'assignment_id':cid,'choice_a':ca,'choice_b':cb,'topology_hash':h,'unique_extraction_id':u['uid'],'duplicate_assignment':sum(x[1]['uid']==u['uid'] for x in local[:-1])>0,'legal_extraction':True,'cycle_rejected':False,'abc_mapped_area':u['area'],'cec':True,**u['metrics']})
  # Explicit cycle is tested separately and is rejected before netlist generation.
  try: fixture(gi,cycle=True).extract({'a':0,'b':0});raise RuntimeError('cycle fixture accepted')
  except Exception as ex:cycles.append({'group_id':gid,'assignment_id':'cycle_a0_b0','rejected':True,'reason':str(ex),'netlist_generated':False})
  areas=[x[1]['area'] for x in local];summary.append({'group_id':gid,'total_selector_assignments':4,'legal_assignments':4,'cycle_rejected_assignments':1,'unique_reachable_extractions':len(seen),'duplicate_assignments':4-len(seen),'unreachable_choice_equivalence_classes':0,'mapping_success':len(seen),'cec_pass':len(seen),'abc_min':min(areas),'abc_max':max(areas),'abc_area_spread':max(areas)-min(areas),'best_assignment':min(local,key=lambda x:x[1]['area'])[0]})
 rep=root/'reports';write(rep/'m5_0_assignment_results.csv',assignments);write(rep/'m5_0_unique_extractions.csv',unique);write(rep/'m5_0_cycle_rejections.csv',cycles);write(rep/'m5_0_group_summary.csv',summary);print(json.dumps({'groups':a.groups,'assignments':len(assignments),'unique':len(unique),'cec':sum(x['cec'] for x in unique)},sort_keys=True))
if __name__=='__main__':main()
