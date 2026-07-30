import json,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]; BIN=ROOT/'build/m0/m0_mapper'; LIB=ROOT/'configs/m0_asap7_subset.genlib'
class TestGeneric(unittest.TestCase):
 def runmap(self,aig,name,out):
  return subprocess.run([BIN,'--input-aiger',aig,'--case-id',name,'--genlib',LIB,'--artifact-root',out,'--mock-verilog',out/'mapped.v'],capture_output=True,text=True)
 def test_missing(self):
  with tempfile.TemporaryDirectory() as d:self.assertNotEqual(self.runmap('/no/such.aig','x',Path(d)).returncode,0)
 def test_same_id_different_input(self):
  with tempfile.TemporaryDirectory() as d:
   d=Path(d);self.assertEqual(self.runmap(ROOT/'artifacts/m0/aiger/case1_and2.aig','novel-id',d/'a').returncode,0);self.assertEqual(self.runmap(ROOT/'artifacts/m0/aiger/case3_and_or.aig','novel-id',d/'b').returncode,0)
   a=json.load(open(d/'a/topology/novel-id.json'));b=json.load(open(d/'b/topology/novel-id.json'));self.assertNotEqual(a['input_sha256'],b['input_sha256']);self.assertNotEqual(a['truth_table_hex'],b['truth_table_hex'])
