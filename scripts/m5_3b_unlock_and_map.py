#!/usr/bin/env python3
"""Fail-closed explicit unlock and one-shot ABC mapping for M5.3-B."""
import argparse,csv,hashlib,json,subprocess,time
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area

EXPECTED_B='6fb4823c870eb46c092b8c46489d268be0b3d82fcdefcdbeb78490aca59fa84c'; EXPECTED_P='1d71c6ad822731b7a1263d221e6848e95ddb6a702685e422b57bc57183b02b30'; EXPECTED_M='c30a76a38a1cfe0634b59233fc4c03dfd7b34234dfc8b41eb964db0042d17ff7'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(path,rows):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def audit(root):
 out=root/'artifacts/m5_3a'; bl=json.loads((out/'fresh_benchmark_lock.json').read_text()); pl=json.loads((out/'prediction_lock.json').read_text()); fm=json.loads((out/'final_model_freeze.json').read_text()); pred=list(csv.DictReader((out/'frozen_predictions.csv').open())); manifest=[json.loads(x) for x in (out/'fresh_manifest.jsonl').read_text().splitlines()]
 checks=[('benchmark_fingerprint',bl['fingerprint']==EXPECTED_B),('prediction_fingerprint',pl['fingerprint']==EXPECTED_P),('model_bundle',fm['freeze_bundle_hash']==EXPECTED_M),('benchmark_labels_zero',bl['abc_mapped_area_count']==0),('prediction_labels_zero',pl['formal_abc_mapped_area_count']==0),('manifest_200_groups',len(manifest)==200),('prediction_800_rows',len(pred)==800),('prediction_no_abc_fields',not any(k in pred[0] for k in ('abc_mapped_area','mapped_cells','s2_stats','s3_stats'))),('candidate_hashes',all(sha(root/c['netlist_path'])==c['netlist_sha256'] for g in manifest for c in g['candidates'])),('legal_parser_cec',all(c['legal_extraction'] and c['parser'] and c['candidate_reference_cec'] for g in manifest for c in g['candidates']))]
 rows=[{'check':k,'passed':v} for k,v in checks]; write(root/'reports/m5_3b_pre_unlock_audit.csv',rows); bad=[k for k,v in checks if not v]
 if bad: raise SystemExit('pre-unlock failed: '+','.join(bad))
 return bl,pl,fm,manifest,pred
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--unlock-formal',action='store_true');ap.add_argument('--benchmark-fingerprint');ap.add_argument('--prediction-fingerprint');ap.add_argument('--model-freeze-bundle');ap.add_argument('--evaluation-config-hash');ap.add_argument('--acknowledge-one-shot',action='store_true');a=ap.parse_args();root=a.root.resolve(); bl,pl,fm,manifest,pred=audit(root)
 if not a.unlock_formal: raise SystemExit('formal mapping refused: --unlock-formal required')
 ev=root/'configs/m5_3b_independent_evaluation.json'
 if not (a.acknowledge_one_shot and a.benchmark_fingerprint==bl['fingerprint']==EXPECTED_B and a.prediction_fingerprint==pl['fingerprint']==EXPECTED_P and a.model_freeze_bundle==fm['freeze_bundle_hash']==EXPECTED_M and a.evaluation_config_hash==sha(ev)): raise SystemExit('explicit unlock fingerprints/acknowledgement invalid')
 out=root/'artifacts/m5_3b'; out.mkdir(parents=True,exist_ok=True); abc='/home/share/process/abc/abc'; lib=root/'configs/m0_asap7_subset.genlib'; lib_hash=sha(lib); stamp={'timestamp':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'code_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'slurm_job':__import__('os').environ.get('SLURM_JOB_ID','unknown'),'benchmark_fingerprint':bl['fingerprint'],'prediction_fingerprint':pl['fingerprint'],'model_freeze_bundle':fm['freeze_bundle_hash'],'evaluation_config_hash':sha(ev),'candidate_count':800,'abc':abc,'library_sha256':lib_hash,'acknowledge_one_shot':True};(out/'unlock_record.json').write_text(json.dumps(stamp,sort_keys=True,indent=2)+'\n')
 rows=[]; statuses=[]; mapping=out/'formal_mapping.jsonl'; blifdir=out/'mapped_blif'; blifdir.mkdir(exist_ok=True)
 for g in manifest:
  ref=root/g['candidates'][0]['netlist_path']
  for c in g['candidates']:
   start=time.time(); b=blifdir/(c['candidate_id']+'.blif'); cmd=f'read_library {lib}; read_verilog {root/c["netlist_path"]}; strash; map -a; write_blif {b}'
   q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True); status='completed' if q.returncode==0 and b.exists() else 'mapping_failed'; mapped_cec=False
   if status=='completed':
    z=subprocess.run([abc,'-c',f'read_library {lib}; cec -n {ref} {b}'],capture_output=True,text=True); mapped_cec=bool(classify(z.stdout,z.stderr,z.returncode)['equivalent'])
    if not mapped_cec: status='cec_failed'
   if status!='completed': raise SystemExit(f'formal mapping failed: {c["candidate_id"]} {status}')
   cells,area=cells_area(b,root/'configs/m0_library_manifest.csv'); row={'group_id':g['group_id'],'candidate_id':c['candidate_id'],'assignment_id':c['assignment_id'],'family':g['family'],'topology_hash':c['topology_hash'],'netlist_sha256':c['netlist_sha256'],'mapping_status':status,'abc_mapped_area':area,'mapped_cells':json.dumps(cells,sort_keys=True),'candidate_reference_cec':c['candidate_reference_cec'],'mapped_cec':mapped_cec,'mapping_command':cmd,'library_sha256':lib_hash,'runtime_seconds':time.time()-start,'retry_count':0,'blif_sha256':sha(b)};rows.append(row);statuses.append({'group_id':g['group_id'],'candidate_id':c['candidate_id'],'assignment_id':c['assignment_id'],'mapping_status':status,'mapped_cec':mapped_cec,'abc_mapped_area':area,'runtime_seconds':row['runtime_seconds']})
 mapping.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows));write(root/'reports/m5_3b_mapping_status.csv',statuses)
 gt={'schema_version':1,'benchmark_fingerprint':bl['fingerprint'],'mapping_jsonl_sha256':sha(mapping),'abc_flow':'read_library; read_verilog; strash; map -a; write_blif','library_sha256':lib_hash,'candidate_count':len(rows),'mapped_cec_count':sum(x['mapped_cec'] for x in rows),'area_schema':'abc_mapped_area finite nonnegative'};gt['fingerprint']=hashlib.sha256(json.dumps(gt,sort_keys=True,separators=(',',':')).encode()).hexdigest();(out/'ground_truth_lock.json').write_text(json.dumps(gt,sort_keys=True,indent=2)+'\n');print(json.dumps({'attempted':800,'completed':len(rows),'mapped_cec':sum(x['mapped_cec'] for x in rows),'ground_truth_fingerprint':gt['fingerprint']}))
if __name__=='__main__':main()
