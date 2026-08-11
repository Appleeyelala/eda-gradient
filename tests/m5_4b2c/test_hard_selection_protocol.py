import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from m4_4b2_evaluation_api import evaluate_selected_candidate, select_candidate_from_scores
from m5_4b2c_hard_selection_protocol import (choose_inner_config, conservative_override,
                                               proxy_challenger_pairs, train_only_svd)


def fixture_group():
    return [{"group_id": "synthetic", "candidate_id": candidate, "proxy_score": float(score),
             "area": float(area), "features": {"proxy": float(score), "wl_a": float(candidate)}}
            for candidate, score, area in [(0, 3, 3), (1, 1, 2), (2, 2, 0), (3, 4, 4)]]


def test_exact_three_oriented_pairs_and_group_weight():
    proxy, pairs = proxy_challenger_pairs(fixture_group(), ["proxy", "wl_a"])
    assert proxy == 1 and len(pairs) == 3 and {pair["challenger_id"] for pair in pairs} == {0, 2, 3}
    assert sum(pair["weight"] for pair in pairs) == 1.0
    assert next(pair for pair in pairs if pair["challenger_id"] == 2)["label"] == 1


def test_conservative_override_threshold_and_tie():
    assert conservative_override(1, {0: .54, 2: .53, 3: .1}, .55) == (1, "retain_proxy")
    assert conservative_override(1, {0: .8, 2: .8, 3: .1}, .75) == (0, "override")


def test_lexicographic_selection_and_proxy_fallback():
    rows = [{"model": "A", "net_corrections": 2, "corrections": 5, "new_errors": 3, "mean_regret": .2,
             "tie_aware_recovery": .8, "override_precision": .7, "override_threshold": .65, "regularization": 1},
            {"model": "B", "net_corrections": 2, "corrections": 4, "new_errors": 2, "mean_regret": .2,
             "tie_aware_recovery": .8, "override_precision": .7, "override_threshold": .85, "regularization": 10}]
    assert choose_inner_config(rows)["model"] == "B"
    assert choose_inner_config([{**rows[0], "net_corrections": 0}])["model"] == "D_proxy_only"


def test_train_only_svd_and_numeric_fallback():
    projection, audit = train_only_svd(np.array([[1., 2.], [2., 4.], [3., 6.]]))
    assert projection.shape == (2, 1) and audit["retained_rank"] == 1
    assert train_only_svd(np.array([[np.nan]]))[0] is None


def test_explicit_api_rejects_one_hot_and_keeps_separation():
    try:
        select_candidate_from_scores(np.array([0., 1., 0., 0.]))
        assert False
    except TypeError:
        pass
    choice = select_candidate_from_scores(np.array([2., 1., 1., 3.]))
    assert choice == 1 and evaluate_selected_candidate("fixture", choice, np.array([2., 1., 1., 3.])).regret == 0


def test_lock_records_stop_state():
    lock = json.loads((ROOT / "artifacts/m5_4b2c/protocol_lock.json").read_text())
    assert lock["protocol_preregistered"] and not lock["new_model_training"] and not lock["D3_generated"]
