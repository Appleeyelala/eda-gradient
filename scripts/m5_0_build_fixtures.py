#!/usr/bin/env python3
"""Build deterministic controlled shared-DAG fixtures without ABC labels."""
import argparse,json
from pathlib import Path
from m5_0_shared_dag import ENode,EClass,EGraph

def fixture(index, cycle=False):
    p=[EClass('p%d'%i,[ENode('PI',pi=i)]) for i in range(4)]
    nested=EClass('nested',[ENode('AND',(('p0',False),('p1',index%2==1)))])
    base='nested' if index%3==0 else 'p0'
    shared=EClass('s',[ENode('AND',((base,False),('p1',index%2==1)))])
    # t1/t2 are equivalent copies; a/b choose shared vs separate identity.
    t1=EClass('t1',[ENode('AND',((base,False),('p1',index%2==1)))])
    t2=EClass('t2',[ENode('AND',((base,False),('p1',index%2==1)))])
    a=EClass('a',[ENode('OR',(('s',False),('p2',False))),ENode('OR',(('t1',False),('p2',False)))])
    b=EClass('b',[ENode('OR',(('s',False),('p3',True))),ENode('OR',(('t2',False),('p3',True)))])
    root=EClass('root',[ENode('AND',(('a',False),('b',False)))])
    if cycle:a.alternatives[0]=ENode('OR',(('a',False),('p2',False)))
    return EGraph('root',p+[nested,shared,t1,t2,a,b,root])
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--groups',type=int,default=20);a=p.parse_args();out=a.root/'artifacts/m5_0';out.mkdir(parents=True,exist_ok=True)
 rows=[]
 for i in range(a.groups):
  g=fixture(i);rows.append({'group_id':'m5_g%03d'%i,'fixture':'sharing_choice' if i%3 else 'nested_sharing','index':i,'selector_eclasses':['a','b'],'root':'root'})
 (out/'fixtures.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows));(out/'cycle_fixture.json').write_text(json.dumps({'cycle_path_expected':'a -> a'})+'\n');print(json.dumps({'groups':len(rows),'abc_read':False}))
if __name__=='__main__':main()
