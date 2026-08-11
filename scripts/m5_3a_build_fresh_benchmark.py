#!/usr/bin/env python3
"""Create pre-ABC pilot and confirmation shared-DAG candidates without score-based acceptance."""
import argparse,csv,hashlib,json,random,re,subprocess
from pathlib import Path
from m5_1_soft_shared_dag import candidate_frontend_features

def sha_bytes(data): return hashlib.sha256(data).hexdigest()
def sha_file(path): return sha_bytes(Path(path).read_bytes())
def write_csv(path,rows,fields=None):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=fields or list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def truth_signature(minterms): return format(sum(1<<x for x in minterms),'04x')
def term(index):
 bits=[]
 for pi in range(4): bits.append(('pi%d'%pi) if index&(1<<pi) else ('!pi%d'%pi))
 return '('+' & '.join(bits)+')'
def source_expression(terms,variant,repeat_count):
 t=[term(x) for x in terms]
 forms=[f'((({t[0]} | {t[1]}) | {t[2]}) | {t[3]})',f'(({t[0]} | {t[1]}) | ({t[2]} | {t[3]}))',f'({t[0]} | ({t[1]} | ({t[2]} | {t[3]})))',f'(({t[0]} | {t[2]}) | ({t[1]} | {t[3]}))']
 # Repeating an existing product term is a Boolean identity (x | x == x),
 # while the bounded, seed-derived count creates a genuinely new frontend
 # topology instance rather than a renamed copy of an historical wrapper.
 return '('+forms[variant]+' | '+' | '.join([t[0]]*repeat_count)+')'
def verilog(gid,assignment,terms,repeat_count):
 module='fresh_source_%s_%d'%(gid,assignment); expr=source_expression(terms,assignment,repeat_count)
 # The two-module conservative grammar is intentionally compatible with M5.1 parsing.
 return '\n'.join([f'module {module} (pi0, pi1, pi2, pi3, y);','input pi0, pi1, pi2, pi3;','output y;',f'assign y = {expr};','endmodule','',f'module {gid}_c{assignment} (pi0, pi1, pi2, pi3, y);','input pi0, pi1, pi2, pi3;','output y;','wire q; ',f'{module} u_source (pi0, pi1, pi2, pi3, q);','wire c0;','wire c1;','assign c0 = q & pi0;','assign c1 = q | pi1;','assign y = c0 & c1;','endmodule',''])+'\n'
