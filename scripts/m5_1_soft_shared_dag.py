#!/usr/bin/env python3
"""Exact soft representation over finite, acyclic shared-DAG extractions.

This module deliberately enumerates the two binary selector assignments.  It
does not estimate node inclusion probabilities and does not inspect ABC data.
Each hard feature vector is obtained from the memoized M5.0 extraction, where
an EClass is instantiated at most once.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
from typing import Mapping, Sequence

import torch

from m5_0_shared_dag import ENode, ExtractionError, SharedDAG, decode, encode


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


class _ExprParser:
    """Small parser for the frozen emitter's non-ANSI AND/OR/INV expressions."""
    def __init__(self, text):
        self.tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*|[~&|()]", text)
        self.pos = 0

    def parse(self):
        value = self._or()
        if self.pos != len(self.tokens):
            raise ExtractionError("unparsed Verilog expression")
        return value

    def _or(self):
        value = self._and()
        while self._take("|"):
            value = ("OR", value, self._and())
        return value

    def _and(self):
        value = self._atom()
        while self._take("&"):
            value = ("AND", value, self._atom())
        return value

    def _atom(self):
        inv = self._take("~")
        if self._take("("):
            value = self._or()
            if not self._take(")"):
                raise ExtractionError("unclosed Verilog expression")
        elif self.pos < len(self.tokens):
            value = ("WIRE", self.tokens[self.pos]); self.pos += 1
        else:
            raise ExtractionError("empty Verilog expression")
        return ("INV", value) if inv else value

    def _take(self, token):
        if self.pos < len(self.tokens) and self.tokens[self.pos] == token:
            self.pos += 1
            return True
        return False


def _module_texts(text):
    modules = {}
    for match in re.finditer(r"module\s+(\w+)\s*\([^;]*\);(.*?)endmodule", text, re.S):
        modules[match.group(1)] = match.group(2)
    return modules


def verilog_shared_dag(path: str | Path) -> SharedDAG:
    """Parse one frozen M5.0-B wrapper into a memoized shared Boolean DAG.

    The wrapper has one source-module instance and a top module whose wires are
    emitted in deterministic order.  The parser intentionally accepts only
    this conservative emitter grammar; unsupported syntax fails closed.
    """
    text = Path(path).read_text()
    modules = _module_texts(text)
    if len(modules) < 2:
        raise ExtractionError("expected source and wrapper modules")
    top_name = list(modules)[-1]; body = modules[top_name]
    source_match = re.search(r"(\w+)\s+u_source\s*\(([^;]+)\);", body)
    if not source_match:
        raise ExtractionError("expected frozen source instance")
    source_name = source_match.group(1)
    source_body = modules.get(source_name)
    if source_body is None:
        raise ExtractionError("missing source module")
    source_assign = re.search(r"assign\s+y\s*=\s*(.*?);", source_body, re.S)
    if not source_assign:
        raise ExtractionError("missing source assignment")
    assignments = {name: expr.strip() for name, expr in re.findall(r"assign\s+(\w+)\s*=\s*(.*?);", body, re.S)}
    if "y" not in assignments:
        raise ExtractionError("missing wrapper output assignment")
    nodes, order, memo = {}, [], {}
    def materialize(ast, env):
        kind = ast[0]
        if kind == "WIRE":
            name = ast[1]
            if name in env: return env[name]
            node = "pi_" + name
            if node not in nodes:
                if not name.startswith("pi"):
                    raise ExtractionError("unresolved Verilog wire: " + name)
                nodes[node] = ENode("PI", pi=int(name[2:])); order.append(node)
            return node, False
        if kind == "INV":
            child, inv = materialize(ast[1], env); return child, not inv
        op, left, right = ast
        lnode, linv = materialize(left, env); rnode, rinv = materialize(right, env)
        key = (op, lnode, linv, rnode, rinv)
        node = memo.get(key)
        if node is None:
            node = "n_%04d" % len(memo); memo[key] = node
            nodes[node] = ENode(op, ((lnode, linv), (rnode, rinv))); order.append(node)
        return node, False
    source_ast = _ExprParser(source_assign.group(1)).parse()
    source_value = materialize(source_ast, {})
    env = {"q": source_value}
    for name, expr in assignments.items():
        if name == "y": continue
        env[name] = materialize(_ExprParser(expr).parse(), env)
    root, root_inv = materialize(_ExprParser(assignments["y"]).parse(), env)
    if root_inv:
        # Preserve complemented PO without inventing a node; represent it as an
        # explicit inverter edge by adding a one-input legal node is outside the
        # M5.0 operator set, so reject unsupported top-level polarity here.
        raise ExtractionError("top-level complemented output unsupported")
    return SharedDAG(root, nodes, order)


def candidate_frontend_features(path: str | Path) -> tuple[str, dict]:
    dag = verilog_shared_dag(path)
    metrics = dag.metrics()
    return dag.topology_hash(), {name: metrics[name] for name in FEATURE_NAMES}
