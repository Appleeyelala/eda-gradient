import unittest
from scripts.m0_check_cec import classify
class TestCEC(unittest.TestCase):
 def test_success(self):
  self.assertTrue(classify('Networks are equivalent.','',0)['equivalent'])
  self.assertTrue(classify('Networks are equivalent after structural hashing.  Time = 0','',0)['equivalent'])
 def test_negative(self): self.assertFalse(classify('Networks are NOT equivalent.','',0)['equivalent'])
 def test_failed(self): self.assertFalse(classify('Verification failed','',0)['equivalent'])
 def test_exit(self): self.assertFalse(classify('Networks are equivalent.','',1)['equivalent'])
 def test_unknown(self): self.assertEqual(classify('hello','',0)['status'],'unknown')
