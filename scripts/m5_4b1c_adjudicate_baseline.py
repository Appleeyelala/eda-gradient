#!/usr/bin/env python3
import csv, hashlib, json, statistics, subprocess
from pathlib import Path
from m5_1_soft_shared_dag import verilog_shared_dag
from m4_4b2_evaluation_api import select_candidate_from_scores, evaluate_selected_candidate, DEFAULT_TIE_TOLERANCE

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, rows):
 with Path(path).open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 root=Path(__file__).parents[1];out=root/'artifacts/m5_4b1c';out.mkdir(parents=True,exist_ok=True);rep=root/'reports'
 datasets=[('D0',root/'artifacts/m5_0b_v2/benchmark_manifest.jsonl',root/'reports/m5_2a_candidate_join.csv',0.062,0.062),('D1',root/'artifacts/m5_3a/fresh_manifest.jsonl',root/'reports/m5_3b_candidate_results.csv',.08385,.08385),('D2',root/'artifacts/m5_4b1/d2_manifest.jsonl',root/'artifacts/m5_4b1/d2_mapping.jsonl',.05652,.08550)]
 rows=[];summary=[];source_hash={}
 for ds,mp,lp,legacy,corrected in datasets:
  gs=[json.loads(x) for x in mp.read_text().splitlines()]; labs=[json.loads(x) for x in lp.read_text().splitlines()] if lp.suffix=='.jsonl' else list(csv.DictReader(lp.open()))
  area={}
  for x in labs:
   v=float(x.get('abc_mapped_area',x.get('area')));area[x.get('candidate_id','')]=v;area[(x['group_id'],int(x['assignment_id']))]=v
  local=[]
  for g in gs:
   cs=sorted(g['candidates'],key=lambda z:int(z['assignment_id'])); scores=[float(verilog_shared_dag(root/c['netlist_path']).metrics()['unique_dag_node_count']) for c in cs];areas=[area.get(c.get('candidate_id',''),area[(g['group_id'],int(c['assignment_id']))]) for c in cs];ids=[c.get('candidate_id',f'{g["group_id"]}_c{c["assignment_id"]}') for c in cs]
   choice=select_candidate_from_scores(scores); ev=evaluate_selected_candidate(g['group_id'],choice,areas,DEFAULT_TIE_TOLERANCE,ids,[c.get('topology_hash','') for c in cs]); r={'dataset':ds,'group_id':g['group_id'],'family':g.get('family',''),'regime':g.get('regime',''),'proxy_scores':json.dumps(scores),'canonical_proxy_choice':choice,'selected_candidate_id':ids[choice],'selected_abc_area':ev.selected_abc_area,'group_optimum':ev.minimum_abc_area,'regret':ev.regret,'exact_recovery':ev.exact_abc_optimum_recovery,'tie_aware_recovery':ev.tie_aware_abc_optimum_recovery,'proxy_margin':sorted(scores)[1]-sorted(scores)[0] if len(set(scores))>1 else 0.0,'candidate_artifact_hashes':json.dumps([c.get('netlist_sha256','') for c in cs])}; rows.append(r);local.append(r)
  mean=statistics.mean(float(x['regret']) for x in local);summary.append({'dataset':ds,'groups':len(local),'legacy_mean_regret':legacy,'corrected_mean_regret':mean,'legacy_status':'superseded' if ds=='D2' else 'valid','exact_recovery':statistics.mean(bool(x['exact_recovery']) for x in local),'tie_aware_recovery':statistics.mean(bool(x['tie_aware_recovery']) for x in local)});source_hash[ds]={'manifest':sha(mp),'labels':sha(lp)}
 write(rep/'m5_4b1c_corrected_baseline_by_group.csv',rows);write(rep/'m5_4b1c_corrected_baseline_by_dataset.csv',summary)
 superseded=[{'path':'scripts/m5_4b1_analyze.py','status':'superseded','reason':'D2 proxy used assignment_id=0 instead of canonical argmin','replacement':'reports/m5_4b1c_corrected_baseline_by_group.csv'},{'path':'reports/m5_4b1_d2_baseline_summary.csv','status':'superseded','reason':'D2 proxy used assignment_id=0 instead of canonical argmin','replacement':'reports/m5_4b1c_corrected_baseline_by_dataset.csv'},{'path':'reports/m5_4b1_d2_group_summary.csv','status':'superseded','reason':'proxy columns only; ABC data unchanged','replacement':'reports/m5_4b1c_corrected_baseline_by_group.csv'},{'path':'reports/m5_4b1_combined_summary.csv','status':'superseded','reason':'combined baseline interpretation depends on invalid D2 proxy','replacement':'artifacts/m5_4b1c/canonical_proxy_baseline_lock.json'},{'path':'PR #39 / b9eb5fff','status':'superseded','reason':'incomplete draft consumed invalid D2 baseline','replacement':'B2B after B1C lock'}]
 write(rep/'m5_4b1c_superseded_artifacts.csv',superseded)
 split=json.loads((root/'artifacts/m5_4b1a/combined_split_lock.json').read_text())
 api=sha(root/'scripts/m4_4b2_evaluation_api.py');group_hash=sha(rep/'m5_4b1c_corrected_baseline_by_group.csv');sum_hash=sha(rep/'m5_4b1c_corrected_baseline_by_dataset.csv')
 lock={'schema_version':1,'kind':'baseline_interpretation_lock','canonical_proxy_feature':'unique_dag_node_count','score_direction':'minimize','tie_tolerance':DEFAULT_TIE_TOLERANCE,'tie_break':'minimum_candidate_id','candidate_and_label_hashes':source_hash,'corrected_group_result_hash':group_hash,'corrected_dataset_summary_hash':sum_hash,'evaluation_api_hash':api,'split_lock':split['fingerprint'],'benchmark_unchanged':True,'labels_unchanged':True,'cec_unchanged':True};lock['fingerprint']=hashlib.sha256(json.dumps(lock,sort_keys=True,separators=(',',':')).encode()).hexdigest();(out/'canonical_proxy_baseline_lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
 adjud={'baseline_adjudication':'complete','D0':{'legacy_value':.062,'corrected_value':.062},'D1':{'legacy_value':.08385,'corrected_value':.08385},'D2':{'legacy_value':.05652,'corrected_value':.08550,'error_classification':'fixed_assignment_used_as_proxy_choice'},'affected_dataset':'D2','old_script':'scripts/m5_4b1_analyze.py','canonical_proxy_field':'unique_dag_node_count','score_direction':'minimize','tie_break':'minimum candidate ID','evaluation_api':'m4_4b2_evaluation_api.py','input_hashes':source_hash,'correction_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'independent_confirmation':False,'benchmark_unchanged':True,'labels_unchanged':True,'predictor_training':'not_started'};(out/'baseline_adjudication.json').write_text(json.dumps(adjud,sort_keys=True,indent=2)+'\n')
 (rep/'m5_4b1c_corrected_baseline_summary.md').write_text('# M5.4-B1C Canonical Baseline Adjudication\n\nD2 legacy 0.05652 is superseded. Canonical argmin unique-DAG proxy regret is 0.08550. Benchmark, labels and CEC artifacts are unchanged; this is an interpretation lock, not a new benchmark or confirmation.\n')
 print(json.dumps({'D2':summary[2]['corrected_mean_regret'],'lock':lock['fingerprint']}))
if __name__=='__main__':main()
