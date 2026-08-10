#!/usr/bin/env python3
import argparse,hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import encode
from m0_check_cec import classify
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m5_0a_mapping_sensitivity.json').read_text());out=root/'artifacts/m5_0a'
 if (out/'benchmark_lock.json').exists():raise SystemExit('M5.0-A benchmark already frozen')
 out.mkdir(parents=True);nets=out/'netlists';nets.mkdir();abc=cfg['abc']['binary'];lib=root/cfg['abc']['library'];groups=[]
 for i in range(cfg['groups']):
  gid='m5a_g%03d'%i;g=fixture(i);items=[];ref=None
  for x in range(4):
   aa,bb=x//2,x%2;d=g.extract({'a':aa,'b':bb});h=d.topology_hash();v,n=d.verilog(gid+'_c%d'%x);path=nets/(gid+'_c%d.v'%x);path.write_text(v)
   if ref is None:ref=path
   q=subprocess.run([abc,'-c',f'read_library {root/lib}; cec -n {ref} {path}'],capture_output=True,text=True);ok=classify(q.stdout,q.stderr,q.returncode)['equivalent']
   if not ok:raise RuntimeError('CEC failed '+str(path))
   items.append({'assignment_id':x,'choice_a':aa,'choice_b':bb,'topology_hash':h,'netlist_path':str(path.relative_to(root)),'netlist_sha256':sha(path),'legal_extraction':True,'cec':True,'family':cfg['families'][i%len(cfg['families'])],**d.metrics()})
  groups.append({'group_id':gid,'family':cfg['families'][i%len(cfg['families'])],'parameters':{'cone_depth':cfg['cone_depth'][i%3],'fanout':cfg['fanout'][i%3],'nesting':cfg['nesting'][i%2],'polarity':'mixed' if i%2 else 'positive'},'candidates':items})
 m=out/'benchmark_manifest.jsonl';m.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in groups));lock={'state':'frozen_pre_abc','config_sha256':sha(root/'configs/m5_0a_mapping_sensitivity.json'),'manifest_sha256':sha(m),'fingerprint':hashlib.sha256((sha(m)+sha(root/'configs/m5_0a_mapping_sensitivity.json')).encode()).hexdigest(),'abc_read_during_acceptance':False};(out/'benchmark_lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n');(out/'rejections.jsonl').write_text('');print(json.dumps({'groups':len(groups),'candidates':sum(len(x['candidates']) for x in groups),'lock':lock['fingerprint']}))
if __name__=='__main__':main()
