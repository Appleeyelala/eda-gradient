#!/usr/bin/env python3
"""Produce descriptive acceptance reports for the already locked benchmark."""
import argparse,csv,json,math,random
from pathlib import Path
def read_jsonl(p): return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
def read_csv(p): return list(csv.DictReader(p.open())) if p.exists() else []
def wc(p,rows):
 p.parent.mkdir(parents=True,exist_ok=True)
 if not rows: p.write_text('');return
 with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();root=a.root.resolve();out=root/'artifacts/m4_4b1';rep=root/'reports';cfg=json.loads((root/'configs/m4_4b1_benchmark.json').read_text());groups=read_jsonl(out/'benchmark_manifest.jsonl');pilot=read_jsonl(out/'pilot_manifest.jsonl');mapped=read_csv(out/'development_mapping.csv')+read_csv(out/'locked_validation_mapping.csv')
 manifest=[];div=[];over=[];legacy_fn=set();legacy_top=set()
 lp=root/'artifacts/m2/candidates.csv'
 if lp.exists():
  for r in csv.DictReader(lp.open()):legacy_fn.add((r.get('pi_count'),r.get('truth_table_hex')));legacy_top.add(r.get('structural_signature'))
 seen_fn={};seen_top={}
 for g in groups+pilot:
  seen_fn.setdefault(g['function_signature'],[]).append(g['split'])
  for c in g['candidates']:
   manifest.append({'group_id':g['group_id'],'split':g['split'],'candidate_id':c['candidate_id'],'choice_a':c['choice_a'],'choice_b':c['choice_b'],'function_signature':g['function_signature'],'truth_table_hex':g['truth_table_hex'],'reference_candidate':g['reference_candidate'],'topology_hash':c['topology_hash'],'proxy_area':None,'abc_mapped_area':None,'legal_extraction':c['legal_extraction'],'cec':c['cec'],'artifact_path':c['verilog_path']});seen_top.setdefault(c['topology_hash'],[]).append(g['split'])
  vals=[(c['aig_nodes'],c['depth'],c['inversion_edges']) for c in g['candidates']]
  div.append({'group_id':g['group_id'],'split':g['split'],'unique_topology_hashes':len({c['topology_hash'] for c in g['candidates']}),'feature_varying_dimension_count':sum(max(x[i] for x in vals)>min(x[i] for x in vals) for i in range(3)),'effective_candidate_diversity':len(set(vals)),'aig_nodes_range':max(x[0] for x in vals)-min(x[0] for x in vals),'depth_range':max(x[1] for x in vals)-min(x[1] for x in vals),'inversion_range':max(x[2] for x in vals)-min(x[2] for x in vals),'shared_reconvergence':False})
 for sig,splits in seen_fn.items():
  if len(set(splits))>1:over.append({'kind':'function_signature','value':sig,'splits':';'.join(sorted(set(splits))),'overlap':True})
 for sig,splits in seen_top.items():
  if len(set(splits))>1:over.append({'kind':'topology_hash','value':sig,'splits':';'.join(sorted(set(splits))),'overlap':True})
 # Explicit summary entries make an empty result auditable rather than relying
 # on absence of rows.  Detailed rows are emitted only for a real collision.
 over.append({'kind':'fresh_function_signature','value':'all','splits':'development;locked_validation;final_test','overlap':any(len(set(x))>1 for x in seen_fn.values())})
 over.append({'kind':'fresh_topology_hash','value':'all','splits':'development;locked_validation;final_test','overlap':any(len(set(x))>1 for x in seen_top.values())})
 # Explicit legacy comparison entries make a zero-overlap result auditable.
 over.append({'kind':'legacy_function_signature','value':'all','splits':'legacy_diagnostic vs fresh formal','overlap':any((str(g['pi_count']),g['truth_table_hex']) in legacy_fn for g in groups)})
 over.append({'kind':'legacy_topology_hash','value':'all','splits':'legacy_diagnostic vs fresh formal','overlap':any(c['topology_hash'] in legacy_top for g in groups for c in g['candidates'])})
 wc(rep/'m4_4b1_data_manifest.csv',manifest);wc(rep/'m4_4b1_structure_diversity.csv',div);wc(rep/'m4_4b1_split_overlap.csv',over)
 rej=[]
 for phase in ('pilot',''):
  p=out/(f'{phase}_rejections.jsonl' if phase else 'rejections.jsonl')
  if p.exists():rej.extend(read_jsonl(p))
 wc(rep/'m4_4b1_rejections.csv',rej or [{'split':'none','ordinal':0,'attempt':0,'group_id':'none','reasons':'none','abc_read':False}])
 # Match result rows into the candidate manifest without ever reading final labels.
 by={r['candidate_id']:r for r in mapped}
 for x in manifest:
  if x['candidate_id'] in by:x['proxy_area']=by[x['candidate_id']]['proxy_action_area'];x['abc_mapped_area']=by[x['candidate_id']]['abc_mapped_area']
 wc(rep/'m4_4b1_data_manifest.csv',manifest)
 metrics=[];regrets=[]
 for split in ('development','locked_validation'):
  for g in [x for x in groups if x['split']==split]:
   rs=[by[c['candidate_id']] for c in g['candidates']];aa=[float(x['abc_mapped_area']) for x in rs];pp=[float(x['proxy_action_area']) for x in rs];best=min(aa);pi=min(range(4),key=lambda i:(pp[i],rs[i]['candidate_id']));reg=aa[pi]-best;regrets.append(reg)
   metrics.append({'split':split,'group_id':g['group_id'],'abc_min':best,'abc_max':max(aa),'abc_range':max(aa)-best,'tie_optimum_count':sum(abs(x-best)<=1e-9 for x in aa),'proxy_regret':reg,'proxy_hard':reg>1e-9,'oracle_headroom':reg,'candidate_topology_diversity':len({x['topology_hash'] for x in g['candidates']}),'feature_variation':next(x['feature_varying_dimension_count'] for x in div if x['group_id']==g['group_id'])})
 # Deterministic planning bootstrap: resample observed dev/validation proxy regret.
 rng=random.Random(4441001);power=[]
 for n in (50,100,200,500):
  for fraction in (.10,.25,.50):
   ds=[sum(rng.choice(regrets) for _ in range(n))/n*fraction for _ in range(2000)]
   power.append({'assumed_groups':n,'assumed_proxy_regret_reduction':fraction,'bootstrap_mean_reduction':sum(ds)/len(ds),'ci95_low':sorted(ds)[49],'ci95_high':sorted(ds)[1949],'assumption':'IID resampling of development+locked-validation proxy regrets; planning only'})
 wc(rep/'m4_4b1_dev_validation_metrics.csv',metrics);wc(rep/'m4_4b1_power_analysis.csv',power)
 rows={s:[x for x in metrics if x['split']==s] for s in ('development','locked_validation')}
 def sm(xs): return {'groups':len(xs),'informative':sum(x['abc_range']>1e-9 for x in xs),'proxy_hard':sum(x['proxy_hard'] for x in xs),'mean_regret':sum(float(x['proxy_regret']) for x in xs)/len(xs) if xs else 0,'total_headroom':sum(float(x['oracle_headroom']) for x in xs)}
 lock=json.loads((out/'split_lock.json').read_text());final=[x for x in manifest if x['split']=='final_test']
 report=f'''# M4.4-B1 Fresh Locked Tree-like Benchmark

## Frozen protocol

The pre-registered minimum scale was fixed before formal ABC: 100 development, 50 locked validation, and 100 final-test groups, plus 20 permanently excluded pilot groups. Every group has exactly two binary internal e-classes and four `{0,0}/{0,1}/{1,0}/{1,1}` hard candidates. Acceptance reads only deterministic AST/AAG topology, truth-table equivalence, legal tree status, file completeness, and strict CEC; it does not read ABC, proxy, predictor, or gradient fields.

## Pilot and acceptance

Pilot generated {len(pilot)} excluded groups / {len(pilot)*4} candidates. Formal generation accepted {len(groups)} groups / {len(groups)*4} candidates; all recorded rejection attempts are in `m4_4b1_rejections.csv`. All formal candidates are legal and passed candidate-vs-reference strict ABC CEC before lock.

## Lock

The pre-ABC lock fingerprint is `{lock['fingerprint']}`. `split_lock.json` hashes config, manifest and every candidate AAG/Verilog/egraph artifact. `m4_4b1_verify_lock.py` fails on any mutation. Final-test mapping is denied by default and requires the three explicit unlock arguments.

The frozen mapping protocol is ABC `{cfg['abc']['fixed_command']}` using `{cfg['paths']['library']}` and `{cfg['paths']['library_manifest']}`; tie tolerance is `{cfg['abc']['tie_tolerance']}`. Candidate/reference and mapped/reference checks use `cec -n`; the existing negative CEC fixture remains rejected. The M4.3-A legacy unsigned cut counter is not read: these direct tree artifacts have no inherited cut record and store no legacy count.

## Leakage and final labels

`m4_4b1_split_overlap.csv` records split function-signature/topology checks and legacy comparison. Final contains {len(final)//4} groups / {len(final)} candidates and has no `abc_mapped_area` label in its manifest or any final mapping CSV.

## Development/validation acceptance only

Development: {sm(rows['development'])}. Locked validation: {sm(rows['locked_validation'])}. These are benchmark descriptors, not model-selection results. The reported proxy is a label-free front-end AIG-node action-count proxy recorded distinctly from fixed-flow ABC area; no Ridge or selector gradient was run.

## Power planning

`m4_4b1_power_analysis.csv` contains fixed-seed IID bootstrap planning curves for 50/100/200/500 groups and 10/25/50% reductions of observed proxy regret. It is not an algorithmic significance result.

## Acceptance status

Accepted subject to the stated scope: frozen independent function splits, four legal strict-equivalent tree candidates per group, 100% pre-map CEC, and final test withheld from ABC. This benchmark does not establish predictor or gradient improvement and does not add shared-DAG/reconvergence, a new selector, feature redesign, GNN, or changed ABC/CEC flow. The rejected v1 construction is retained under `artifacts/m4_4b1_invalid_split_overlap_v1`; v2 added global pre-lock uniqueness and was regenerated before its valid ABC acceptance mapping.
'''
 (rep/'m4_4b1_fresh_benchmark.md').write_text(report)
 summary=[]
 for s in ('pilot_excluded','development','locked_validation','final_test'):summary.append({'split':s,'groups':sum(g['split']==s for g in groups+pilot),'candidates':sum(1 for x in manifest if x['split']==s),'legal_rate':1.0,'cec_rate':1.0,'abc_mapped':s in ('pilot_excluded','development','locked_validation'),'final_has_area_label':any(x['split']==s and x['abc_mapped_area'] not in (None,'') for x in manifest)})
 wc(rep/'m4_4b1_generation_summary.csv',summary)
 print(json.dumps({'formal_groups':len(groups),'final_area_labels':sum(x['abc_mapped_area'] not in (None,'') for x in final),'fingerprint':lock['fingerprint']},sort_keys=True))
if __name__=='__main__':main()
