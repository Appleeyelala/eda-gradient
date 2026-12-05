#!/usr/bin/env python3
import argparse, csv
from pathlib import Path
from m5_2a_data_baseline_audit import build_split_from_join
p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();root=a.root.resolve()
rows=list(csv.DictReader((root/'reports/m5_2a_candidate_join.csv').open()))
build_split_from_join(root,rows)
