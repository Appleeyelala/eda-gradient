#!/usr/bin/env python3
import argparse,json
from pathlib import Path
from m5_4b3a1_generator_v3 import generate

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve();cfg=json.loads((root/'configs/m5_4b3a1_generator_v3_qualification.json').read_text()); accepted,rejections,progress=generate(root,cfg); print(json.dumps({'accepted_groups':len(accepted),'candidates':sum(len(g['candidates']) for g in accepted),'rejections':len(rejections),'last_progress':progress[-1]}))
if __name__=='__main__': main()
