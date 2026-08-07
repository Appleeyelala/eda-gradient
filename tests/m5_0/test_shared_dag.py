import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import EClass,ENode,EGraph,ExtractionError,encode,decode
class SharedDag(unittest.TestCase):
 def test_encode_decode(self):
  for a in range(2):
   for b in range(2):self.assertEqual(decode(encode(a,b)),(a,b))
 def test_diamond_is_shared_not_tree_expanded(self):
  d=fixture(0).extract({'a':0,'b':0});m=d.metrics();self.assertEqual(m['shared_node_count'],1);self.assertGreater(m['tree_unfolded_node_count'],m['unique_dag_node_count']);self.assertEqual(len(d.nodes),d.metrics()['reachable_eclass_count'])
 def test_duplicate_and_reachable_choice(self):
  g=fixture(0);self.assertEqual(g.extract({'a':0,'b':1}).topology_hash(),g.extract({'a':1,'b':0}).topology_hash())
  self.assertEqual(g.extract({'a':1,'b':1}).topology_hash(),g.extract({'a':1,'b':0}).topology_hash())
 def test_cycle_rejected_before_netlist(self):
  with self.assertRaisesRegex(ExtractionError,'cycle: a -> a'):fixture(0,cycle=True).extract({'a':0,'b':0})
 def test_phase_and_netlist_single_wire(self):
  d=fixture(1).extract({'a':0,'b':0});v,n=d.verilog('x');self.assertIn('~(pi3)',v);self.assertEqual(n,d.metrics()['unique_dag_node_count']);self.assertEqual(d.topology_hash(),fixture(1).extract({'a':0,'b':0}).topology_hash())
 def test_illegal_child(self):
  g=EGraph('r',[EClass('r',[ENode('AND',(('missing',False),))])])
  with self.assertRaisesRegex(ExtractionError,'illegal child'):g.extract({})
if __name__=='__main__':unittest.main()
