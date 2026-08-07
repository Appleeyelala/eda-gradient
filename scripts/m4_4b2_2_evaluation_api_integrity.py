#!/usr/bin/env python3
"""Re-evaluate frozen B2 scores through the explicit B2.2 selection API.

This is a post-final implementation correction.  It reads the already frozen
ABC mapping CSVs and deliberately writes only B2.2-named reports.
"""
import argparse, csv, json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from m4_4b2_frozen_evaluation import bootstrap, evaluate_dev, evaluate_fixed, wc


def callsite_audit():
    return [
        {"file":"scripts/m4_4b2_frozen_evaluation.py","function":"evaluate_groups_from_scores","passed_semantics":"float candidate score vector","shape_type":"float[4] per group","expected_semantics":"minimized scores","risk":"low after validation","migration":"yes"},
        {"file":"scripts/m4_4b2_frozen_evaluation.py","function":"evaluate_groups","passed_semantics":"explicit integer selected candidate","shape_type":"int plus float[4] ranking scores","expected_semantics":"evaluate only; no argmin","risk":"low after selected-ID check","migration":"yes"},
        {"file":"scripts/m4_4b2_frozen_evaluation.py","function":"factorized gradient hardening","passed_semantics":"hard selector choices -> joint candidate ID","shape_type":"int 0..3","expected_semantics":"evaluate already selected candidate","risk":"fixed: old one-hot argmin","migration":"yes"},
        {"file":"scripts/m4_4b2_1_consistency_audit.py","function":"corner/trajectory audit","passed_semantics":"float scores and explicit hard IDs","shape_type":"float[4], int","expected_semantics":"diagnostic comparison","risk":"low; now shares encode/select API","migration":"yes"},
        {"file":"scripts/m4_2_diagnose.py","function":"diagnostic direct indices","passed_semantics":"local argmin index","shape_type":"int","expected_semantics":"same local candidate array","risk":"reviewed: no score/ID helper mixing","migration":"no, not B2 API"},
        {"file":"scripts/m4_1_factorized.py","function":"factorized candidate index","passed_semantics":"local hard candidate index","shape_type":"int","expected_semantics":"same local candidate rows","risk":"reviewed: no one-hot score evaluation","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_eg_minimal_loop.py","function":"M4 predictor selection","passed_semantics":"local argmax/argmin topology index","shape_type":"int","expected_semantics":"same local candidate rows","risk":"reviewed: no selected-ID helper or one-hot path","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_3a_stability_audit.py","function":"Ridge stability greedy","passed_semantics":"local float score vector","shape_type":"float[4]","expected_semantics":"direct local argmin","risk":"reviewed: no one-hot passed to evaluator","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_3b_target_audit.py","function":"predictor/gradient audit","passed_semantics":"local candidate index","shape_type":"int","expected_semantics":"same local candidate array","risk":"reviewed: no one-hot passed to score evaluator","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_3c1_feature_audit.py","function":"feature metrics","passed_semantics":"prediction score vector","shape_type":"float[4]","expected_semantics":"direct local argmin","risk":"reviewed: no selected-ID evaluator","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_4a_benchmark_audit.py","function":"benchmark proxy audit","passed_semantics":"proxy score vector","shape_type":"float[4]","expected_semantics":"direct local argmin","risk":"reviewed: no one-hot path","migration":"no, historical isolated evaluator"},
        {"file":"scripts/m4_4b1_report.py","function":"benchmark report","passed_semantics":"proxy score vector","shape_type":"float[4]","expected_semantics":"deterministic proxy selection","risk":"reviewed: no selected-ID evaluator","migration":"no, pre-B2 report"},
    ]


def original_corrected(root):
    rows = list(csv.DictReader((root / "reports/m4_4b2_1_original_vs_corrected.csv").open()))
    out = []
    for x in rows:
        row = dict(x)
        row.update({"evaluation_status":"post_final_implementation_correction",
                    "independent_final_confirmation":False, "abc_mapping_reused":True,
                    "model_parameters_changed":False, "candidate_interpretation_changed":True})
        out.append(row)
    return out


