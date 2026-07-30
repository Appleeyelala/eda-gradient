#!/usr/bin/env python3
import argparse,json,re,sys
from pathlib import Path
SUCCESS=re.compile(r'^\s*Networks are equivalent(?: after structural hashing)?\.\s*(?:Time\s*=.*)?$',re.I|re.M)
FAIL=re.compile(r'\b(?:are\s+not\s+equivalent|not\s+equivalent|verification\s+failed|failed|unknown|timeout|cannot\s+read|parse\s+error|syntax\s+error|command\s+error)\b',re.I)
def classify(stdout,stderr,code):
 text=stdout+'\n'+stderr
 if code!=0:return {'status':'error','equivalent':False,'abc_exit_code':code,'matched_success_pattern':None,'matched_failure_pattern':'nonzero exit code'}
 m=FAIL.search(text)
 if m:return {'status':'inequivalent','equivalent':False,'abc_exit_code':code,'matched_success_pattern':None,'matched_failure_pattern':m.group(0)}
 m=SUCCESS.search(text)
 if m:return {'status':'equivalent','equivalent':True,'abc_exit_code':code,'matched_success_pattern':m.group(0),'matched_failure_pattern':None}
 return {'status':'unknown','equivalent':False,'abc_exit_code':code,'matched_success_pattern':None,'matched_failure_pattern':None}
def main():
 p=argparse.ArgumentParser();p.add_argument('stdout');p.add_argument('stderr');p.add_argument('status');p.add_argument('output');a=p.parse_args()
 try:
  for x in (a.stdout,a.stderr,a.status):
   if not Path(x).exists(): raise ValueError('missing input: '+x)
  s=Path(a.stdout).read_text();e=Path(a.stderr).read_text();st=json.loads(Path(a.status).read_text())
  if not (s+e).strip(): raise ValueError('empty combined log')
  r=classify(s,e,int(st['exit_code']))
 except Exception as ex:r={'status':'unknown','equivalent':False,'abc_exit_code':None,'matched_success_pattern':None,'matched_failure_pattern':str(ex)}
 Path(a.output).parent.mkdir(parents=True,exist_ok=True);Path(a.output).write_text(json.dumps(r,indent=2)+'\n')
 return 0 if r['equivalent'] else (1 if r['status']=='inequivalent' else 2)
if __name__=='__main__':sys.exit(main())
