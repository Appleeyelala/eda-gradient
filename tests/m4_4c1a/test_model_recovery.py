import json, subprocess, sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'scripts'))
from m4_4c1a_model_recovery import bundle_hash, lineage_hash, parameter_hash
class ModelRecovery(unittest.TestCase):
 def setUp(self):
  self.model={'features':['proxy_action_area','inversion_edges','depth'],'target':'absolute','alpha':1.0,'scaler_mean':[1.,2.,3.],'scaler_scale':[2.,3.,4.],'coef':[.1,.2,.3],'intercept':.4}
 def test_parameter_hash_canonical_and_sensitive(self):
  self.assertEqual(parameter_hash(self.model),parameter_hash(dict(reversed(list(self.model.items())))))
  with_metadata=dict(self.model);with_metadata['path']='/tmp/not-a-model';with_metadata['timestamp']='2099-01-01T00:00:00Z';self.assertEqual(parameter_hash(self.model),parameter_hash(with_metadata))
  changed=dict(self.model);changed['coef']=[.1,.2,.31];self.assertNotEqual(parameter_hash(self.model),parameter_hash(changed))
  changed=dict(self.model);changed['features']=list(reversed(changed['features']));self.assertNotEqual(parameter_hash(self.model),parameter_hash(changed))
  changed=dict(self.model);changed['scaler_scale']=[2.,3.,5.];self.assertNotEqual(parameter_hash(self.model),parameter_hash(changed))
 def test_lineage_and_bundle_sensitive(self):
  rows=[{'group_id':'g','candidate_id':'c0','choice':0,'proxy_action_area':.1,'inversion_edges':1.,'depth':2.,'abc':.5},{'group_id':'g','candidate_id':'c1','choice':1,'proxy_action_area':.2,'inversion_edges':2.,'depth':3.,'abc':.6}]
  h=lineage_hash(rows,self.model['features']);self.assertNotEqual(h,lineage_hash(list(reversed(rows)),self.model['features']));self.assertNotEqual(bundle_hash('a',h,'c','d'),bundle_hash('a',h,'x','d'))
 def test_canonical_freeze_after_authorized_c1_consumption(self):
  p=subprocess.run([sys.executable,str(ROOT/'scripts/m4_4c1a_verify_freeze.py'),'--root',str(ROOT),'--allow-consumed-c1'],capture_output=True,text=True);self.assertEqual(p.returncode,0,p.stderr+p.stdout)
  x=json.loads((ROOT/'artifacts/m4_4c1a/canonical_freeze.json').read_text());self.assertEqual(x['route'],'three_unrecoverable_legacy_artifact');self.assertNotEqual(x['legacy_expected_model_hash'],x['legacy_reconstructed_model_hash'])
  out=ROOT/'artifacts/m4_4c1';self.assertTrue((out/'prediction_lock.json').exists());self.assertTrue((out/'replication_mapping.csv').exists())
 def test_legacy_hash_not_replaced_and_negative_cec(self):
  x=json.loads((ROOT/'artifacts/m4_4c1a/hash_migration.json').read_text());self.assertEqual(x['legacy_hash'],'2e8322e8f1546cfed2439fd2ce3df47531155e43a9a209ec08094ce2c203a927');self.assertFalse(x['numeric_equivalence_proven'])
  self.assertFalse(json.loads((ROOT/'artifacts/m0_5/cec_negative_result.json').read_text())['equivalent'])
if __name__=='__main__':unittest.main()
