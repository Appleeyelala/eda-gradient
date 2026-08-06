#!/usr/bin/env python3
"""Export side-by-side M0/M1 action traces for the fixed counterexample."""
import argparse, json
from pathlib import Path

INV_AREA=0.04

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--case',required=True);a=ap.parse_args();root=a.root.resolve(); case=a.case
    base=root/f'artifacts/m2/mapping/{case}'; topo=json.loads((base/f'topology/{case}.json').read_text()); cuts=json.loads((base/f'cuts/{case}.json').read_text())['cuts']; cutmap={x['cut_id']:x for x in cuts}
    m0=json.loads((Path('/tmp')/f'{case}_fixed_cover.json').read_text())
    m1g=json.loads((root/f'artifacts/m3/m1_cost/action_graphs/{case}.json').read_text()); m1c=json.loads((root/f'artifacts/m3/m1_cost/coverings/{case}/seed_0.json').read_text()); selected=m1c['selected_actions']
    action_by_id={x['action_id']:x for s in m1g['states'].values() for x in s.get('actions',[])}
    def normalize(source, state, action, recursive, method):
        cut=cutmap.get(action.get('cut_id'),{}); cells=action.get('cells') or [action.get('cell_name')] if action.get('cell_name') else []
        inv=sum(1 for c in cells if c and 'INV' in c)
        return {'method':method,'topology_id':case,'node_id':state[0],'phase':state[1],'cut_id':action.get('cut_id'),'leaves':action.get('cut_leaves',cut.get('ordered_leaves',[])),'truth_table':cut.get('truth_table_hex'),'cell':action.get('cell_name') or action.get('cell_name'),'cell_type':action.get('kind'),'cell_area':action.get('cell_area',INV_AREA if inv else 0.0),'inv_count':inv,'inv_area':inv*INV_AREA,'input_permutation':action.get('input_permutation'),'input_phases':action.get('input_phases'),'output_phase':action.get('output_phase',action.get('phase')),'child_actions':action.get('child_states',[]),'covered_internal_nodes':action.get('covered_internal_nodes',[]),'local_cost':action.get('local_area',action.get('cell_area',0.0)+inv*INV_AREA),'recursive_cost':recursive,'action_id':action.get('action_id') or action.get('match_id'),'source':source}
    traces={'schema_version':1,'topology_id':case,'input_aiger':topo.get('input_aiger'),'m0':[],'m1':[],'netlists':{'m1_behavioral':f'artifacts/m3/m1_cost/netlists/{case}/seed_0.v','m2_abc_fixed':f'artifacts/m2/mapping/{case}/abc/fixed.v'}}
    for item in m0['expanded_selections']:
        s=item['state']; c=item['selection']; traces['m0'].append(normalize('m0_dp',s,c,c.get('cost'), 'm0'))
    memo={}
    def rec(key):
        if key in memo:return memo[key]
        if key not in selected: memo[key]=0.0; return 0.0
        act=action_by_id[selected[key]]; value=act.get('local_area',0.0)+sum(rec(':'.join(map(str,x))) for x in act.get('child_states',[]));memo[key]=value;return value
    for key,aid in selected.items():
        s=list(map(int,key.split(':'))); act=action_by_id[aid];traces['m1'].append(normalize('m1_hardened',s,act,rec(key),'m1'))
    traces['areas']={'m0':m0['tree_expanded_area'],'m1_soft':m1c['final_soft_area'],'m1_hardened':m1c['hardened_area']}
    out=root/f'reports/m3_3_{case}_trace.json';out.write_text(json.dumps(traces,indent=2,sort_keys=True)+'\n');print(out)
if __name__=='__main__':main()