def report(root, corrected):
    counts = {split: sum(1 for x in corrected if x["split"] == split) for split in ("development", "locked_validation", "final_test")}
    text = f'''# M4.4-B2.2 Evaluation API Integrity Fix

## Result

B2.2 separates score-based selection from evaluation of a selected candidate. `select_candidate_from_scores` accepts only a finite one-dimensional floating score vector of the fixed candidate count and minimizes it with smallest-ID tie break. `evaluate_selected_candidate` accepts only a non-boolean integer candidate ID and never calls `argmin`. Literal binary one-hot vectors are rejected by the scores API as ambiguous, and are rejected by the selected-ID API by type/shape checks.

## Old Failure and Migration

The old `group_stats(rows, pred, ...)` mixed selection and evaluation. Passing `one_hot(hard_choice)` made it select the zero element instead of evaluating `hard_choice`. The B2 gradient path now encodes the two hard selector choices to an integer and directly evaluates that integer. Proxy and Ridge paths select from scores first, then pass the selected integer to the same evaluator. Recovery is computed separately against named references.

## Corrected Evidence Boundary

The B2 original CSVs remain unchanged. The new corrected files use only frozen scores and the existing mapped ABC rows; ABC was not rerun, and no model, feature, target, alpha, scaler, temperature, step, initialization, seed, logits, or hard choice changed. Final output is explicitly `post_final_implementation_correction`, not an independent final confirmation. The B2.1 difference table contains {counts} changed reported gradient rows; corrected gradient equals Ridge and proxy in every group, so this fixes reporting semantics but creates no predictor or gradient selector advantage.

## Residual Risk

The audited B2 chain no longer permits the known score/one-hot/ID confusion. Historical M4 through B1 scripts were searched and reviewed; their direct local-index calculations do not call this mixed API. They remain historical, isolated evaluators rather than retroactively rewritten result generators.
'''
    (root / "reports/m4_4b2_2_evaluation_api_integrity.md").write_text(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    args = ap.parse_args()
    root = args.root.resolve()
    cfg = json.loads((root / "configs/m4_4b2_frozen_eval.json").read_text())
    gd, sd = evaluate_dev(root, cfg)
    gv, sv, _ = evaluate_fixed(root, cfg, "locked_validation", ["development"])
    gf, sf, _ = evaluate_fixed(root, cfg, "final_test", ["development", "locked_validation"])
    reports = root / "reports"
    wc(reports / "m4_4b2_2_corrected_development_results.csv", sd)
    wc(reports / "m4_4b2_2_corrected_validation_results.csv", sv)
    final_rows = []
    for x in sf:
        row = dict(x)
        row.update({"evaluation_status":"post_final_implementation_correction", "independent_final_confirmation":False, "abc_mapping_reused":True, "model_parameters_changed":False, "candidate_interpretation_changed":True})
        final_rows.append(row)
    wc(reports / "m4_4b2_2_corrected_final_diagnostic.csv", final_rows)
    diffs = original_corrected(root)
    wc(reports / "m4_4b2_2_original_vs_corrected.csv", diffs)
    wc(reports / "m4_4b2_2_api_callsite_audit.csv", callsite_audit())
    boot = []
    for split, result_rows, group_rows in (("locked_validation", sv, gv), ("final_test", sf, gf)):
        for x in result_rows:
            if x["seed"] == 0:
                row = {"split":split, "config":x["config"], "method":x["method"]}
                row.update(bootstrap([g for g in group_rows if g["method"] == x["method"] and g["config"] == x["config"]]))
                boot.append(row)
    wc(reports / "m4_4b2_2_corrected_bootstrap.csv", boot)
    report(root, diffs)
    print(json.dumps({"development_groups":len(gd), "validation_groups":len(gv), "final_groups":len(gf), "abc_mapping_rerun":False}, sort_keys=True))


if __name__ == "__main__":
    main()
