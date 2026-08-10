#!/usr/bin/env python3
"""Produce the reproducible M5.1 exact-enumeration validation artifacts."""
import argparse, csv, json, sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m5_0_build_fixtures import fixture
from m5_0_shared_dag import ExtractionError
from m5_1_soft_shared_dag import (
    FEATURE_NAMES, exact_soft_features, exact_soft_features_from_joint,
    exhaustive_synthetic_optimum, hard_assignment_from_logits, hard_extractions,
)


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]) if rows else ["empty"])
        writer.writeheader()
        writer.writerows(rows)


def finite_difference(rows, logits_a, logits_b, feature_index, temperature, eps=1e-6):
    a = logits_a.detach().clone()
    b = logits_b.detach().clone()
    a[0] += eps
    plus = exact_soft_features(rows, a, b, temperature)[0][feature_index]
    a[0] -= 2 * eps
    minus = exact_soft_features(rows, a, b, temperature)[0][feature_index]
    return float((plus - minus) / (2 * eps))


def optimize_synthetic(rows, steps, learning_rate, temperature):
    optimum, costs = exhaustive_synthetic_optimum(rows)
    a = torch.tensor([0.17, -0.11], dtype=torch.float64, requires_grad=True)
    b = torch.tensor([-0.07, 0.13], dtype=torch.float64, requires_grad=True)
    optimizer = torch.optim.Adam((a, b), lr=learning_rate)
    for _ in range(steps):
        joint = exact_soft_features(rows, a, b, temperature)[1]
        loss = joint @ costs
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    chosen = hard_assignment_from_logits(a, b)
    minimum = float(costs.min())
    return optimum, chosen, float(costs[chosen]), minimum


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--groups", type=int, default=20)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--steps", type=int, default=300)
    parser.add_argument("--learning-rate", type=float, default=0.08)
    args = parser.parse_args()
    root = args.root.resolve()
    reports = root / "reports"
    hard_rows, validation, gradients, recovery = [], [], [], []
    max_corner_error = max_gradient_error = 0.0
    duplicate_pairs = cycle_rejections = 0
    for group_index in range(args.groups):
        group_id = f"m5_g{group_index:03d}"
        graph = fixture(group_index)
        rows = hard_extractions(graph)
        for row in rows:
            hard_rows.append({"group_id": group_id, "assignment_id": row.assignment_id,
                              "choice_a": row.choice_a, "choice_b": row.choice_b,
                              "topology_hash": row.topology_hash,
                              **dict(zip(FEATURE_NAMES, row.features))})
        duplicate_pairs += 4 - len({row.topology_hash for row in rows})
        # Exact corners are passed as probabilities, avoiding a finite-logit approximation.
        matrix = torch.tensor([row.features for row in rows], dtype=torch.float64)
        for candidate in range(4):
            one_hot = torch.nn.functional.one_hot(torch.tensor(candidate), 4).to(torch.float64)
            error = float(torch.max(torch.abs(exact_soft_features_from_joint(rows, one_hot) - matrix[candidate])))
            max_corner_error = max(max_corner_error, error)
            validation.append({"group_id": group_id, "assignment_id": candidate,
                               "check": "exact_one_hot_corner", "max_absolute_error": error,
                               "temperature": args.temperature})
        la = torch.tensor([0.23, -0.19], dtype=torch.float64, requires_grad=True)
        lb = torch.tensor([-0.31, 0.41], dtype=torch.float64, requires_grad=True)
        soft, joint = exact_soft_features(rows, la, lb, args.temperature)
        # Differentiating a frontend-only structural coordinate is an analytic gradient check.
        target = soft[0]
        target.backward()
        finite = finite_difference(rows, la, lb, 0, args.temperature)
        analytic = float(la.grad[0])
        error = abs(analytic - finite)
        max_gradient_error = max(max_gradient_error, error)
        gradients.append({"group_id": group_id, "feature": FEATURE_NAMES[0], "analytic": analytic,
                          "finite_difference": finite, "absolute_error": error,
                          "temperature": args.temperature, "joint_probability_sum": float(joint.sum())})
        optimum, chosen, chosen_cost, minimum = optimize_synthetic(rows, args.steps, args.learning_rate, args.temperature)
        recovery.append({"group_id": group_id, "synthetic_optimum_assignment": optimum,
                         "gradient_hardened_assignment": chosen, "chosen_cost": chosen_cost,
                         "minimum_cost": minimum, "tie_aware_recovery": chosen_cost == minimum,
                         "abc_area_read": False})
        try:
            hard_extractions(fixture(group_index, cycle=True))
            raise RuntimeError("cycle fixture was accepted")
        except ExtractionError:
            cycle_rejections += 1
    if max_corner_error != 0.0 or max_gradient_error > 1e-5 or not all(row["tie_aware_recovery"] for row in recovery):
        raise SystemExit("M5.1 semantic validation failed")
    write_csv(reports / "m5_1_hard_features.csv", hard_rows)
    write_csv(reports / "m5_1_soft_validation.csv", validation)
    write_csv(reports / "m5_1_gradient_checks.csv", gradients)
    write_csv(reports / "m5_1_synthetic_recovery.csv", recovery)
    lineage = [{"item": "scope", "value": "exact joint expectation over M5.0 acyclic hard extractions"},
               {"item": "abc_area_read", "value": "false"},
               {"item": "s2_s3_inputs", "value": "false"},
               {"item": "predictor_training", "value": "false"},
               {"item": "approximate_reachability", "value": "false"}]
    write_csv(reports / "m5_1_lineage.csv", lineage)
    report = f"""# M5.1 Exact Soft Shared-DAG Representation

This stage defines a differentiable representation, not a QoR predictor or an
ABC experiment. For each of {args.groups} M5.0 acyclic groups, the two binary
selector e-classes are exhaustively extracted as the four joint assignments.
Each hard feature is computed from the memoized reachable shared DAG, so a
reachable EClass is represented once. The soft vector is exactly
`sum_(i,j) softmax(a)[i] softmax(b)[j] f_ij`.

The implementation does not use a node-inclusion independence formula. This
avoids treating parent paths that share selectors as independent. Exact one-hot
probability corners recover every hard vector with maximum error
`{max_corner_error:.1e}`. The maximum central finite-difference error for the
analytic structural-feature derivative is `{max_gradient_error:.3e}`.

There are {duplicate_pairs} duplicate hard-assignment occurrences by topology
hash; they retain identical hard feature rows. {cycle_rejections}/{args.groups}
cycle fixtures were rejected before feature construction. A frontend-only
synthetic sharing cost recovered an exhaustive tie-aware hard optimum for all
{args.groups} groups. This is a representation sanity check, not a claim about
ABC area or predictor/gradient advantage.

Only frontend extraction metrics are features. S2/S3 telemetry, mapped cells,
ABC area, and winners are excluded. The representation remains restricted to
two binary selectors, exact enumeration, and acyclic legal extractions. It
does not establish an independent causal QoR contribution from shared context.

The frozen M5.0-B3 B2-equivalence verifier remains a separate integrity check:
it joins 160/160 candidates and checks mapped area, cells, and CEC without
feeding those values into this representation.
"""
    (reports / "m5_1_exact_soft_shared_dag.md").write_text(report)
    print(json.dumps({"groups": args.groups, "hard_rows": len(hard_rows), "cycle_rejections": cycle_rejections,
                      "max_corner_error": max_corner_error, "max_gradient_error": max_gradient_error}, sort_keys=True))


if __name__ == "__main__":
    main()
