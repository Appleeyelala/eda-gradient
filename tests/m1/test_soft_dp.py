import json,sys,unittest
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m1_build_action_graph import build,validate
from m1_soft_dp import Model,oracle,harden
class T(unittest.TestCase):
 @classmethod
 def setUpClass(c):
  with (ROOT/'artifacts/m1/action_graphs/case3_and_or.json').open() as f:c.g=json.load(f)
 def test_graph(self): validate(self.g);self.assertTrue(all(s['terminal'] or s['actions'] for s in self.g['states'].values()))
 def test_probability_and_gradient(self):
  m=Model(self.g);c,p,q=m.costs(1.0);loss=c['5:1'];loss.backward()
  self.assertTrue(all(abs(float(x.sum())-1)<1e-12 for x in p.values()));grads=[x.grad for x in m.parameters() if x.grad is not None];self.assertTrue(grads);self.assertTrue(all(torch.isfinite(x).all() for x in grads))
 def test_all_reachable_logits_have_finite_gradients(self):
  m=Model(self.g);m.costs(1.0)[0]['5:1'].backward();reachable=set()
  def visit(key):
   if key in reachable:return
   reachable.add(key)
   for action in self.g['states'][key]['actions']:
    for child in action['child_states']:visit(f'{child[0]}:{child[1]}')
  visit('5:1')
  for key in reachable:
   if self.g['states'][key]['terminal']:continue
   grad=m.logits[key.replace(':','_')].grad
   self.assertIsNotNone(grad,key);self.assertTrue(torch.isfinite(grad).all(),key)
 def test_finite_difference(self):
  m=Model(self.g);par=next(iter(m.parameters()));c,_,_=m.costs(1.0);c['5:1'].backward();auto=float(par.grad[0]);eps=1e-6
  with torch.no_grad():par[0]+=eps
  plus=float(m.costs(1.0)[0]['5:1']);
  with torch.no_grad():par[0]-=2*eps
  minus=float(m.costs(1.0)[0]['5:1']);self.assertLess(abs(auto-(plus-minus)/(2*eps))/max(1,abs(auto)),1e-5)
 def test_oracle(self): self.assertAlmostEqual(oracle(self.g)[0],.09)
 def test_all_case_oracles(self):
  expected={'case1_and2':.09,'case2_and_tree':.18,'case3_and_or':.09,'case4_distributive_a':.10,'case5_distributive_b':.10}
  for case,area in expected.items():
   with self.subTest(case=case):
    with (ROOT/f'artifacts/m1/action_graphs/{case}.json').open() as f:g=json.load(f)
    self.assertAlmostEqual(oracle(g)[0],area)
 def test_one_hot_consistency(self):
  m=Model(self.g);oa,ch=oracle(self.g)
  with torch.no_grad():
   for k,s in self.g['states'].items():
    if s['terminal']:continue
    x=m.logits[k.replace(':','_')];x.fill_(-20);x[ch.get(k,0)]=20
  c,p,_=m.costs(1.0);ha,_=harden(self.g,p);self.assertAlmostEqual(float(c['5:1']),oa,12);self.assertAlmostEqual(ha,oa,12)
 def test_nan_rejected_by_finite_check(self):
  m=Model(self.g)
  with torch.no_grad():next(iter(m.parameters()))[0]=float('nan')
  self.assertFalse(torch.isfinite(m.costs(1.0)[0]['5:1']))
 def test_case6_rejected(self):
  paths=[ROOT/'artifacts/m0_5/topology/case6_shared.json',ROOT/'artifacts/m0_5/matches/case6_shared.json',ROOT/'artifacts/m0_5/coverings/case6_shared.json']
  values=[]
  for path in paths:
   with path.open() as f:values.append(json.load(f))
  with self.assertRaises(ValueError):build(*values)
 def test_training_rejects_ineligible_graph(self):
  bad=dict(self.g);bad['m1_eligible']=False;bad['tree_like']=False
  with self.assertRaises(ValueError):Model(bad)
 def test_invalid_action_graph_rejected(self):
  bad={'states':{'2:0':{'terminal':False,'actions':[]}}}
  with self.assertRaises(ValueError):validate(bad)
 def test_phase_actions_have_no_internal_self_recursion(self):
  for key,state in self.g['states'].items():
   node=int(key.split(':')[0])
   for action in state['actions']:
    self.assertTrue(action['kind']=='pi_inv' or all(child[0]<node for child in action['child_states']))
