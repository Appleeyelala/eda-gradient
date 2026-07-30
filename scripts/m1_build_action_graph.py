#!/usr/bin/env python3
import argparse,json
from pathlib import Path
INV_NAME,INV_AREA='INVx1_ASAP7_75t_R',0.04
def sk(s): return f'{s[0]}:{s[1]}'
def build(topo,matches,elig):
 if not elig.get('m1_eligible'): raise ValueError('input is not M1-eligible: shared DAG')
 states={}; nodes={n['id']:n for n in topo['nodes']}
 by={}
 for m in matches['matches']: by.setdefault(m['root'],[]).append(m)
 for n in topo['nodes']:
  v=n['id']
  for p in (0,1):
   s={'state':[v,p],'terminal':False,'actions':[]}
   if n['is_constant'] or (n['is_pi'] and p==0): s['terminal']=True;s['terminal_cost']=0.0
   elif n['is_pi']:
    s['actions']=[{'action_id':f'n{v}p{p}:pi_inv','state':[v,p],'kind':'pi_inv','cells':[INV_NAME],'local_area':INV_AREA,'child_states':[[v,0]],'extra_inv':True,'cut_id':None,'match_id':None,'covered_internal_nodes':[]}]
   else:
    for m in sorted(by.get(v,[]),key=lambda x:x['match_id']):
     children=[[m['cut_leaves'][leaf],m['input_phases'][pin]] for pin,leaf in enumerate(m['input_permutation'])]
     inv=m['output_phase']!=p
     s['actions'].append({'action_id':f'n{v}p{p}:{m["match_id"]}:{"inv" if inv else "direct"}','state':[v,p],'kind':'match_inv' if inv else 'match','cells':[m['cell_name']]+([INV_NAME] if inv else []),'cell_name':m['cell_name'],'cell_area':m['cell_area'],'local_area':m['cell_area']+(INV_AREA if inv else 0),'child_states':children,'extra_inv':inv,'cut_id':m['cut_id'],'match_id':m['match_id'],'covered_internal_nodes':m['covered_internal_nodes'],'input_permutation':m['input_permutation'],'input_phases':m['input_phases'],'cut_leaves':m['cut_leaves'],'output_phase':p})
    if not s['actions']: raise ValueError(f'no actions for {v}:{p}')
   states[sk((v,p))]=s
 root=[topo['outputs'][0]['node'],int(topo['outputs'][0]['complemented'])]
 g={'schema_version':1,'circuit':topo['circuit'],'input_sha256':topo['input_sha256'],'root_state':root,'ordered_pis':topo['ordered_pis'],'states':states,'topological_states':sorted(states,key=lambda x:tuple(map(int,x.split(':')))),'tree_like':True,'m1_eligible':True}
 validate(g);return g
def validate(g):
 for k,s in g['states'].items():
  if not s['terminal'] and not s['actions']: raise ValueError('empty state '+k)
  v,p=map(int,k.split(':'))
  for a in s['actions']:
   for cv,cp in a['child_states']:
    if cv>v or (cv==v and not(a['kind']=='pi_inv' and cp==0 and p==1)): raise ValueError('non-topological action '+a['action_id'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--topology',required=True);p.add_argument('--matches',required=True);p.add_argument('--eligibility',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 vals=[json.load(open(x)) for x in (a.topology,a.matches,a.eligibility)];g=build(*vals);Path(a.output).parent.mkdir(parents=True,exist_ok=True);Path(a.output).write_text(json.dumps(g,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
