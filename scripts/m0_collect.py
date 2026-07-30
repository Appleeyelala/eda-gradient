#!/usr/bin/env python3
import csv,json,re,sys
from pathlib import Path
root=Path(sys.argv[1])
areas={r["cell_name"]:float(r["area"]) for r in csv.DictReader(open(root/"configs/m0_library_manifest.csv"))}
cases=[p.stem for p in sorted((root/"circuits/m0").glob("*.v"))]
rows=[]
for case in cases:
  row={"circuit":case}
  topo=json.load(open(root/f"artifacts/m0_5/topology/{case}.json")); row["original_nodes"]=topo["aig_nodes"]
  row["cut_count"]=json.load(open(root/f"artifacts/m0_5/cuts/{case}.json"))["mapping_candidate_cuts"]
  row["match_count"]=len(json.load(open(root/f"artifacts/m0_5/matches/{case}.json"))["matches"])
  cov=json.load(open(root/f"artifacts/m0_5/coverings/{case}.json")); row["our_dp_area"]=cov["tree_expanded_area"]; row["our_unique_area"]=cov["unique_selected_cell_area"]
  mt=json.load(open(root/f"artifacts/m0_5/mockturtle/{case}.json")); row["mockturtle_area"]=mt["area"]
  for flow in ("fixed","reference"):
    cells={}; total=0.0
    for line in open(root/f"artifacts/m0_5/abc/{case}_{flow}.blif"):
      m=re.match(r"\.gate\s+(\S+)",line)
      if m: cells[m.group(1)]=cells.get(m.group(1),0)+1
    for cell,n in cells.items(): total += areas[cell]*n
    row[f"abc_{flow}_area"]=round(total,12); row[f"abc_{flow}_cells"]=cells
  cecs={}
  for kind in ("fixed","reference","our","mockturtle"):
    p=root/f"artifacts/m0_5/cec/{case}_{kind}.json"
    cecs[kind]=json.load(open(p))["equivalent"]
  row["cec"]=cecs; rows.append(row)
json.dump(rows,open(root/"artifacts/m0_5/results.json","w"),indent=2,sort_keys=True)
print(json.dumps(rows,indent=2))
