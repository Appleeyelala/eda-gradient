import unittest
from scripts.m0_match_verify import verify
class TestMatch(unittest.TestCase):
 def test_legal(self): self.assertTrue(verify(0x8,0x8,2,[0,1],[0,0],0))
 def test_bad_permutation(self): self.assertFalse(verify(0x8,0x8,2,[0,0],[0,0],0))
 def test_bad_input_phase(self): self.assertFalse(verify(0x8,0x8,2,[0,1],[1,0],0))
 def test_bad_output_phase(self): self.assertFalse(verify(0x8,0x8,2,[0,1],[0,0],1))
 def test_bad_function(self): self.assertFalse(verify(0x8,0xe,2,[0,1],[0,0],0))
 def test_bad_arity(self): self.assertFalse(verify(0x8,0x8,2,[0],[0],0))
