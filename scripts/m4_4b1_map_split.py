#!/usr/bin/env python3
"""Map only a permitted frozen M4.4-B1 split with the established ABC flow."""
import argparse,csv,json,math,subprocess,sys
from concurrent.futures import ThreadPoolExecutor,as_completed
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from m0_check_cec import classify
from m3_4_evaluate import cells_area,corr,kendall

def manifest(path): return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
def wc(path, rows):
 path.parent.mkdir(parents=True,exist_ok=True)
 if not rows: return
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def run(c, ref, root, config, out):
 cid=c['candidate_id'];d=out/cid;d.mkdir(parents=True,exist_ok=True);blif=d/'mapped.blif';abc=config['abc']['binary'];lib=root/config['paths']['library']
 cmd=f'read_library {lib}; read_verilog {root/c["verilog_path"]}; strash; map -a; write_blif {blif}'
 p=subprocess.run([abc,'-c',cmd],text=True,capture_output=True);(d/'map.stdout').write_text(p.stdout);(d/'map.stderr').write_text(p.stderr)
 if p.returncode: raise RuntimeError(f'ABC mapping failed {cid}: {p.stderr}')
 q=subprocess.run([abc,'-c',f'read_library {lib}; cec -n {root/ref["verilog_path"]} {blif}'],text=True,capture_output=True);decision=classify(q.stdout,q.stderr,q.returncode);(d/'cec.json').write_text(json.dumps(decision,indent=2,sort_keys=True)+'\n')
 if not decision['equivalent']: raise RuntimeError(f'mapped CEC failed {cid}: {decision}')
 cells,area=cells_area(blif,root/config['paths']['library_manifest'])
 # Fixed front-end proxy is deliberately label-free: tree AIG cost at the
 # minimum library area. It is recorded separately from ABC mapped area.
 proxy=float(c['aig_nodes'])*0.04
 return {'group_id':cid.rsplit('_c',1)[0],'candidate_id':cid,'choice_a':c['choice_a'],'choice_b':c['choice_b'],'proxy_action_area':proxy,'proxy_definition':'aig_nodes_times_minimum_cell_area_0.04','abc_mapped_area':area,'abc_fixed_cells':json.dumps(cells,sort_keys=True),'legal_extraction':c['legal_extraction'],'cec':True,'aig_nodes':c['aig_nodes'],'depth':c['depth'],'cut_count_corrected':0,'cut_count_source':'not_applicable_no_legacy_counter','artifact_path':str(d.relative_to(root))}
def write_reports(root, rows, split, eps):
 report=root/'reports'; existing=[];p=report/'m4_4b1_dev_validation_metrics.csv'
 if p.exists(): existing=list(csv.DictReader(p.open()))
 output=[]
 for gid in sorted({r['group_id'] for r in rows}):
  rs=sorted([r for r in rows if r['group_id']==gid],key=lambda x:x['candidate_id']);a=[float(x['abc_mapped_area']) for x in rs];pr=[float(x['proxy_action_area']) for x in rs];winner=min(range(4),key=lambda i:(a[i],rs[i]['candidate_id']));proxy=min(range(4),key=lambda i:(pr[i],rs[i]['candidate_id']));ordered=sorted(a);second=next((x for x in ordered if x>a[winner]+eps),a[winner]);reg=a[proxy]-a[winner]
  output.append({'split':split,'group_id':gid,'abc_min':a[winner],'abc_max':max(a),'abc_range':max(a)-min(a),'best_second_margin':second-a[winner],'tie_optimum_count':sum(abs(x-a[winner])<=eps for x in a),'proxy_selected':rs[proxy]['candidate_id'],'abc_selected':rs[winner]['candidate_id'],'proxy_regret':reg,'proxy_hard':reg>eps,'proxy_spearman':corr(pr,a),'proxy_pairwise_agreement':sum((pr[i]-pr[j])*(a[i]-a[j])>=-eps for i in range(4) for j in range(i+1,4))/6,'legal_rate':1.0,'cec_rate':1.0})
 wc(p,[x for x in existing if x['split']!=split]+output)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--split',required=True,choices=['pilot_excluded','development','locked_validation','final_test']);ap.add_argument('--jobs',type=int,default=8);ap.add_argument('--unlock-final',action='store_true');ap.add_argument('--model-freeze-commit');ap.add_argument('--acknowledge-final-once',action='store_true');a=ap.parse_args();root=a.root.resolve();config=json.loads((root/'configs/m4_4b1_benchmark.json').read_text())
 if a.split=='final_test':
  if not(a.unlock_final and a.model_freeze_commit and a.acknowledge_final_once): raise SystemExit('final_test mapping is locked; require --unlock-final --model-freeze-commit COMMIT --acknowledge-final-once')
  freeze_path=root/'artifacts/m4_4b2/model_freeze.json'
  if not freeze_path.exists(): raise SystemExit('final_test mapping requires artifacts/m4_4b2/model_freeze.json')
  freeze=json.loads(freeze_path.read_text())
  if freeze.get('code_commit') != a.model_freeze_commit: raise SystemExit('final_test mapping freeze commit does not match --model-freeze-commit')
  if freeze.get('benchmark_lock_fingerprint') != 'e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f': raise SystemExit('final_test mapping freeze has wrong benchmark fingerprint')
 # Pilot is explicitly excluded and precedes the formal pre-ABC lock.  Every
 # formal split is verified against the immutable lock before mapping.
 if a.split != 'pilot_excluded':
  subprocess.run([sys.executable,str(root/'scripts/m4_4b1_verify_lock.py'),'--root',str(root)],check=True)
 name='pilot_manifest.jsonl' if a.split=='pilot_excluded' else 'benchmark_manifest.jsonl';groups=[g for g in manifest(root/'artifacts/m4_4b1'/name) if g['split']==a.split];out=root/'artifacts/m4_4b1/mapping'/a.split;tasks=[]
 for g in groups:
  ref=next(c for c in g['candidates'] if c['candidate_id']==g['reference_candidate'])
  tasks += [(c,ref) for c in g['candidates']]
 rows=[]
 with ThreadPoolExecutor(max_workers=a.jobs) as pool:
  fs=[pool.submit(run,c,r,root,config,out) for c,r in tasks]
  for f in as_completed(fs): rows.append(f.result())
 rows.sort(key=lambda x:x['candidate_id']);wc(root/'artifacts/m4_4b1'/f'{a.split}_mapping.csv',rows)
 if a.split in ('development','locked_validation'):write_reports(root,rows,a.split,float(config['abc']['tie_tolerance']))
 print(json.dumps({'split':a.split,'mapped_candidates':len(rows),'legal':sum(bool(x['legal_extraction']) for x in rows),'cec':sum(bool(x['cec']) for x in rows)},sort_keys=True))
if __name__=='__main__':main()
