"""Future-only conservative hard-selection protocol primitives.

These functions are deliberately data-agnostic.  B2C invokes them only on
synthetic fixtures; D3 is required before any fitting or inner-CV execution.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
import numpy as np

from m4_4b2_evaluation_api import select_candidate_from_scores


def proxy_challenger_pairs(group, feature_names, tie_tolerance=1e-9):
    """Build exactly three challenger-minus-proxy examples from a four-row group."""
    ordered = sorted(group, key=lambda row: row["candidate_id"])
    if [row["candidate_id"] for row in ordered] != [0, 1, 2, 3]:
        raise ValueError("candidate IDs must be canonical 0..3")
    proxy = select_candidate_from_scores(np.asarray([row["proxy_score"] for row in ordered], dtype=float))
    pairs = []
    for challenger, row in enumerate(ordered):
        if challenger == proxy:
            continue
        pairs.append({"group_id": ordered[0]["group_id"], "proxy_id": proxy, "challenger_id": challenger,
                      "x_pair": np.asarray([row["features"][name] - ordered[proxy]["features"][name] for name in feature_names], dtype=float),
                      "label": int(row["area"] < ordered[proxy]["area"] - tie_tolerance), "weight": 1.0 / 3.0})
    if len(pairs) != 3 or sum(pair["weight"] for pair in pairs) != 1.0:
        raise AssertionError("each group must yield exactly three equally weighted pairs")
    return proxy, pairs


def conservative_override(proxy_id, challenger_probabilities, threshold):
    """Choose proxy by default; ties among passing challengers use smallest ID."""
    finite = {int(key): float(value) for key, value in challenger_probabilities.items()}
    if not all(np.isfinite(value) for value in finite.values()):
        return proxy_id, "proxy_only_numeric_failure"
    passing = [(candidate, probability) for candidate, probability in finite.items() if probability >= threshold]
    if not passing:
        return proxy_id, "retain_proxy"
    best_probability = max(probability for _, probability in passing)
    return min(candidate for candidate, probability in passing if probability == best_probability), "override"


def choose_inner_config(rows):
    """Frozen lexicographic rule; return proxy-only if none has positive net corrections."""
    qualified = [row for row in rows if row["net_corrections"] > 0 and row["corrections"] > row["new_errors"]]
    if not qualified:
        return {"model": "D_proxy_only", "reason": "no_qualifying_inner_config"}
    def key(row):
        regularization = row.get("regularization", 0.0)
        return (-row["net_corrections"], row["mean_regret"], -row["tie_aware_recovery"],
                -row["override_precision"], -row["override_threshold"], -regularization)
    return min(qualified, key=key)


def train_only_svd(matrix, relative_tolerance=1e-10):
    """Return deterministic train-fitted right-singular projection or proxy fallback."""
    matrix = np.asarray(matrix, dtype=float)
    if matrix.ndim != 2 or not np.isfinite(matrix).all():
        return None, {"fallback": "proxy_only_numeric_failure"}
    _, singular, right = np.linalg.svd(matrix, full_matrices=False)
    if len(singular) == 0 or singular[0] == 0:
        return None, {"fallback": "proxy_only_rank_zero"}
    retained = singular / singular[0] >= relative_tolerance
    if not retained.any():
        return None, {"fallback": "proxy_only_rank_zero"}
    projection = right[retained].T
    digest = hashlib.sha256(projection.tobytes()).hexdigest()
    return projection, {"singular_values": singular.tolist(), "retained_rank": int(retained.sum()),
                        "condition_number": float(singular[0] / singular[retained][-1]), "projection_hash": digest}


def protocol_fingerprint(lock_without_fingerprint):
    return hashlib.sha256(json.dumps(lock_without_fingerprint, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
