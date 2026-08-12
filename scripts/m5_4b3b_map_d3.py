#!/usr/bin/env python3
"""Fail-closed one-shot D3 mapper. It cannot run without all unlock arguments."""
from __future__ import annotations
import argparse, json, math, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from m0_check_cec import classify
from m3_4_evaluate import cells_area
from m5_4b3b_common import *

def worker(root, config, row, job):
    out = root / "artifacts/m5_4b3b"; mapped = out / "mapped" / (row["candidate_id"] + ".blif"); cec_log = out / "cec" / (row["candidate_id"] + ".json")
    abc, library = config["abc_executable"], root / config["technology_library"]; started = time.time()
    command = f"read_library {library}; read_verilog {root / row['netlist_path']}; strash; map -a; write_blif {mapped}"
    result = {field: row[field] for field in KEY_FIELDS}; result.update({"family": row["family"], "regime": row["regime"], "candidate_artifact_hash": sha(root / row["netlist_path"]), "abc_executable_sha256": sha(abc), "library_sha256": sha(library), "flow_sha256": digest(config["flow"]), "mapping_attempted": True, "mapping_completed": False, "mapped_cec_attempted": False, "mapped_cec_passed": False, "failure_category": "", "runtime_seconds": 0.0, "slurm_job_id": job, "mapped_artifact_sha256": "", "abc_mapped_area": "", "mapped_cells": ""})
    mapped.parent.mkdir(parents=True, exist_ok=True); cec_log.parent.mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.run([abc, "-c", command], capture_output=True, text=True, timeout=config["timeout_seconds"])
        if proc.returncode or not mapped.exists(): result["failure_category"] = "ABC crash"; return result
        cells, area = cells_area(mapped, root / config["library_manifest"])
        if not math.isfinite(area): result["failure_category"] = "nonfinite area"; return result
        if area < 0: result["failure_category"] = "negative area"; return result
        ref = root / row["netlist_path"]
        cec = subprocess.run([abc, "-c", f"read_library {library}; cec -n {ref} {mapped}"], capture_output=True, text=True, timeout=config["timeout_seconds"])
        decision = classify(cec.stdout, cec.stderr, cec.returncode); cec_log.write_text(json.dumps(decision, sort_keys=True, indent=2)+"\n")
        result.update({"mapping_completed": True, "mapped_cec_attempted": True, "mapped_cec_passed": bool(decision["equivalent"]), "abc_mapped_area": format(area, config["float_format"]), "mapped_cells": json.dumps(cells, sort_keys=True), "mapped_artifact_sha256": sha(mapped)})
        if not decision["equivalent"]: result["failure_category"] = "mapped CEC failure"
    except subprocess.TimeoutExpired: result["failure_category"] = "timeout"
    except Exception as exc: result["failure_category"] = "area parse" if mapped.exists() else "parser"
    finally: result["runtime_seconds"] = format(time.time()-started, ".6f")
    return result

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--root",type=Path,required=True); ap.add_argument("--unlock-d3-ground-truth",action="store_true"); ap.add_argument("--acknowledge-one-shot-development-mapping",action="store_true"); ap.add_argument("--mapping-code-freeze-commit"); ap.add_argument("--expected-protocol-lock"); ap.add_argument("--expected-pre-abc-lock"); ap.add_argument("--expected-split-lock"); a=ap.parse_args(); root=a.root.resolve()
    cfg=json.loads((root/"configs/m5_4b3b_d3_ground_truth_mapping.json").read_text()); current=subprocess.check_output(["git","rev-parse","HEAD"],cwd=root,text=True).strip()
    if not (a.unlock_d3_ground_truth and a.acknowledge_one_shot_development_mapping and a.mapping_code_freeze_commit == current and a.expected_protocol_lock == PROTOCOL and a.expected_pre_abc_lock == PRE_ABC and a.expected_split_lock == SPLIT): raise SystemExit("D3 mapping refused: complete explicit one-shot unlock is required")
    subprocess.run(["python","scripts/m5_4b3b_verify_pre_unlock.py","--root",str(root)],cwd=root,check=True)
    out=root/"artifacts/m5_4b3b"; out.mkdir(exist_ok=True)
    if (out/"unlock_record.json").exists() or (out/"d3_ground_truth_candidates.csv").exists(): raise SystemExit("D3 mapping refused: one-shot mapping has already been unlocked or completed")
    groups,candidates=flatten_formal(root); record={"stage":"M5.4-B3B","d3_pre_abc_lock":PRE_ABC,"d3_split_lock":SPLIT,"b2c_protocol_lock":PROTOCOL,"generator_qualification_lock":QUALIFICATION,"formal_manifest_sha256":sha(root/"artifacts/m5_4b3a2/d3_formal_manifest.jsonl"),"mapping_code_freeze_commit":current,"mapping_config_sha256":sha(root/"configs/m5_4b3b_d3_ground_truth_mapping.json"),"abc_executable_sha256":sha(cfg["abc_executable"]),"technology_library_sha256":sha(root/cfg["technology_library"]),"flow_sha256":digest(cfg["flow"]),"cec_protocol_sha256":digest(cfg["candidate_reference_cec"]),"formal_candidate_count":len(candidates),"pre_unlock_abc_label_count":0,"one_shot_acknowledgement":True,"unlock_timestamp":time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime()),"slurm_job_id":os.environ.get("SLURM_JOB_ID","unknown")}; write_json(out/"unlock_record.json",record)
    statuses=[]
    with ThreadPoolExecutor(max_workers=cfg["workers"]) as pool:
      futures=[pool.submit(worker,root,cfg,row,record["slurm_job_id"]) for row in candidates]
      for future in as_completed(futures):
       value=future.result(); statuses.append(value)
       with (out/"d3_mapping_status.jsonl").open("a") as handle: handle.write(json.dumps(value,sort_keys=True)+"\n")
    statuses.sort(key=key)
    if len(statuses)!=2400 or not all(x["mapping_completed"] and x["mapped_cec_passed"] and not x["failure_category"] for x in statuses): raise SystemExit("ground_truth_incomplete; lock creation refused")
    write_csv(out/"d3_ground_truth_candidates.csv",statuses)
    print(json.dumps({"attempted":len(statuses),"completed":sum(bool(x['mapping_completed']) for x in statuses),"mapped_cec":sum(bool(x['mapped_cec_passed']) for x in statuses)}))
if __name__=="__main__": main()
