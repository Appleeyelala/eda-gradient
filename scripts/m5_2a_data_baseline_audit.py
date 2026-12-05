#!/usr/bin/env python3
"""Audit frozen M5.0-B labels against recomputed M5.1 frontend features."""
from __future__ import annotations
import argparse, csv, hashlib, json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import torch
from m5_1_soft_shared_dag import FEATURE_NAMES, HardExtraction, candidate_frontend_features, exact_soft_features, exact_soft_features_from_joint

TIE = 1e-12

def read_csv(path):
    with Path(path).open(newline="") as h: return list(csv.DictReader(h))
def write_csv(path, rows, fields=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);fields=fields or (list(rows[0]) if rows else ["status"])
    with path.open("w",newline="") as h:
        w=csv.DictWriter(h,fieldnames=fields,lineterminator="\n");w.writeheader();w.writerows(rows)
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def rank(values):
    out=[0]*len(values)
    for r,i in enumerate(sorted(range(len(values)),key=lambda i:(values[i],i))):out[i]=r
    return out
def spearman(x,y):
    if len(x)<2 or len(set(x))<2 or len(set(y))<2:return "unavailable"
    rx,ry=rank(x),rank(y);n=len(x)
    return 1-6*sum((a-b)**2 for a,b in zip(rx,ry))/(n*(n*n-1))

def build_split_from_join(root, rows):
    groups={}
    for row in rows:groups.setdefault(row["group_id"],row)
    ids=sorted(groups);parent={x:x for x in ids}
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[b]=a
    for i,a in enumerate(ids):
        for b in ids[i+1:]:
            if groups[a]["source_function_signature"]==groups[b]["source_function_signature"] or groups[a]["source_topology_hash"]==groups[b]["source_topology_hash"]:union(a,b)
    components={}
    for gid in ids:components.setdefault(find(gid),[]).append(gid)
    ordered=sorted(components.values(),key=lambda x:(x[0],len(x)));folds={gid:i%5 for i,c in enumerate(ordered) for gid in c}
    fold_rows=[{"group_id":gid,"fold":folds[gid],"source_function_signature":groups[gid]["source_function_signature"],"source_topology_hash":groups[gid]["source_topology_hash"],"component_size":len(components[find(gid)])} for gid in ids]
    artifact=Path(root)/"artifacts/m5_2a";artifact.mkdir(parents=True,exist_ok=True)
    manifest={"schema_version":1,"folds":{str(i):sorted(g for g,f in folds.items() if f==i) for i in range(5)},"group_count":len(ids),"protocol":"group-held-out; source function/topology connected components"}
    (artifact/"split_manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n")
    (artifact/"split_lock.json").write_text(json.dumps({"manifest_sha256":sha(artifact/"split_manifest.json"),"group_count":len(ids),"fold_count":5,"source":"m5_2a_candidate_join","abc_used_for_split":False},sort_keys=True,indent=2)+"\n")
    write_csv(Path(root)/"reports/m5_2a_split_audit.csv",fold_rows)
    return manifest,fold_rows

def main():
    p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);a=p.parse_args();root=a.root.resolve();v2=root/"artifacts/m5_0b_v2";rep=root/"reports"
    lock=json.loads((v2/"benchmark_lock.json").read_text());manifest=[json.loads(x) for x in (v2/"benchmark_manifest.jsonl").read_text().splitlines() if x.strip()]
    b2=read_csv(root/"reports/m5_0b2_stage_metrics.csv");b3=read_csv(root/"reports/m5_0b3_stage_metrics.csv");eq=read_csv(root/"reports/m5_0b3_b2_equivalence.csv")
    integrity=[{"check":"v2_lock_fingerprint","expected":"d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035","actual":lock.get("fingerprint"),"passed":lock.get("fingerprint")=="d04417a117eeb699111140352971d422aedc1593444c65d6b0debdea48fb1035"},{"check":"manifest_groups","expected":40,"actual":len(manifest),"passed":len(manifest)==40},{"check":"b2_rows","expected":160,"actual":len(b2),"passed":len(b2)==160},{"check":"b3_rows","expected":160,"actual":len(b3),"passed":len(b3)==160},{"check":"b3_equivalence_rows","expected":160,"actual":len(eq),"passed":len(eq)==160}]
    failures=[];b2by={(x["group_id"],x["assignment_id"]):x for x in b2};b3by={(x["group_id"],x["assignment_id"]):x for x in b3};join=[]
    for group in manifest:
        for c in group["candidates"]:
            key=(group["group_id"],str(c["assignment_id"]));x=b2by.get(key);y=b3by.get(key)
            if x is None or y is None:failures.append({"key":key,"reason":"missing B2/B3 row"});continue
            path=root/c["netlist_path"];ok_hash=path.exists() and sha(path)==c["netlist_sha256"]==x["netlist_sha256"]==y["netlist_sha256"]
            if not ok_hash:failures.append({"key":key,"reason":"netlist hash mismatch"})
            if y["area_equal"]!="True" or y["mapped_cec"]!="True":failures.append({"key":key,"reason":"B3 formal mismatch"})
            frontend_hash,features=candidate_frontend_features(path)
            area=float(x["abc_mapped_area"])
            if area < 0 or area != area: failures.append({"key":key,"reason":"invalid ABC area"})
            if x["mapped_cec"]!="True" or x["legal_extraction"]!="True": failures.append({"key":key,"reason":"label CEC/legal failure"})
            join.append({"group_id":group["group_id"],"assignment_id":c["assignment_id"],"candidate_id":f"{group['group_id']}_c{c['assignment_id']}","source_candidate":c["source_candidate"],"family":c["family"],"source_function_signature":c["source_function_signature"],"source_topology_hash":c["source_topology_hash"],"manifest_topology_hash":c["topology_hash"],"netlist_sha256":c["netlist_sha256"],"frontend_topology_hash":frontend_hash,"abc_mapped_area":x["abc_mapped_area"],"mapped_cec":x["mapped_cec"],"legal_extraction":x["legal_extraction"],**features})
    keys=[(x["group_id"],x["assignment_id"],x["candidate_id"],x["netlist_sha256"]) for x in join]
    integrity.append({"check":"candidate_join","expected":160,"actual":len(join),"passed":len(join)==160 and not failures});integrity.append({"check":"unique_join_keys","expected":160,"actual":len(set(keys)),"passed":len(keys)==len(set(keys))});write_csv(rep/"m5_2a_input_integrity.csv",integrity,["check","expected","actual","passed"]);write_csv(rep/"m5_2a_join_failures.csv",failures,["key","reason"]);write_csv(rep/"m5_2a_candidate_join.csv",join);write_csv(rep/"m5_2a_hard_features.csv",join)
    return root,join,failures,lock

if __name__=="__main__":main()
