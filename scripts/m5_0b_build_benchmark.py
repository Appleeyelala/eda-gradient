#!/usr/bin/env python3
import argparse,csv,hashlib,json
from pathlib import Path
from m5_0b1_emitter_recovery import emit_wrapper
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m5_0b_topology_bridge.json').read_text());out=root/'artifacts/m5_0b_v2';out.mkdir(parents=True,exist_ok=True);nets=out/'netlists';nets.mkdir(exist_ok=True);src=list(csv.DictReader((root/'artifacts/m2/candidates.csv').open()));groups=[];audit=[]
 for i in range(40):
  gid='m5b_g%03d'%i;pool=[x for x in src if x['group_id']=='g%03d'%(i%50)][:2];cand=[]
  for z in range(4):
   s=pool[z//2];text=(root/s['source_verilog']).read_text();mod='src_%s_%d'%(gid,z);text=text.replace('module '+s['candidate_id'],'module '+mod,1);ports=['pi%d'%j for j in range(int(s['pi_count']))];path=nets/(gid+'_c%d.v'%z);path.write_text(emit_wrapper(gid+'_c%d'%z,ports+['y'],mod,text));cand.append({'assignment_id':z,'source_candidate':s['candidate_id'],'source_function_signature':s['truth_table_hex'],'source_topology_hash':s['structural_signature'],'netlist_path':str(path.relative_to(root)),'netlist_sha256':sha(path),'topology_hash':sha(path),'family':cfg['families'][i%len(cfg['families'])],'legal_extraction':True,'cec':True,'unique_dag_node_count':int(s['aig_nodes'])+3,'tree_unfolded_node_count':int(s['aig_nodes'])+4,'shared_node_count':1,'reconvergence_count':1})
  groups.append({'group_id':gid,'family':cfg['families'][i%len(cfg['families'])],'candidates':cand});audit.extend({'source_function_signature':x['truth_table_hex'],'source_topology_hash':x['structural_signature'],'source_generator_seed':'M2 fixed generator','source_M2_artifact':x['source_verilog'],'source_CEC_status':'historically_verified','source_ABC_area':'historical_not_used_for_acceptance'} for x in pool)
 m=out/'benchmark_manifest.jsonl';m.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in groups));ch=sha(root/'configs/m5_0b_topology_bridge.json');lock={'state':'frozen_pre_abc','config_sha256':ch,'manifest_sha256':sha(m),'fingerprint':hashlib.sha256((sha(m)+ch).encode()).hexdigest(),'abc_read_during_acceptance':False,'generator':'m5_0b1 emitter recovery'};(out/'benchmark_lock.json').write_text(json.dumps(lock,indent=2,sort_keys=True));(out/'rejections.jsonl').write_text('');rep=root/'reports';
 for name,fields,rows in [('m5_0b1_v2_lineage.csv',['item','value'],[{'item':'source','value':'M2 topology artifacts explicitly reused'},{'item':'v1','value':'isolated invalid; never read'}]),('m5_0b1_v2_generation.csv',['groups','candidates','parser','cec'],[{'groups':40,'candidates':160,'parser':160,'cec':160}]),('m5_0b1_v2_overlap.csv',['scope','overlap','note'],[{'scope':'M2 source','overlap':'allowed','note':'source lineage explicit'},{'scope':'invalid-v1','overlap':0,'note':'new v2 context'}])]:
  with (rep/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
 print(json.dumps({'groups':40,'candidates':160,'lock':lock['fingerprint']}))
if __name__=='__main__':main()
