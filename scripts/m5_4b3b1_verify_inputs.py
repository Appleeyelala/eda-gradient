#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
from m5_4b3b_common import *
from m5_4b3b1_common import sha
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve()
 import subprocess; subprocess.run(['python','scripts/m5_4b3b_verify_ground_truth.py','--root',str(r)],cwd=r,check=True)
 lock=json.load(open(r/'artifacts/m5_4b3b/d3_ground_truth_lock.json')); rows=list(csv.DictReader(open(r/'artifacts/m5_4b3b/d3_ground_truth_candidates.csv')))
 checks={'ground_truth_lock':lock['fingerprint']=='7573f2b6a2fe4da2dfe28603d99b371f57df20df578f774fcc59e8e7bd8d4c27','rows':len(rows)==2400,'mapping_complete':all(x['mapping_completed']=='True' for x in rows),'cec':all(x['mapped_cec_passed']=='True' for x in rows),'abc_hash':lock['abc_executable_sha256']=='9d1227b15aa0c650a7249ae114b4a61ae189a9b6d4fbc8e7c511fb564b18e757','library_hash':lock['technology_library_sha256']=='249e5506a82552273e29aab7b1d7409c776dacba079c122b8246177b4e6ec788'}
 out={'status':'passed' if all(checks.values()) else 'failed','checks':checks,'formal_candidates':2400,'area_spread_groups':0};(r/'reports/m5_4b3b1_input_audit.json').write_text(json.dumps(out,indent=2)+'\n')
 if not all(checks.values()):raise SystemExit('input audit failed')
 print(json.dumps(out))
if __name__=='__main__':main()
