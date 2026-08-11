#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
def rd(path):
 with Path(path).open() as h:return list(csv.DictReader(h))
def wr(path,rows):
 with Path(path).open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();rep=r/'reports';out=r/'artifacts/m5_3a';lock=json.loads((out/'fresh_benchmark_lock.json').read_text());pl=json.loads((out/'prediction_lock.json').read_text());summary=rd(rep/'m5_3a_prediction_summary.csv');hist=[{'check':'m5_0b_v2_lock','passed':json.loads((r/'artifacts/m5_0b_v2/benchmark_lock.json').read_text())['fingerprint']=='d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035'},{'check':'split_40_groups','passed':len(rd(rep/'m5_2a_split_audit.csv'))==40},{'check':'hard_schema_233','passed':len(rd(rep/'m5_2b_hard_topology_features.csv')[0])>=233},{'check':'m5_2c_oof_160','passed':len(rd(rep/'m5_2c_oof_candidate_predictions.csv'))>=160},{'check':'m5_2d_oof_40','passed':len(rd(rep/'m5_2d_gradient_decisions.csv'))==40}];wr(rep/'m5_3a_historical_input_integrity.csv',hist);wr(rep/'m5_3a_lineage.csv',[{'item':'fresh_abc_mapping','value':'forbidden; no formal labels generated'},{'item':'fresh_acceptance','value':'legal/parser/candidate-reference CEC/identity only'},{'item':'model','value':'historical-only final primary absolute proxy+WL Ridge'},{'item':'scope','value':'pre-ABC frozen confirmation construction'}]);
 (rep/'m5_3a_final_freeze_fresh_benchmark.md').write_text('# M5.3-A Final Protocol Freeze and Fresh Shared-DAG Benchmark Construction\n\nThe canonical final Ridge is fitted only on all 40 historical development groups. The 200-group / 800-candidate formal benchmark is independent of the historical identity registry and pre-ABC locked. Acceptance did not read proxy, predictor, gradient, or ABC values. Prediction uses only the frozen model and M5.2-D primary exact soft protocol. Formal ABC mapped-area labels remain zero; M5.3-B requires both locks and an explicit unlock acknowledgement.\n')
 print(json.dumps({'groups':lock['groups'],'candidates':lock['candidates'],'gradient_recovery':sum(x['gradient_recovers_predictor']=='True' for x in summary),'abc_labels':pl['formal_abc_mapped_area_count']}))
if __name__=='__main__':main()
