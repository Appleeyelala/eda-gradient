"""Explicit, runtime-checked candidate selection and evaluation primitives.

Scores are minimized.  A selected candidate is deliberately represented by an
integer only; this module never treats a score vector as a selected candidate.
"""
from dataclasses import dataclass
import numbers
import numpy as np


DEFAULT_TIE_TOLERANCE = 1e-9


@dataclass(frozen=True)
class SelectionMetrics:
    selected_candidate_id: int
    selected_abc_area: float
    minimum_abc_area: float
    regret: float
    exact_abc_optimum_recovery: bool
    tie_aware_abc_optimum_recovery: bool


def _candidate_id(value, candidate_count):
    if isinstance(value, (bool, np.bool_)) or not isinstance(value, numbers.Integral):
        raise TypeError("selected_candidate_id must be a non-boolean integer")
    value = int(value)
    if not 0 <= value < candidate_count:
        raise ValueError(f"selected_candidate_id {value} outside 0..{candidate_count - 1}")
    return value


def validate_candidate_scores(candidate_scores, candidate_count):
    """Return a finite one-dimensional floating score vector of fixed length.

    A literal binary one-hot vector is rejected as ambiguous: it belongs to a
    representation/hardening path, never to the area-score selection API.
    """
    values = np.asarray(candidate_scores)
    if values.ndim != 1:
        raise TypeError("candidate_scores must be a one-dimensional score vector")
    if len(values) != candidate_count:
        raise ValueError(f"candidate_scores length {len(values)} != candidate count {candidate_count}")
    if not np.issubdtype(values.dtype, np.floating):
        raise TypeError("candidate_scores must have floating dtype; candidate IDs are not scores")
    if not np.isfinite(values).all():
        raise ValueError("candidate_scores contains NaN or Inf")
    values = values.astype(float, copy=False)
    if np.all((values == 0.0) | (values == 1.0)) and np.count_nonzero(values == 1.0) == 1:
        raise TypeError("one-hot vectors are not candidate score vectors; pass the integer candidate ID to evaluate_selected_candidate")
    return values


def select_candidate_from_scores(candidate_scores, candidate_count=4):
    """Choose the lowest finite score, breaking ties by the smallest ID."""
    return int(np.argmin(validate_candidate_scores(candidate_scores, candidate_count)))


def encode_joint_choice(choice_a, choice_b):
    for label, value in (("choice_a", choice_a), ("choice_b", choice_b)):
        if isinstance(value, (bool, np.bool_)) or not isinstance(value, numbers.Integral) or value not in (0, 1):
            raise ValueError(f"{label} must be integer 0 or 1")
    return 2 * int(choice_a) + int(choice_b)


def decode_joint_choice(candidate_id):
    candidate_id = _candidate_id(candidate_id, 4)
    return candidate_id // 2, candidate_id % 2


def evaluate_selected_candidate(group_id, selected_candidate_id, abc_area_by_candidate, tie_tolerance=DEFAULT_TIE_TOLERANCE, candidate_ids=None, topology_hashes=None):
    """Evaluate an already selected integer candidate; does not run argmin."""
    areas = np.asarray(abc_area_by_candidate)
    if areas.ndim != 1 or not np.issubdtype(areas.dtype, np.floating):
        raise TypeError("abc_area_by_candidate must be a one-dimensional floating vector")
    if not np.isfinite(areas).all():
        raise ValueError(f"{group_id}: abc areas contain NaN or Inf")
    selected = _candidate_id(selected_candidate_id, len(areas))
    if candidate_ids is not None and topology_hashes is not None:
        if len(candidate_ids) != len(areas) or len(topology_hashes) != len(areas):
            raise ValueError(f"{group_id}: candidate/topology manifest length mismatch")
        if not candidate_ids[selected] or not topology_hashes[selected]:
            raise ValueError(f"{group_id}: candidate/topology join missing for candidate {selected}")
    best = float(np.min(areas))
    selected_area = float(areas[selected])
    return SelectionMetrics(selected, selected_area, best, selected_area - best,
                            selected == int(np.argmin(areas)),
                            abs(selected_area - best) <= tie_tolerance)
