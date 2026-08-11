import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from m4_4b2_evaluation_api import evaluate_selected_candidate, select_candidate_from_scores
from m5_4b2b_nested_cv import _pair_rows, make_inner_folds


def test_corrected_locks_and_baseline():
    lock = json.loads((ROOT / "artifacts/m5_4b1c/canonical_proxy_baseline_lock.json").read_text())
    split = json.loads((ROOT / "artifacts/m5_4b1a/combined_split_lock.json").read_text())
    assert lock["fingerprint"] == "f7ce5c02f23fb0b405ce8329061e5a8a4b3846f04d78a04fe751582afb308078"
    assert split["fingerprint"] == "77f81a133c73efe96cc9aac92087295dae4794f6cc806d77b0c6fe2b9fc80ce2"


def test_frozen_p3_membership_uses_corrected_sources_only():
    manifest = json.loads((ROOT / "artifacts/m5_4b1a/combined_split_manifest.json").read_text())
    p3a = manifest["P3_dataset_source_held_out"]["P3-A"]
    p3b = manifest["P3_dataset_source_held_out"]["P3-B"]
    assert len(p3a["test_groups"]) == 200 and all(group.startswith("D1:") for group in p3a["test_groups"])
    assert len(p3b["test_groups"]) == 500 and all(group.startswith("D2:") for group in p3b["test_groups"])


def test_explicit_selection_and_tie_break():
    choice = select_candidate_from_scores(np.array([2.0, 1.0, 1.0, 3.0]))
    result = evaluate_selected_candidate("g", choice, np.array([2.0, 1.0, 1.0, 3.0]))
    assert choice == 1 and result.regret == 0.0


def test_component_inner_split_and_pair_construction():
    groups = ["g0", "g1", "g2", "g3"]
    components = {group: "c01" if group in ("g0", "g1") else group for group in groups}
    folds = make_inner_folds(groups, components, 4, 17, "audit")
    assert any({"g0", "g1"}.issubset(set(fold)) for fold in folds)
    rows = [{"group": "g", "assignment_id": i, "area": float(i), "values": {}} for i in range(4)]
    pairs, targets, weights = _pair_rows(rows, np.arange(8, dtype=float).reshape(4, 2))
    assert pairs.shape == (6, 2) and targets.shape == (6,) and np.all(weights == 1.0 / 6.0)
