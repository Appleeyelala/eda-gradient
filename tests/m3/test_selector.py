import sys,unittest
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m3_topology_selector import soft_cost
class SelectorTests(unittest.TestCase):
 def test_toy_gradient(self):
  l=torch.zeros(3,requires_grad=True);c=torch.tensor([.1,.2,.3]);loss,p=soft_cost(l,c,.05);loss.backward();self.assertTrue(torch.isfinite(l.grad).all());self.assertLess(float(l.grad[0]),float(l.grad[2]))
 def test_equal_cost(self):
  loss,p=soft_cost(torch.zeros(2),torch.tensor([.2,.2]),.05);self.assertAlmostEqual(float(loss),.2);self.assertAlmostEqual(float(p.sum()),1.0)
 def test_one_hot(self):
  loss,_=soft_cost(torch.tensor([-100.,100.]),torch.tensor([.1,.3]),.05);self.assertAlmostEqual(float(loss),.3,places=8)
 def test_finite_difference(self):
  l=torch.tensor([.2,-.1,.4],requires_grad=True);c=torch.tensor([.1,.2,.3]);loss,_=soft_cost(l,c,1.0);loss.backward();eps=1e-6;vals=[]
  for i in range(3):
   x=l.detach().clone();x[i]+=eps;y=l.detach().clone();y[i]-=eps;vals.append(float((soft_cost(x,c,1.0)[0]-soft_cost(y,c,1.0)[0])/(2*eps)))
  self.assertTrue(torch.allclose(l.grad,torch.tensor(vals),rtol=1e-5,atol=1e-7))
if __name__=='__main__':unittest.main()