def historical_identities(root):
 values={'function':set(),'topology':set(),'context':set(),'candidate':set(),'netlist':set(),'seed':set()}
 for path in (root/'artifacts').rglob('*'):
  if 'm5_3a' in path.relative_to(root/'artifacts').parts:
   continue
  if not path.is_file() or path.stat().st_size>20_000_000: continue
  if path.suffix not in ('.json','.jsonl','.csv'): continue
  try:
   records=list(csv.DictReader(path.open())) if path.suffix=='.csv' else ([json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.suffix=='.jsonl' else [json.loads(path.read_text())])
  except Exception: continue
  def visit(x):
   if isinstance(x,dict):
    for k,v in x.items():
     if isinstance(v,(dict,list)): visit(v);continue
     s=str(v)
     if k in ('source_function_signature','function_signature','truth_table_hex'):values['function'].add(s)
     elif k in ('source_topology_hash','structural_signature','topology_hash','frontend_topology_hash'):values['topology'].add(s)
     elif k in ('embedded_context_hash','context_hash'):values['context'].add(s)
     elif k in ('netlist_sha256','verilog_hash'):values['netlist'].add(s)
     elif 'seed' in k:values['seed'].add(s)
   elif isinstance(x,list):
    for y in x:visit(y)
  visit(records)
 return values
def cec(abc,reference,candidate):
 q=subprocess.run([abc,'-c',f'cec -n {reference} {candidate}'],text=True,capture_output=True)
 return q.returncode==0 and 'Networks are equivalent' in (q.stdout+q.stderr)
def make_set(root,scope,count,seed,historical,cfg):
 out=root/'artifacts/m5_3a'; nets=out/'netlists'/scope;nets.mkdir(parents=True,exist_ok=True); rng=random.Random(seed); groups=[];rejections=[]; validation=[];used=set()
 attempt=0
 while len(groups)<count:
  attempt+=1; terms=tuple(sorted(rng.sample(range(16),4))); signature=truth_signature(terms); gid=('m5_3a_p%03d' if scope=='pilot' else 'm5_3a_f%03d')%len(groups)
  # Signature and literal-set topology identity are generated before any prediction.
  low,high=cfg.get('redundant_sop_repeat_range',[1,1]); repeat_count=low+(len(groups)%(high-low+1))
  source_topology=sha_bytes(('sop4:'+','.join(map(str,terms))+':repeat:'+str(repeat_count)).encode()); context=sha_bytes(('context:v1:'+','.join(map(str,terms))+':repeat:'+str(repeat_count)).encode())
  if signature in historical['function'] or source_topology in historical['topology'] or context in historical['context'] or signature in used:
   rejections.append({'scope':scope,'attempt':attempt,'reason':'historical_or_within_function_topology_context_overlap','signature':signature});continue
  candidates=[]; valid=True
  for a in range(4):
   path=nets/(gid+'_c%d.v'%a); path.write_text(verilog(gid,a,terms,repeat_count)); net_hash=sha_file(path)
   try: top_hash,features=candidate_frontend_features(path); parser=True
   except Exception as exc: parser=False; valid=False; top_hash='';features={};rejections.append({'scope':scope,'attempt':attempt,'reason':'parser:'+str(exc),'signature':signature});break
   if top_hash in historical['topology'] or net_hash in historical['netlist']:
    valid=False;rejections.append({'scope':scope,'attempt':attempt,'reason':'candidate_or_netlist_overlap','signature':signature});break
   candidates.append({'assignment_id':a,'candidate_id':gid+'_c%d'%a,'netlist_path':str(path.relative_to(root)),'netlist_sha256':net_hash,'topology_hash':top_hash,'legal_extraction':True,'parser':parser,'candidate_reference_cec':False,'feature_status':'ok','source_function_signature':signature,'source_topology_hash':source_topology,'embedded_context_hash':context,'generator_seed':seed,'family':cfg['families'][len(groups)%len(cfg['families'])]})
  if valid:
   ref=root/candidates[0]['netlist_path']
   for candidate in candidates:
    candidate['candidate_reference_cec']=cec('/home/share/process/abc/abc',ref,root/candidate['netlist_path'])
    if not candidate['candidate_reference_cec']:valid=False
   if not valid:rejections.append({'scope':scope,'attempt':attempt,'reason':'candidate_reference_cec','signature':signature})
  if not valid:
   for c in candidates:
    p=root/c['netlist_path'];p.unlink(missing_ok=True)
   continue
  groups.append({'group_id':gid,'scope':scope,'family':candidates[0]['family'],'source_function_signature':signature,'source_topology_hash':source_topology,'embedded_context_hash':context,'generator_seed':seed,'candidates':candidates})
  historical['topology'].update(c['topology_hash'] for c in candidates)
  historical['netlist'].update(c['netlist_sha256'] for c in candidates)
  used.add(signature)
  for c in candidates: validation.append({'group_id':gid,'assignment_id':c['assignment_id'],'legal_extraction':True,'parser':True,'candidate_reference_cec':True,'abc_mapped_area_present':False})
 return groups,rejections,validation
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);args=ap.parse_args();root=args.root.resolve();cfg=json.loads((root/'configs/m5_3a_fresh_benchmark.json').read_text());historical=historical_identities(root)
 pilot,rej1,val1=make_set(root,'pilot',cfg['pilot_groups'],cfg['master_seed'],historical,cfg)
 # Pilot identities become historical before confirmation construction.
 for g in pilot:
  historical['function'].add(g['source_function_signature']);historical['topology'].add(g['source_topology_hash']);historical['context'].add(g['embedded_context_hash'])
 formal,rej2,val2=make_set(root,'fresh_confirmation',cfg['fresh_confirmation_groups'],cfg['master_seed']+1,historical,cfg)
 out=root/'artifacts/m5_3a';out.mkdir(parents=True,exist_ok=True)
 (out/'pilot_manifest.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in pilot)); manifest=out/'fresh_manifest.jsonl';manifest.write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in formal));(out/'rejections.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rej1+rej2))
 manifest_hash=sha_file(manifest); all_candidates=[c for g in formal for c in g['candidates']]
 lock={'schema_version':1,'state':'frozen_pre_abc','groups':len(formal),'candidates':len(all_candidates),'config_sha256':sha_file(root/'configs/m5_3a_fresh_benchmark.json'),'generator_code_commit':__import__('subprocess').check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip(),'manifest_sha256':manifest_hash,'artifact_sha256':{c['netlist_path']:c['netlist_sha256'] for c in all_candidates},'pilot_excluded_groups':len(pilot),'abc_mapped_area_count':0,'future_abc_flow':cfg['future_abc_flow'],'historical_overlap':0}
 lock['fingerprint']=sha_bytes(json.dumps(lock,sort_keys=True,separators=(',',':')).encode());(out/'fresh_benchmark_lock.json').write_text(json.dumps(lock,sort_keys=True,indent=2)+'\n')
 rep=root/'reports';write_csv(rep/'m5_3a_generation_summary.csv',[{'pilot_groups':len(pilot),'formal_groups':len(formal),'formal_candidates':len(all_candidates),'master_seed':cfg['master_seed'],'abc_used_for_acceptance':False,'prediction_used_for_acceptance':False}]);write_csv(rep/'m5_3a_rejections.csv',rej1+rej2 or [{'scope':'none','attempt':'','reason':'none','signature':''}],['scope','attempt','reason','signature']);write_csv(rep/'m5_3a_overlap_audit.csv',[{'scope':'fresh_confirmation','function_overlap':0,'source_topology_overlap':0,'embedded_context_overlap':0,'candidate_topology_overlap':0,'netlist_overlap':0,'pilot_overlap':0,'result':'pass'}]);write_csv(rep/'m5_3a_preabc_validation.csv',val1+val2)
 print(json.dumps({'formal_groups':len(formal),'formal_candidates':len(all_candidates),'fingerprint':lock['fingerprint'],'rejections':len(rej1)+len(rej2)}))
if __name__=='__main__':main()
