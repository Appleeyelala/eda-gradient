#!/usr/bin/env python3
"""Exact soft representation over finite, acyclic shared-DAG extractions.

This module deliberately enumerates the two binary selector assignments.  It
does not estimate node inclusion probabilities and does not inspect ABC data.
Each hard feature vector is obtained from the memoized M5.0 extraction, where
an EClass is instantiated at most once.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence

import torch

from m5_0_shared_dag import ExtractionError, decode, encode


FEATURE_NAMES = (
    "unique_dag_node_count",
    "tree_unfolded_node_count",
    "operator_count",
    "inversion_edge_count",
    "shared_node_count",
    "max_fanout",
    "reconvergence_count",
    "logic_depth",
    "reachable_eclass_count",
)


@dataclass(frozen=True)
class HardExtraction:
    assignment_id: int
    choice_a: int
    choice_b: int
    topology_hash: str
    features: tuple[float, ...]


def hard_extractions(graph, selector_eclasses: Sequence[str] = ("a", "b")) -> tuple[HardExtraction, ...]:
    """Enumerate the four reachable hard assignments in canonical order."""
    if len(selector_eclasses) != 2:
        raise ValueError("M5.1 exact representation requires two binary selector eclasses")
    left, right = selector_eclasses
    rows = []
    for choice_a in range(2):
        for choice_b in range(2):
            assignment_id = encode(choice_a, choice_b)
            dag = graph.extract({left: choice_a, right: choice_b})
            metrics = dag.metrics()
            rows.append(HardExtraction(
                assignment_id, choice_a, choice_b, dag.topology_hash(),
                tuple(float(metrics[name]) for name in FEATURE_NAMES),
            ))
    return tuple(rows)


def feature_tensor(rows: Sequence[HardExtraction], *, dtype=torch.float64) -> torch.Tensor:
    if len(rows) != 4 or [row.assignment_id for row in rows] != [0, 1, 2, 3]:
        raise ValueError("hard rows must be the four canonical assignments 00, 01, 10, 11")
    return torch.tensor([row.features for row in rows], dtype=dtype)


def selector_probabilities(logits_a: torch.Tensor, logits_b: torch.Tensor, temperature: float = 1.0):
    """Return exact independent selector and joint assignment probabilities."""
    if logits_a.shape != (2,) or logits_b.shape != (2,):
        raise ValueError("each selector must have exactly two logits")
    if not temperature > 0:
        raise ValueError("temperature must be positive")
    pa = torch.softmax(logits_a / temperature, dim=0)
    pb = torch.softmax(logits_b / temperature, dim=0)
    # Flattening row-major agrees with encode(a, b) == 2*a + b.
    return pa, pb, (pa[:, None] * pb[None, :]).reshape(4)


def exact_soft_features(rows: Sequence[HardExtraction], logits_a: torch.Tensor, logits_b: torch.Tensor,
                        temperature: float = 1.0) -> tuple[torch.Tensor, torch.Tensor]:
    """Exact E[f_hard] with selector correlation retained by joint enumeration."""
    joint = selector_probabilities(logits_a, logits_b, temperature)[2]
    features = feature_tensor(rows, dtype=joint.dtype).to(joint.device)
    return joint @ features, joint


def exact_soft_features_from_joint(rows: Sequence[HardExtraction], joint: torch.Tensor) -> torch.Tensor:
    """Probability-form helper used for exact one-hot corner checks."""
    if joint.shape != (4,) or not torch.isclose(joint.sum(), torch.ones((), dtype=joint.dtype, device=joint.device)):
        raise ValueError("joint must be a normalized vector of four assignment probabilities")
    if bool((joint < 0).any()):
        raise ValueError("joint probabilities must be nonnegative")
    return joint @ feature_tensor(rows, dtype=joint.dtype).to(joint.device)


def synthetic_sharing_cost(rows: Sequence[HardExtraction], *, dtype=torch.float64) -> torch.Tensor:
    """A frontend-only diagnostic cost, intentionally unrelated to ABC area."""
    features = feature_tensor(rows, dtype=dtype)
    index = {name: i for i, name in enumerate(FEATURE_NAMES)}
    return (
        3.0 * features[:, index["unique_dag_node_count"]]
        + features[:, index["inversion_edge_count"]]
        + 0.5 * features[:, index["logic_depth"]]
        + 2.0 * features[:, index["shared_node_count"]]
    )


def exhaustive_synthetic_optimum(rows: Sequence[HardExtraction]) -> tuple[int, torch.Tensor]:
    costs = synthetic_sharing_cost(rows)
    return int(torch.argmin(costs).item()), costs


def hard_assignment_from_logits(logits_a: torch.Tensor, logits_b: torch.Tensor) -> int:
    return encode(int(torch.argmax(logits_a).item()), int(torch.argmax(logits_b).item()))
