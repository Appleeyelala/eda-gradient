#!/usr/bin/env python3
"""Build and lock a fresh pre-ABC 2x2 tree-like benchmark.

Acceptance is deliberately structural/CEC-only.  No ABC or proxy value is read
by this program, so its manifest is safe to freeze before mapping.
"""
import argparse, csv, hashlib, json, random, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m0_check_cec import classify
from m2_common import sha256_file
from m2_generate_topologies import aag_metadata, compile_aag, evaluate, neg, var, binary, truth_table, verilog_expr

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def assoc(op, terms, shape):
    if len(terms) == 1: return terms[0]
    if shape == "left":
        r=terms[0]
        for x in terms[1:]: r=binary(op,r,x)
        return r
    if shape == "right":
        r=terms[-1]
        for x in reversed(terms[:-1]): r=binary(op,x,r)
        return r
    mid=len(terms)//2
    return binary(op,assoc(op,terms[:mid],shape),assoc(op,terms[mid:],shape))

def lit(index, invert): return neg(var(index)) if invert else var(index)

def variants(seed, attempt, n):
    """Two independent association rewrites, giving a real 2x2 table."""
    rng=random.Random((seed << 16) ^ attempt)
    bits=[rng.randrange(2) for _ in range(n)]
    xs=[lit(i,bits[i]) for i in range(n)]
    # Both arms consume disjoint PIs, retaining a tree-shaped AIG after lowering.
    left=[xs[i] for i in range(2, 2+(n-2)//2)]
    right=[xs[i] for i in range(2+(n-2)//2,n)]
    if len(left)<3 or len(right)<3: raise ValueError("input range too small")
    result=[]
    for a, ashape in enumerate(("left","balanced")):
        for b, bshape in enumerate(("right","balanced")):
            arm_a=binary("a",xs[0],assoc("o",left,ashape))
            arm_b=binary("a",xs[1],assoc("a",right,bshape))
            result.append(((a,b), binary("o",arm_a,arm_b)))
    return result

def ast_metrics(expr):
    nodes=[]
    def walk(x, depth=0):
        if x[0]=="v": return depth, 0, 0
        if x[0]=="n":
            d,n,i=walk(x[1],depth); return d,n,i+1
        ld,ln,li=walk(x[1],depth+1); rd,rn,ri=walk(x[2],depth+1)
        return max(ld,rd),ln+rn+1,li+ri
    return walk(expr)

def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(x,sort_keys=True)+"\n" for x in rows))

def cec(abc, library, reference, candidate):
    p=subprocess.run([str(abc),"-c",f"read_library {library}; cec -n {reference} {candidate}"],capture_output=True,text=True)
    return classify(p.stdout,p.stderr,p.returncode), p

def legacy_sets(root):
    functions=set(); topologies=set()
    p=root/"artifacts/m2/candidates.csv"
    if p.exists():
        for r in csv.DictReader(p.open()):
            functions.add((r.get("pi_count"),r.get("truth_table_hex")))
            if r.get("structural_signature"): topologies.add(r["structural_signature"])
    return functions,topologies

def make_group(root, out, split, ordinal, config, legacy_fn, legacy_top, used_fn, used_top, run_cec=True):
    base=config["master_seed"] + config["split_seeds"][split] + ordinal*104729
    nmin,nmax=config["inputs"]["min"],config["inputs"]["max"]
    rejections=[]
    for attempt in range(config["retry"]["max_attempts_per_group"]):
        rng=random.Random(base+attempt); n=rng.randint(nmin,nmax); table=variants(base,attempt,n)
        ref_truth=truth_table(table[0][1],n); fid=digest({"pi_count":n,"truth_table_hex":ref_truth})
        gid=f"{split}_g{ordinal:03d}"; reasons=[]
        if (str(n),ref_truth) in legacy_fn: reasons.append("legacy_function_signature_overlap")
        if fid in used_fn: reasons.append("cross_split_function_signature_overlap")
        records=[]; signatures=[]
        for choice,expr in table:
            cid=f"{gid}_c{choice[0]}{choice[1]}"; aag=compile_aag(expr,n); meta=aag_metadata(aag); depth,nodes,inv=ast_metrics(expr)
            if not meta["tree_like"]: reasons.append("not_tree_like")
            if truth_table(expr,n)!=ref_truth: reasons.append("truth_table_mismatch")
            if meta["structural_signature"] in legacy_top: reasons.append("legacy_topology_overlap")
            if meta["structural_signature"] in used_top: reasons.append("cross_split_topology_overlap")
            records.append((choice,cid,expr,aag,meta,depth,nodes,inv)); signatures.append(meta["structural_signature"])
        if len(set(signatures))<2: reasons.append("topology_not_diverse")
        if len({(x[5],x[6],x[7]) for x in records})<2: reasons.append("no_preregistered_feature_variation")
        lo,hi=config["topology"]["min_aig_nodes"],config["topology"]["max_aig_nodes"]
        if any(not(lo<=x[4]["aig_nodes"]<=hi) for x in records): reasons.append("node_range")
        if reasons:
            rejections.append({"split":split,"ordinal":ordinal,"attempt":attempt,"group_id":gid,"reasons":";".join(sorted(set(reasons))),"abc_read":False})
            continue
        groupdir=out/"groups"/gid; groupdir.mkdir(parents=True,exist_ok=True)
        candidates=[]
        for choice,cid,expr,aag,meta,depth,nodes,inv in records:
            ap=groupdir/f"{cid}.aag"; vp=groupdir/f"{cid}.v"; ap.write_text(aag)
            ports=", ".join([f"pi{i}" for i in range(n)]+["y"])
            vp.write_text(f"module {cid} ( {ports} );\n  input {', '.join(f'pi{i}' for i in range(n))};\n  output y;\n  assign y = {verilog_expr(expr)};\nendmodule\n")
            candidates.append({"candidate_id":cid,"choice_a":choice[0],"choice_b":choice[1],"selector_choice":f"{choice[0]},{choice[1]}","aag_path":str(ap.relative_to(root)),"verilog_path":str(vp.relative_to(root)),"topology_hash":meta["structural_signature"],"aag_sha256":sha256_file(ap),"verilog_sha256":sha256_file(vp),"aig_nodes":meta["aig_nodes"],"depth":depth,"inversion_edges":inv,"tree_like":meta["tree_like"],"legal_extraction":True})
        ref=groupdir/f"{candidates[0]['candidate_id']}.v"; cec_rows=[]
        if run_cec:
            for c in candidates:
                decision,_=cec(config["abc"]["binary"],root/config["paths"]["library"],ref,root/c["verilog_path"])
                c["cec"] = bool(decision["equivalent"]); cec_rows.append(decision)
                if not c["cec"]: raise RuntimeError(f"frozen candidate CEC failed: {c['candidate_id']}: {decision}")
        else:
            for c in candidates: c["cec"]=None
        egraph={"schema_version":1,"egraph_id":gid,"root_eclass":f"{gid}:root","acyclic":True,"tree_like":True,"selectable_internal_eclasses":2,"alternatives_per_eclass":2,"extraction_table":{c["selector_choice"]:c["candidate_id"] for c in candidates},"reference_candidate":candidates[0]["candidate_id"],"provenance":"fresh strict-equivalent tree-like hard candidates"}
        ep=groupdir/f"{gid}.egraph.json"; ep.write_text(json.dumps(egraph,indent=2,sort_keys=True)+"\n")
        used_fn.add(fid); used_top.update(signatures)
        return {"group_id":gid,"split":split,"ordinal":ordinal,"generator_seed":base,"generator_parameter_fingerprint":digest({"seed":base,"n":n,"attempt":attempt}),"function_signature":fid,"truth_table_hex":ref_truth,"pi_count":n,"reference_candidate":candidates[0]["candidate_id"],"egraph_path":str(ep.relative_to(root)),"candidates":candidates,"cec_all":all(c["cec"] for c in candidates) if run_cec else None,"attempt":attempt},rejections
    raise RuntimeError(f"retry budget exhausted for {split} ordinal {ordinal}: {rejections[-3:]}")

def lock(root, out, config, groups):
    lines=[]
    for g in groups:
        for c in g["candidates"]:
            for key in ("aag_path","verilog_path"):
                p=root/c[key]; lines.append({"path":c[key],"sha256":sha256_file(p)})
        lines.append({"path":g["egraph_path"],"sha256":sha256_file(root/g["egraph_path"])})
    lines.sort(key=lambda x:x["path"])
    config_hash=sha256_file(root/"configs/m4_4b1_benchmark.json")
    manifest_hash=sha256_file(out/"benchmark_manifest.jsonl")
    payload={"schema_version":1,"state":"frozen_pre_abc","config_sha256":config_hash,"manifest_sha256":manifest_hash,"artifacts":lines,"fingerprint":digest({"config":config_hash,"manifest":manifest_hash,"artifacts":lines}),"final_test_mapping_allowed":False}
    (out/"split_lock.json").write_text(json.dumps(payload,indent=2,sort_keys=True)+"\n")
    return payload

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True); ap.add_argument("--config",type=Path,default=ROOT/"configs/m4_4b1_benchmark.json"); ap.add_argument("--phase",choices=["pilot","formal"],required=True); ap.add_argument("--skip-cec",action="store_true")
    a=ap.parse_args(); root=a.root.resolve(); config=json.loads(a.config.read_text()); out=root/config["paths"]["artifact_root"]
    if a.phase=="formal" and (out/"split_lock.json").exists(): raise RuntimeError("formal benchmark is already frozen; refusing mutation")
    legacy_fn,legacy_top=legacy_sets(root); splits=["pilot_excluded"] if a.phase=="pilot" else ["development","locked_validation","final_test"]
    used_fn=set(); used_top=set()
    # Formal data is also disjoint from the permanently excluded pilot.
    pilot_path=out/"pilot_manifest.jsonl"
    if a.phase=="formal" and pilot_path.exists():
        for item in [json.loads(x) for x in pilot_path.read_text().splitlines() if x.strip()]:
            used_fn.add(item["function_signature"]); used_top.update(c["topology_hash"] for c in item["candidates"])
    groups=[]; rejected=[]
    for split in splits:
        for ordinal in range(config["sizes"][split]):
            g,r=make_group(root,out,split,ordinal,config,legacy_fn,legacy_top,used_fn,used_top,not a.skip_cec); groups.append(g); rejected.extend(r)
    if a.phase=="pilot":
        write_jsonl(out/"pilot_manifest.jsonl",groups); write_jsonl(out/"pilot_rejections.jsonl",rejected)
    else:
        write_jsonl(out/"benchmark_manifest.jsonl",groups); write_jsonl(out/"rejections.jsonl",rejected); payload=lock(root,out,config,groups)
        print(json.dumps({"groups":len(groups),"candidates":sum(len(x["candidates"]) for x in groups),"fingerprint":payload["fingerprint"]},sort_keys=True)); return
    print(json.dumps({"phase":a.phase,"groups":len(groups),"candidates":sum(len(x["candidates"]) for x in groups),"rejections":len(rejected)},sort_keys=True))
if __name__=="__main__": main()
