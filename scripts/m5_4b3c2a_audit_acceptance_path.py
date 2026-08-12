#!/usr/bin/env python3
"""Evidence-backed audit of the invalid B3C2 builder; it makes no data changes."""
import csv
import json
from pathlib import Path


def main():
    import argparse
    parser = argparse.ArgumentParser(); parser.add_argument("--root", type=Path, required=True); args = parser.parse_args()
    root = args.root.resolve(); report = root / "reports/m5_4b3c2a_acceptance_path_audit.csv"; report.parent.mkdir(exist_ok=True)
    rows = [
        {"question": "historical registry loaded at generation", "evidence": "5219c990 build_d4.py has no registry input or lookup", "result": "no", "root_cause": "C_posthoc_audit_without_acceptance_enforcement"},
        {"question": "pilot added before formal", "evidence": "build() independently emits pilot/formal with no shared registry", "result": "no", "root_cause": "D_internal_accepted_registry_not_updated"},
        {"question": "v3/v4 qualification and D3 formal loaded", "evidence": "no manifest reads other than config", "result": "no", "root_cause": "A_registry_sources_incomplete"},
        {"question": "current accepted identities updated", "evidence": "groups.append only; no identity sets exist", "result": "no", "root_cause": "D_internal_accepted_registry_not_updated"},
        {"question": "candidate collision rejects whole bundle", "evidence": "candidate hashes are recorded after emit without comparison", "result": "no", "root_cause": "C_posthoc_audit_without_acceptance_enforcement"},
        {"question": "function duplicates caused", "evidence": "rng.sample gives no without-replacement registry check; 566 unique / 600 formal", "result": "yes", "root_cause": "D_internal_accepted_registry_not_updated"},
        {"question": "post-hoc audit only", "evidence": "finalize.py computes overlap after manifests already written", "result": "yes", "root_cause": "C_posthoc_audit_without_acceptance_enforcement"},
        {"question": "parallel check/commit race", "evidence": "generation was sequential; telemetry-only ThreadPoolExecutor", "result": "not primary", "root_cause": ""},
        {"question": "resume registry loss", "evidence": "no resume implementation exists", "result": "not exercised", "root_cause": ""},
    ]
    with report.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n"); writer.writeheader(); writer.writerows(rows)
    status = {"primary_root_cause": "C_posthoc_audit_without_acceptance_enforcement", "secondary_root_cause": "D_internal_accepted_registry_not_updated", "invalid_batch_commit": "5219c990", "status": "invalid_identity_registry_enforcement_attempt"}
    (root / "reports/m5_4b3c2a_identity_enforcement_root_cause.md").write_text("# Root cause\n\nPrimary: C_posthoc_audit_without_acceptance_enforcement. Secondary: D_internal_accepted_registry_not_updated. The invalid builder emitted all groups before any overlap test and maintained no accepted-run identity registry.\n")
    (root / "reports/m5_4b3c2a_internal_duplicate_root_cause.csv").write_text("identity_field,duplicate_count,code_path\nfunction_signature,34,rng.sample_without_registry_membership_check\n")
    print(json.dumps(status))


if __name__ == "__main__": main()
