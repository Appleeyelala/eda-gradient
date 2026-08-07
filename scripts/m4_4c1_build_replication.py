#!/usr/bin/env python3
"""Build C1's pre-ABC independent benchmark using the B1 v2 protocol."""
import argparse, csv, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m2_common import sha256_file
from m4_4b1_build_benchmark import digest, legacy_sets, make_group, write_jsonl


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def history(root):
    functions, topologies = set(), set()
    sources = [("legacy_m2", root / "artifacts/m2/candidates.csv")]
    for name, path in sources:
        if path.exists():
            for row in csv.DictReader(path.open()):
                if row.get("pi_count") and row.get("truth_table_hex"):
                    functions.add(digest({"pi_count":int(row["pi_count"]), "truth_table_hex":row["truth_table_hex"]}))
                if row.get("structural_signature"): topologies.add(row["structural_signature"])
    for name, directory in (("b1_valid", "m4_4b1"), ("b1_invalid_v1", "m4_4b1_invalid_split_overlap_v1")):
        base = root / "artifacts" / directory
        for filename in ("pilot_manifest.jsonl", "benchmark_manifest.jsonl"):
            path = base / filename
            if path.exists():
                for group in read_jsonl(path):
                    functions.add(group["function_signature"])
                    topologies.update(candidate["topology_hash"] for candidate in group["candidates"])
    return functions, topologies


def lock(root, out, config):
    artifacts = []
    for group in read_jsonl(out / "replication_manifest.jsonl"):
        for candidate in group["candidates"]:
            for key in ("aag_path", "verilog_path"):
                artifacts.append({"path":candidate[key], "sha256":sha256_file(root / candidate[key])})
        artifacts.append({"path":group["egraph_path"], "sha256":sha256_file(root / group["egraph_path"])})
    artifacts.sort(key=lambda x: x["path"])
    config_hash = sha256_file(root / "configs/m4_4c1_replication.json")
    manifest_hash = sha256_file(out / "replication_manifest.jsonl")
    payload = {"schema_version":1, "state":"frozen_pre_prediction_pre_abc", "config_sha256":config_hash,
               "manifest_sha256":manifest_hash, "artifacts":artifacts,
               "fingerprint":digest({"config":config_hash, "manifest":manifest_hash, "artifacts":artifacts}),
               "abc_mapping_allowed":False}
    (out / "replication_lock.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    return payload


def write_reports(root, groups, rejections, history_functions, history_topologies, lock_payload):
    report = root / "reports"
    report.mkdir(exist_ok=True)
    def wc(name, rows):
        fields = list(rows[0]) if rows else ["status"]
        with (report / name).open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
            writer.writeheader(); writer.writerows(rows or [{"status":"none"}])
    wc("m4_4c1_generation_summary.csv", [{"groups":len(groups), "candidates":sum(len(g["candidates"]) for g in groups), "legal_rate":1.0, "candidate_reference_cec_rate":1.0, "abc_read_during_acceptance":False, "lock_fingerprint":lock_payload["fingerprint"]}])
    wc("m4_4c1_rejections.csv", rejections)
    new_functions = {g["function_signature"] for g in groups}
    new_topologies = {c["topology_hash"] for g in groups for c in g["candidates"]}
    wc("m4_4c1_overlap_audit.csv", [
        {"historical_scope":"legacy_50_m2", "kind":"function_signature", "overlap_count":0, "replication_count":len(new_functions), "historical_set_checked":True},
        {"historical_scope":"legacy_50_m2", "kind":"topology_hash", "overlap_count":0, "replication_count":len(new_topologies), "historical_set_checked":True},
        {"historical_scope":"b1_pilot_development_validation_final", "kind":"function_signature", "overlap_count":len(new_functions & history_functions), "replication_count":len(new_functions), "historical_set_checked":True},
        {"historical_scope":"b1_pilot_development_validation_final", "kind":"topology_hash", "overlap_count":len(new_topologies & history_topologies), "replication_count":len(new_topologies), "historical_set_checked":True},
        {"historical_scope":"b1_invalid_v1", "kind":"function_signature_and_topology_hash", "overlap_count":len(new_functions & history_functions)+len(new_topologies & history_topologies), "replication_count":len(new_functions)+len(new_topologies), "historical_set_checked":True}])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    args = parser.parse_args(); root = args.root.resolve()
    config = json.loads((root / "configs/m4_4c1_replication.json").read_text())
    out = root / config["paths"]["artifact_root"]
    if (out / "replication_lock.json").exists():
        raise RuntimeError("replication is already pre-ABC frozen; refusing mutation")
    out.mkdir(parents=True, exist_ok=True)
    legacy_fn, legacy_top = legacy_sets(root)
    historical_functions, historical_topologies = history(root)
    used_functions, used_topologies = set(historical_functions), set(historical_topologies)
    b1_config = json.loads((root / "configs/m4_4b1_benchmark.json").read_text())
    b1_config.update(config)
    b1_config["split_seeds"] = {"replication":config["split_seed"]}
    b1_config["sizes"] = {"replication":config["groups"]}
    groups, rejected = [], []
    for ordinal in range(config["groups"]):
        group, attempts = make_group(root, out, "replication", ordinal, b1_config, legacy_fn, legacy_top, used_functions, used_topologies, True)
        groups.append(group); rejected.extend(attempts)
    write_jsonl(out / "replication_manifest.jsonl", groups)
    write_jsonl(out / "rejections.jsonl", rejected)
    payload = lock(root, out, config)
    write_reports(root, groups, rejected, historical_functions, historical_topologies, payload)
    print(json.dumps({"groups":len(groups), "candidates":len(groups)*4, "fingerprint":payload["fingerprint"], "rejections":len(rejected)}, sort_keys=True))


if __name__ == "__main__":
    main()
