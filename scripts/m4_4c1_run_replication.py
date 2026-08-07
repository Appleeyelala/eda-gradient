#!/usr/bin/env python3
"""Map C1 once, then evaluate only frozen C1 decisions through explicit APIs."""
import argparse, csv, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
from m4_4b1_map_split import run
from m4_4b2_evaluation_api import DEFAULT_TIE_TOLERANCE, evaluate_selected_candidate, select_candidate_from_scores


def jsonl(path): return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
def csv_rows(path): return list(csv.DictReader(path.open()))
def wc(path,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    fields=[]
    for row in rows:
        for key in row:
            if key not in fields: fields.append(key)
    with path.open("w",newline="") as handle:
        writer=csv.DictWriter(handle,fieldnames=fields,lineterminator="\n"); writer.writeheader(); writer.writerows(rows)


def map_once(root,config,jobs):
    out=root/"artifacts/m4_4c1"; target=out/"replication_mapping.csv"
    if target.exists(): raise RuntimeError("C1 ABC mapping already exists; replication is consumed")
    subprocess.run([sys.executable,str(root/"scripts/m4_4c1_verify_locks.py"),"--root",str(root),"--require-predictions"],check=True)
    groups=jsonl(out/"replication_manifest.jsonl"); tasks=[]
    for group in groups:
        reference=next(c for c in group["candidates"] if c["candidate_id"]==group["reference_candidate"])
        tasks.extend((candidate,reference) for candidate in group["candidates"])
    mapping_dir=out/"mapping"; rows=[]
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures=[pool.submit(run,c,r,root,config,mapping_dir) for c,r in tasks]
        for future in as_completed(futures): rows.append(future.result())
    rows.sort(key=lambda x:x["candidate_id"])
    if len(rows)!=len(tasks) or not all(x["legal_extraction"] and x["cec"] for x in rows): raise RuntimeError("C1 mapping completion/legal/CEC invariant failed")
    wc(target,rows); print(json.dumps({"mapped_candidates":len(rows),"legal":sum(bool(x["legal_extraction"]) for x in rows),"cec":sum(bool(x["cec"]) for x in rows)},sort_keys=True))


def bootstrap(values,seed,iterations):
    rng=np.random.default_rng(seed); values=np.asarray(values,dtype=float)
    draws=np.asarray([rng.choice(values,len(values),replace=True).mean() for _ in range(iterations)])
    return float(values.mean()),float(np.quantile(draws,.025)),float(np.quantile(draws,.975))


def evaluate(root,config):
    out=root/"artifacts/m4_4c1"; subprocess.run([sys.executable,str(root/"scripts/m4_4c1_verify_locks.py"),"--root",str(root),"--require-predictions"],check=True)
    mapping={r["candidate_id"]:r for r in csv_rows(out/"replication_mapping.csv")}; predictions=csv_rows(out/"frozen_predictions.csv"); manifests={g["group_id"]:g for g in jsonl(out/"replication_manifest.jsonl")}
    by={}
    for row in predictions: by.setdefault(row["group_id"],[]).append(row)
    candidate_results=[]; group_results=[]; summaries=[]; boot=[]; eps=config["abc"]["tie_tolerance"]
    for gid, rows in sorted(by.items()):
        rows=sorted(rows,key=lambda x:int(x["joint_candidate_id"])); group=manifests[gid]
        if len(rows)!=4: raise RuntimeError(f"{gid}: not four frozen prediction rows")
        areas=np.array([float(mapping[x["candidate_id"]]["abc_mapped_area"]) for x in rows],dtype=float)
        ids=[x["candidate_id"] for x in rows]; tops=[x["topology_hash"] for x in rows]
        expected={c["candidate_id"]:c["topology_hash"] for c in group["candidates"]}
        if any(expected.get(cid)!=top for cid,top in zip(ids,tops)): raise RuntimeError(f"{gid}: candidate/topology/prediction join mismatch")
        proxy_scores=np.array([float(x["canonical_proxy_score"]) for x in rows]); ridge_scores=np.array([float(x["ridge_hard_score"]) for x in rows]); corner_scores=np.array([float(x["soft_one_hot_corner_score"]) for x in rows])
        if np.max(np.abs(ridge_scores-corner_scores))>eps: raise RuntimeError(f"{gid}: one-hot corner score mismatch")
        methods={"proxy":select_candidate_from_scores(proxy_scores),"ridge":select_candidate_from_scores(ridge_scores),"soft_corner":select_candidate_from_scores(corner_scores)}
        for seed in config["frozen_b2"]["seeds"]: methods["gradient_seed_"+str(seed)]=int(rows[0]["gradient_hardened_candidate_seed_"+str(seed)])
        abc_set=[i for i,a in enumerate(areas) if abs(a-areas.min())<=eps]
        for i,row in enumerate(rows):
            candidate_results.append({"group_id":gid,"candidate_id":row["candidate_id"],"joint_candidate_id":i,"choice_a":row["choice_a"],"choice_b":row["choice_b"],"topology_hash":row["topology_hash"],"canonical_proxy_score":proxy_scores[i],"ridge_hard_score":ridge_scores[i],"soft_one_hot_corner_score":corner_scores[i],"abc_mapped_area":areas[i],"abc_optimal":i in abc_set})
        proxy_metric=evaluate_selected_candidate(gid,methods["proxy"],areas,eps,ids,tops)
        for method,selected in methods.items():
            metric=evaluate_selected_candidate(gid,selected,areas,eps,ids,tops)
            if selected==methods["proxy"]==methods["ridge"] and (metric.selected_abc_area!=proxy_metric.selected_abc_area or metric.regret!=proxy_metric.regret): raise RuntimeError(f"{gid}: same candidates have different area/regret")
            group_results.append({"group_id":gid,"method":method,"proxy_selected_candidate":methods["proxy"],"ridge_selected_candidate":methods["ridge"],"soft_corner_selected_candidate":methods["soft_corner"],"gradient_hardened_candidate":selected if method.startswith("gradient") else "","selected_candidate_id":selected,"abc_optimal_candidate":int(np.argmin(areas)),"abc_optimal_set":json.dumps(abc_set),"selected_abc_area":metric.selected_abc_area,"minimum_abc_area":metric.minimum_abc_area,"regret":metric.regret,"exact_recovery":metric.exact_abc_optimum_recovery,"tie_aware_recovery":metric.tie_aware_abc_optimum_recovery,"proxy_hard":not proxy_metric.tie_aware_abc_optimum_recovery,"corrected_proxy_error":not proxy_metric.tie_aware_abc_optimum_recovery and metric.tie_aware_abc_optimum_recovery,"new_error":proxy_metric.tie_aware_abc_optimum_recovery and not metric.tie_aware_abc_optimum_recovery,"gradient_recovers_ridge":(selected==methods["ridge"]) if method.startswith("gradient") else ""})
    for method in sorted({x["method"] for x in group_results}):
        rows=[x for x in group_results if x["method"]==method]; proxy=[x for x in group_results if x["method"]=="proxy"]
        diff=[x["regret"]-p["regret"] for x,p in zip(rows,proxy)]; mean,lo,hi=bootstrap(diff,config["bootstrap"]["seed"],config["bootstrap"]["iterations"])
        summaries.append({"method":method,"groups":len(rows),"mean_abc_regret":float(np.mean([x["regret"] for x in rows])),"median_abc_regret":float(np.median([x["regret"] for x in rows])),"worst_abc_regret":float(np.max([x["regret"] for x in rows])),"exact_recovery":float(np.mean([x["exact_recovery"] for x in rows])),"tie_aware_recovery":float(np.mean([x["tie_aware_recovery"] for x in rows])),"proxy_hard_groups":sum(x["proxy_hard"] for x in rows),"proxy_error_corrections":sum(x["corrected_proxy_error"] for x in rows),"new_errors":sum(x["new_error"] for x in rows),"net_corrections":sum(x["corrected_proxy_error"] for x in rows)-sum(x["new_error"] for x in rows),"win_groups":sum(x["regret"]<p["regret"]-eps for x,p in zip(rows,proxy)),"tie_groups":sum(abs(x["regret"]-p["regret"])<=eps for x,p in zip(rows,proxy)),"loss_groups":sum(x["regret"]>p["regret"]+eps for x,p in zip(rows,proxy)),"exact_candidate_agreement_with_proxy":float(np.mean([x["selected_candidate_id"]==p["selected_candidate_id"] for x,p in zip(rows,proxy)])),"mean_regret_difference_vs_proxy":mean,"ci95_low":lo,"ci95_high":hi})
        boot.append({"method":method,"mean_regret_difference_vs_proxy":mean,"ci95_low":lo,"ci95_high":hi,"bootstrap_seed":config["bootstrap"]["seed"],"iterations":config["bootstrap"]["iterations"]})
    report=root/"reports"; wc(report/"m4_4c1_candidate_results.csv",candidate_results); wc(report/"m4_4c1_group_results.csv",group_results); wc(report/"m4_4c1_method_summary.csv",summaries); wc(report/"m4_4c1_bootstrap.csv",boot)
    wc(report/"m4_4c1_lineage.csv",[{"item":"b1_lock","value":"e6a6cca1ced30c94f8641b2a4cb85a3fa48885c4a8be9f2fe9a8079d0f53034f"},{"item":"b2_model_freeze","value":str(root/"artifacts/m4_4b2/model_freeze.json")},{"item":"frozen_predictions","value":"artifacts/m4_4c1/frozen_predictions.csv; generated before ABC"},{"item":"abc_flow","value":config["abc"]["fixed_command"]},{"item":"evaluation_api","value":"select_candidate_from_scores + evaluate_selected_candidate"}])
    (report/"m4_4c1_independent_replication.md").write_text("# M4.4-C1 Independent Frozen Replication\n\nC1 uses the B2 frozen model/configuration and B2.2 explicit evaluation API. Predictions were locked before the single ABC mapping pass. `m4_4c1_method_summary.csv` and `m4_4c1_bootstrap.csv` are the confirmation result; this mapped replication is consumed and must not be reused as an untouched final test.\n")
    print(json.dumps({"groups":len(by),"candidate_rows":len(candidate_results),"methods":len(summaries)},sort_keys=True))


def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--root",type=Path,required=True); parser.add_argument("--phase",choices=["map","evaluate"],required=True); parser.add_argument("--jobs",type=int,default=8)
    args=parser.parse_args(); root=args.root.resolve(); config=json.loads((root/"configs/m4_4c1_replication.json").read_text())
    if args.phase=="map": map_once(root,config,args.jobs)
    else: evaluate(root,config)


if __name__=="__main__": main()
