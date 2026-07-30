#!/usr/bin/env python3
"""Materialize one deterministic M1 soft cost for every M2 candidate."""
import argparse, csv, json, os, shlex, subprocess, time
from pathlib import Path
import yaml
from m0_check_cec import classify

def run(cmd, log):
    log = Path(log); log.parent.mkdir(parents=True, exist_ok=True)
    (log.with_suffix('.command.txt')).write_text(shlex.join(map(str, cmd))+'\n')
    t=time.monotonic(); p=subprocess.run(list(map(str,cmd)), text=True, capture_output=True)
    (log.with_suffix('.stdout.log')).write_text(p.stdout); (log.with_suffix('.stderr.log')).write_text(p.stderr)
    (log.with_suffix('.status.json')).write_text(json.dumps({'exit_code':p.returncode,'runtime_seconds':time.monotonic()-t},indent=2)+'\n')
    if p.returncode: raise RuntimeError(f'command failed: {shlex.join(map(str,cmd))}')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,required=True); ap.add_argument('--config',type=Path,required=True); ap.add_argument('--python',default=os.environ.get('M3_PYTHON','python3')); ap.add_argument('--abc',required=True); ap.add_argument('--limit',type=int); args=ap.parse_args()
    root=args.root.resolve(); cfg=yaml.safe_load(args.config.open()); rows=list(csv.DictReader((root/'artifacts/m2/candidates.csv').open())); result_rows={r['candidate_id']:r for r in csv.DictReader((root/'artifacts/m2/results.csv').open())}
    if args.limit: rows=rows[:args.limit]
    out=root/'artifacts/m3/m1_cost'; logs=root/'logs/m3/m1_cost'; out.mkdir(parents=True,exist_ok=True)
    records=[]
    for row in rows:
        cid=row['candidate_id']; mapping=root/'artifacts/m2/mapping'/cid; topo=mapping/'topology'/(cid+'.json'); matches=mapping/'matches'/(cid+'.json'); eligibility=mapping/'covering.json'
        graph=out/'action_graphs'/(cid+'.json'); summary=out/'training'/cid/'seed_0.json'; covering=out/'coverings'/cid/'seed_0.json'; netlist=out/'netlists'/cid/'seed_0.v'; trainlog=logs/cid/'seed_0.jsonl'
        run([args.python,root/'scripts/m1_build_action_graph.py','--topology',topo,'--matches',matches,'--eligibility',eligibility,'--output',graph],logs/cid/'action_graph')
        run([args.python,root/'scripts/m1_soft_dp.py','--action-graph',graph,'--config',root/cfg['m1_config'],'--seed',cfg['m1_cost_seed'],'--log',trainlog,'--summary',summary,'--covering',covering,'--netlist',netlist],logs/cid/'train')
        data=json.loads(summary.read_text()); mr=result_rows[cid]; original=mapping/'aiger'/(cid+'.aig'); cec=subprocess.run([args.abc,'-c',f'cec -n {original} {netlist}'],text=True,capture_output=True); decision=classify(cec.stdout,cec.stderr,cec.returncode)
        if not decision['equivalent']: raise RuntimeError(f'M1 CEC failed for {cid}: {decision}')
        (out/'cec'/f'{cid}.json').parent.mkdir(parents=True,exist_ok=True); (out/'cec'/f'{cid}.json').write_text(json.dumps(decision,indent=2,sort_keys=True)+'\n'); records.append({'group_id':row['group_id'],'topology_id':cid,'m1_soft_area':data['final_soft_area'],'m1_hard_area':data['hardened_area'],'m0_area':float(mr['m0_area']),'abc_fixed_area':float(mr['abc_fixed_area']),'aig_nodes':int(mr['aig_nodes']),'structural_signature':mr['structural_signature'],'aiger_path':row['aiger_path'],'verification_aig_path':str(original.relative_to(root)),'aiger_sha256':row['aiger_sha256'],'action_graph_path':str(graph.relative_to(root)),'m1_summary_path':str(summary.relative_to(root)),'m1_netlist_path':str(netlist.relative_to(root)),'cec_status':True,'tree_like':True})
    (out/'manifest.json').write_text(json.dumps(records,indent=2,sort_keys=True)+'\n')
    with (out/'manifest.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(records[0])); w.writeheader(); w.writerows(records)
    print(json.dumps({'candidates':len(records),'seed':cfg['m1_cost_seed']},sort_keys=True))
if __name__=='__main__': main()
