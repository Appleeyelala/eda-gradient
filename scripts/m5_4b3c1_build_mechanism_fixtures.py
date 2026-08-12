#!/usr/bin/env python3
import json,subprocess,argparse
from pathlib import Path
from m5_4b3c1_generator_v4 import emit
from m5_4b3b1_common import sha,norm_blif_hash
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();o=r/'artifacts/m5_4b3c1';d=o/'fixtures';d.mkdir(parents=True,exist_ok=True);abc='/home/share/process/abc/abc';rows=[]
 for kind,mins in [('positive_shared_implicant',(1,3,5,7,9)),('positive_reconvergence',(2,3,6,7,10)),('negative_wire_rename',(1,3,5,7,9))]:
  hs=[]
  for c in range(4):
   text=emit(kind,c,mins) if kind.startswith('positive') else emit(kind,0,mins).replace(' q',' qx').replace('qx =','q =').replace('qx;','q;')
   v=d/f'{kind}_{c}.v';v.write_text(text);s2=d/f'{kind}_{c}_s2.blif';s3=d/f'{kind}_{c}_s3.blif';cmd=f'read_verilog {v}; write_blif {s2}; strash; write_blif {s3}'
   q=subprocess.run([abc,'-c',cmd],capture_output=True,text=True,check=True);hs.append(norm_blif_hash(s3))
  rows.append({'fixture':kind,'s3_unique_hashes':len(set(hs)),'positive':kind.startswith('positive'),'passed':len(set(hs))>=2 if kind.startswith('positive') else len(set(hs))==1})
 (o/'mechanism_fixtures.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows));print(json.dumps(rows))
if __name__=='__main__':main()
