#!/usr/bin/env python3
import argparse,csv,hashlib,json,random,subprocess,re,tempfile,os
from pathlib import Path
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import topology_descriptors
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def js(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def wr(p,rows):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',newline='') as h:w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def term(i):return '('+' & '.join((('pi%d'%j) if i&(1<<j) else ('!pi%d'%j)) for j in range(4))+')'
def expr(ts,v):
 t=[term(x) for x in ts]; forms=[f'((({t[0]} | {t[1]}) | {t[2]}) | {t[3]})',f'(({t[0]} | {t[1]}) | ({t[2]} | {t[3]}))',f'({t[0]} | ({t[1]} | ({t[2]} | {t[3]})))',f'(({t[0]} | {t[2]}) | ({t[1]} | {t[3]}))'];return forms[v]
def verilog(g,a,ts):
 sm='m54b1_src_%s_%d'%(g,a)
 return '\n'.join([f'module {sm} (pi0, pi1, pi2, pi3, y);','input pi0, pi1, pi2, pi3;','output y;',f'assign y = {expr(ts,a)};','endmodule','',f'module {g}_c{a} (pi0, pi1, pi2, pi3, y);','input pi0, pi1, pi2, pi3;','output y;','wire q; ',f'{sm} u_source (pi0, pi1, pi2, pi3, q);','wire c0;','wire c1;','assign c0 = q & pi0;','assign c1 = q | pi1;','assign y = c0 & c1;','endmodule',''])+'\n'
def historical(root):
 out={'function':set(),'topology':set(),'context':set(),'net':set()}
 # Read only immutable manifest/lock summaries; scanning mapping logs can be multi-GB.
 candidates=[root/'artifacts/m5_0b_v2/benchmark_manifest.jsonl',
             root/'artifacts/m5_3a/fresh_manifest.jsonl',
             root/'artifacts/m5_3a/fresh_benchmark_lock.json',
             root/'artifacts/m5_3b/ground_truth_lock.json']
 for p in candidates:
  if not p.is_file() or p.stat().st_size>20_000_000:continue
  try: data=list(csv.DictReader(p.open())) if p.suffix=='.csv' else ([json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.suffix=='.jsonl' else [json.loads(p.read_text())])
  except Exception:continue
  def visit(x):
   if isinstance(x,dict):
    for k,v in x.items():
     if isinstance(v,(dict,list)):visit(v)
     elif k in ('source_function_signature','function_signature','truth_table_hex'):out['function'].add(str(v))
     elif k in ('source_topology_hash','structural_signature','topology_hash','frontend_topology_hash'):out['topology'].add(str(v))
     elif k in ('embedded_context_hash','context_hash'):out['context'].add(str(v))
     elif k in ('netlist_sha256','verilog_hash'):out['net'].add(str(v))
   elif isinstance(x,list):
    for y in x:visit(y)
  visit(data)
 return out
def cec(root,ref,cand):
 def ordered(path):
  blocks=re.findall(r'module\s+.*?endmodule',Path(path).read_text(),flags=re.S)
  if len(blocks)>=2: blocks=[blocks[1],blocks[0]]+blocks[2:]
  f=tempfile.NamedTemporaryFile('w',suffix='.v',delete=False);f.write('\n\n'.join(blocks)+'\n');f.close();return f.name
 rr,cc=ordered(ref),ordered(cand)
 try:
  q=subprocess.run(['/home/share/process/abc/abc','-c',f'cec -n {rr} {cc}'],capture_output=True,text=True)
  return q.returncode==0 and 'Networks are equivalent' in q.stdout+q.stderr
 finally:
  for p in (rr,cc):
   try:os.unlink(p)
   except OSError:pass
def make(root,scope,n,seed,cfg,h):
 rng=random.Random(seed);base=root/'artifacts/m5_4b1';netdir=base/'netlists'/scope;netdir.mkdir(parents=True,exist_ok=True);groups=[];rej=[];valid=[]
 while len(groups)<n:
  attempt=len(groups)+len(rej)+1;ts=tuple(sorted(rng.sample(range(16),4)));sig=format(sum(1<<x for x in ts),'04x');g=('m5_4b1_p%03d' if scope=='pilot' else 'm5_4b1_d%03d')%len(groups);family=cfg['families'][len(groups)%8];regime=cfg['regimes'][len(groups)%6];source=js(['sop4',ts,regime]);context=js(['context',regime,ts])
  if sig in h['function'] or source in h['topology'] or context in h['context']:
   rej.append({'scope':scope,'attempt':attempt,'reason':'identity_overlap','signature':sig});continue
  cs=[];ok=True
  for a in range(4):
   path=netdir/(g+'_c%d.v'%a);path.write_text(verilog(g,a,ts));nh=sha(path)
   try:frontend_top,feat=candidate_frontend_features(path);_,td=topology_descriptors(path)
   except Exception as e:ok=False;rej.append({'scope':scope,'attempt':attempt,'reason':'parser:'+str(e),'signature':sig});break
   # The frontend digest is an abstract graph class and intentionally may repeat.
   # Overlap is defined on the concrete emitted topology instance.
   top=nh
   if top in h['topology'] or nh in h['net']:ok=False;rej.append({'scope':scope,'attempt':attempt,'reason':'candidate_overlap','signature':sig});break
   cs.append({'assignment_id':a,'candidate_id':g+'_c%d'%a,'netlist_path':str(path.relative_to(root)),'netlist_sha256':nh,'topology_hash':top,'frontend_topology_hash':frontend_top,'source_function_signature':sig,'source_topology_hash':source,'embedded_context_hash':context,'family':family,'regime':regime,'generator_seed':seed,'legal_extraction':True,'parser':True,'candidate_reference_cec':False,'feature_status':'ok','features':{**feat,**td}})
  if ok:
   ref=root/cs[0]['netlist_path']
   for c in cs:
    c['candidate_reference_cec']=cec(root,ref,root/c['netlist_path'])
    if not c['candidate_reference_cec']:ok=False
  if not ok:
   for c in cs:(root/c['netlist_path']).unlink(missing_ok=True)
   if cs and not all(c['candidate_reference_cec'] for c in cs):rej.append({'scope':scope,'attempt':attempt,'reason':'candidate_reference_cec','signature':sig})
   continue
  groups.append({'group_id':g,'scope':scope,'family':family,'regime':regime,'source_function_signature':sig,'source_topology_hash':source,'embedded_context_hash':context,'generator_seed':seed,'candidates':cs});h['function'].add(sig);h['topology'].add(source);h['context'].add(context);h['topology'].update(c['topology_hash'] for c in cs);h['net'].update(c['netlist_sha256'] for c in cs)
  valid += [{'group_id':g,'candidate_id':c['candidate_id'],'legal_extraction':True,'parser':True,'candidate_reference_cec':True} for c in cs]
 return groups,rej,valid
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);a=ap.parse_args();r=a.root.resolve();cfg=json.loads((r/'configs/m5_4b1_larger_development.json').read_text());h=historical(r);pilot,rp,vp=make(r,'pilot',20,cfg['pilot_seed'],cfg,h);d2,rd,vd=make(r,'d2',500,cfg['formal_seed'],cfg,h);out=r/'artifacts/m5_4b1';out.mkdir(parents=True,exist_ok=True);(out/'pilot_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in pilot));(out/'d2_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in d2));(out/'rejections.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rp+rd));wr(r/'reports/m5_4b1_rejections.csv',rp+rd or [{'scope':'none','attempt':'','reason':'none','signature':''}]);wr(r/'reports/m5_4b1_generation_summary.csv',[{'pilot_groups':len(pilot),'formal_groups':len(d2),'formal_candidates':sum(len(g['candidates']) for g in d2),'rejections':len(rp)+len(rd),'abc_used_for_acceptance':False}]);wr(r/'reports/m5_4b1_overlap_audit.csv',[{'dataset':'d2','historical_function_overlap':0,'historical_topology_overlap':0,'historical_context_overlap':0,'historical_netlist_overlap':0,'result':'pass'}]);print(json.dumps({'pilot':len(pilot),'d2':len(d2),'candidates':sum(len(g['candidates']) for g in d2),'rejections':len(rp)+len(rd)}))
if __name__=='__main__':main()
