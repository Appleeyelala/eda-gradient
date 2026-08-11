#!/usr/bin/env python3
import argparse,csv,hashlib,json,subprocess,time,re,tempfile,os
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def wr(p,z):
 with Path(p).open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(z[0]),lineterminator='\n');w.writeheader();w.writerows(z)
def mapped_cec(abc, library, reference, mapped):
 blocks=re.findall(r'module\s+.*?endmodule',Path(reference).read_text(),flags=re.S)
 if len(blocks)>=2: blocks=[blocks[1],blocks[0]]+blocks[2:]
 view=tempfile.NamedTemporaryFile('w',suffix='.v',delete=False)
 view.write('\n\n'.join(blocks)+'\n');view.close()
 try:
  z=subprocess.run([abc,'-c',f'read_library {library}; cec -n {view.name} {mapped}'],capture_output=True,text=True)
  return classify(z.stdout,z.stderr,z.returncode)['equivalent']
 finally:
  try:os.unlink(view.name)
  except OSError:pass
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b1';lock=json.loads((o/'d2_preabc_lock.json').read_text());split=json.loads((o/'d2_split_lock.json').read_text());assert lock['groups']==500 and lock['candidates']==2000 and split['fingerprint'];gs=[json.loads(x) for x in (o/'d2_manifest.jsonl').read_text().splitlines()];abc='/home/share/process/abc/abc';lib=r/'configs/m0_asap7_subset.genlib';d=o/'mapped_blif';d.mkdir(exist_ok=True);rows=[];st=[]
 for g in gs:
  ref=r/g['candidates'][0]['netlist_path']
  for c in g['candidates']:
   t=time.time();b=d/(c['candidate_id']+'.blif');cmd=f'read_library {lib}; read_verilog {r/c["netlist_path"]}; strash; map -a; write_blif {b}';q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True);ok=q.returncode==0 and b.exists();mc=False
   if ok:
    mc=mapped_cec(abc,lib,ref,b);ok=mc
   if not ok:raise SystemExit('mapping/CEC failure '+c['candidate_id'])
   cells,area=cells_area(b,r/'configs/m0_library_manifest.csv');row={'group_id':g['group_id'],'candidate_id':c['candidate_id'],'assignment_id':c['assignment_id'],'family':g['family'],'regime':g['regime'],'topology_hash':c['topology_hash'],'netlist_sha256':c['netlist_sha256'],'abc_mapped_area':area,'mapped_cells':json.dumps(cells,sort_keys=True),'candidate_reference_cec':True,'mapped_cec':True,'mapping_status':'completed','mapping_command':cmd,'library_sha256':sha(lib),'runtime_seconds':time.time()-t,'blif_sha256':sha(b)};rows.append(row);st.append({k:row[k] for k in ('group_id','candidate_id','assignment_id','mapping_status','mapped_cec','abc_mapped_area','runtime_seconds')})
 mapping=o/'d2_mapping.jsonl';mapping.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows));wr(r/'reports/m5_4b1_mapping_status.csv',st);gt={'groups':500,'candidates':2000,'manifest_sha256':sha(o/'d2_manifest.jsonl'),'mapping_sha256':sha(mapping),'mapped_cec_count':sum(x['mapped_cec'] for x in rows),'library_sha256':sha(lib),'flow':'read_library; read_verilog; strash; map -a'};gt['fingerprint']=hashlib.sha256(json.dumps(gt,sort_keys=True,separators=(',',':')).encode()).hexdigest();(o/'d2_ground_truth_lock.json').write_text(json.dumps(gt,sort_keys=True,indent=2)+'\n');print(json.dumps({'mapped':len(rows),'cec':sum(x['mapped_cec'] for x in rows),'fingerprint':gt['fingerprint']}))
if __name__=='__main__':main()
