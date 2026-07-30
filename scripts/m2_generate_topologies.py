#!/usr/bin/env python3
"""Generate deterministic, equivalent tree-shaped AAG candidates."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

import yaml

from m2_common import canonical_json, sha256_file


def var(index):
    return ("v", index)


def neg(expr):
    return ("n", expr)


def binary(op, left, right):
    return (op, left, right)


def literal(index, inverted):
    return neg(var(index)) if inverted else var(index)


def assoc(op, terms, shape):
    if len(terms) == 1:
        return terms[0]
    if shape == "left":
        value = terms[0]
        for term in terms[1:]:
            value = binary(op, value, term)
        return value
    if shape == "right":
        value = terms[-1]
        for term in reversed(terms[:-1]):
            value = binary(op, term, value)
        return value
    middle = len(terms) // 2
    return binary(op, assoc(op, terms[:middle], shape), assoc(op, terms[middle:], shape))


def evaluate(expr, assignment):
    if expr[0] == "v":
        return bool((assignment >> expr[1]) & 1)
    if expr[0] == "n":
        return not evaluate(expr[1], assignment)
    left, right = evaluate(expr[1], assignment), evaluate(expr[2], assignment)
    return left and right if expr[0] == "a" else left or right


def truth_table(expr, inputs):
    value = sum(int(evaluate(expr, assignment)) << assignment
                for assignment in range(1 << inputs))
    width = max(1, (1 << inputs) // 4)
    return format(value, "0{}x".format(width))


def verilog_expr(expr):
    if expr[0] == "v":
        return "pi{}".format(expr[1])
    if expr[0] == "n":
        return "~(" + verilog_expr(expr[1]) + ")"
    operator = " & " if expr[0] == "a" else " | "
    return "(" + verilog_expr(expr[1]) + operator + verilog_expr(expr[2]) + ")"


def compile_aag(expr, inputs):
    gates = []

    def compile_node(node):
        if node[0] == "v":
            return 2 * (node[1] + 1)
        if node[0] == "n":
            return compile_node(node[1]) ^ 1
        left, right = compile_node(node[1]), compile_node(node[2])
        if node[0] == "o":
            left, right = left ^ 1, right ^ 1
        lhs = 2 * (inputs + len(gates) + 1)
        gates.append((lhs, max(left, right), min(left, right)))
        return lhs ^ (1 if node[0] == "o" else 0)

    output = compile_node(expr)
    lines = ["aag {} {} 0 1 {}".format(inputs + len(gates), inputs, len(gates))]
    lines.extend(str(2 * (index + 1)) for index in range(inputs))
    lines.append(str(output))
    lines.extend("{} {} {}".format(*gate) for gate in gates)
    lines.extend("i{} pi{}".format(index, index) for index in range(inputs))
    lines.extend(["o0 y", "c", "M2 deterministic AST-to-AAG"])
    return "\n".join(lines) + "\n"


def aag_metadata(text):
    lines = text.splitlines()
    _, maximum, inputs, _, outputs, ands = lines[0].split()
    inputs, outputs, ands = int(inputs), int(outputs), int(ands)
    output_lit = int(lines[1 + inputs])
    gate_lines = lines[2 + inputs:2 + inputs + ands]
    fanout = {}
    gate_map = {}
    for line in gate_lines:
        lhs, left, right = map(int, line.split())
        gate_map[lhs // 2] = (left, right)
        for child in (left // 2, right // 2):
            if child > inputs:
                fanout[child] = fanout.get(child, 0) + 1
    tree_like = all(value <= 1 for value in fanout.values())
    memo = {}

    def token(lit):
        inversion = "!" if lit & 1 else ""
        node = lit // 2
        if node <= inputs:
            base = "p{}".format(node - 1)
        else:
            if node not in memo:
                children = sorted(token(child) for child in gate_map[node])
                memo[node] = "&(" + ",".join(children) + ")"
            base = memo[node]
        return inversion + base

    signature = hashlib.sha256(token(output_lit).encode()).hexdigest()
    return {"pi_count": inputs, "po_count": outputs, "aig_nodes": ands,
            "edge_count": 2 * ands, "tree_like": tree_like,
            "structural_signature": signature}


def factor_variants(group_index, dual):
    inputs = 4 + (group_index % 5)
    mask = ((group_index + 3) * 37 + (11 if dual else 5)) & ((1 << inputs) - 1)
    terms = [literal(index, (mask >> index) & 1) for index in range(inputs)]
    factor, rest = terms[0], terms[1:]
    combine, aggregate = ("o", "a") if dual else ("a", "o")
    distributed = [binary(combine, factor, term) for term in rest]
    split_left, split_right = 1, len(rest) - 1
    partial_left = [binary(combine, factor, assoc(aggregate, rest[:split_left], "left")),
                    binary(combine, factor, assoc(aggregate, rest[split_left:], "right"))]
    partial_right = [binary(combine, factor, assoc(aggregate, rest[:split_right], "left")),
                     binary(combine, factor, assoc(aggregate, rest[split_right:], "right"))]
    return inputs, [
        ("factored_left", binary(combine, factor, assoc(aggregate, rest, "left"))),
        ("factored_right", binary(combine, factor, assoc(aggregate, rest, "right"))),
        ("distributed_left", assoc(aggregate, distributed, "left")),
        ("distributed_right", assoc(aggregate, distributed, "right")),
        ("partially_distributed_left", assoc(aggregate, partial_left, "balanced")),
        ("partially_distributed_right", assoc(aggregate, partial_right, "balanced")),
    ]


def mux_variants(group_index):
    # Seven data literals ensure both MUX arms have association choices.
    inputs = 8
    mask = (group_index + 1) * 53
    terms = [literal(index, (mask >> index) & 1) for index in range(inputs)]
    select = terms[0]
    remaining = terms[1:]
    split = len(remaining) // 2
    left_terms, right_terms = remaining[:split], remaining[split:]
    variants = []
    recipes = [("left", "left"), ("left", "right"), ("left", "balanced"),
               ("right", "left"), ("right", "right"), ("right", "balanced")]
    for index, (left_shape, right_shape) in enumerate(recipes):
        d0 = assoc("o", left_terms, left_shape)
        d1 = assoc("a", right_terms, right_shape)
        sop = binary("o", binary("a", neg(select), d0), binary("a", select, d1))
        variants.append(("mux_sop_{}".format(index), sop))
    return inputs, variants


def group_definition(index):
    if index < 20:
        inputs, variants = factor_variants(index, False)
        family = "and_over_or"
    elif index < 40:
        inputs, variants = factor_variants(index - 20, True)
        family = "or_over_and"
    else:
        inputs, variants = mux_variants(index - 40)
        family = "mux_sop_pos"
    return inputs, family, variants


def generate(root, config):
    output_root = root / "artifacts/m2/topologies"
    output_root.mkdir(parents=True, exist_ok=True)
    groups, candidates, seen_truth = [], [], set()
    for group_index in range(config["groups"]):
        group_id = "g{:03d}".format(group_index)
        inputs, family, variants = group_definition(group_index)
        reference_truth = truth_table(variants[0][1], inputs)
        if reference_truth in seen_truth:
            raise ValueError("duplicate Boolean function across groups: " + group_id)
        seen_truth.add(reference_truth)
        signatures = set()
        group_candidates = []
        for candidate_index, (recipe, expr) in enumerate(variants):
            candidate_id = group_id + "_c{:02d}".format(candidate_index)
            candidate_dir = output_root / group_id
            candidate_dir.mkdir(parents=True, exist_ok=True)
            candidate_truth = truth_table(expr, inputs)
            if candidate_truth != reference_truth:
                raise ValueError("rewrite changed truth table: " + candidate_id)
            aag = compile_aag(expr, inputs)
            metadata = aag_metadata(aag)
            if not metadata["tree_like"]:
                raise ValueError("generator produced shared AIG: " + candidate_id)
            if metadata["structural_signature"] in signatures:
                raise ValueError("duplicate topology in group: " + candidate_id)
            signatures.add(metadata["structural_signature"])
            aag_path = candidate_dir / (candidate_id + ".aag")
            verilog_path = candidate_dir / (candidate_id + ".v")
            aag_path.write_text(aag)
            ports = ", ".join(["pi{}".format(i) for i in range(inputs)] + ["y"])
            verilog_path.write_text(
                "module {} ( {} );\n  input {};\n  output y;\n  assign y = {};\nendmodule\n".format(
                    candidate_id, ports, ", ".join("pi{}".format(i) for i in range(inputs)),
                    verilog_expr(expr)))
            row = {"group_id": group_id, "candidate_id": candidate_id,
                   "family": family, "rewrite_source": recipe,
                   "truth_table_hex": candidate_truth,
                   "aiger_path": str(aag_path.relative_to(root)),
                   "source_verilog": str(verilog_path.relative_to(root)),
                   "aiger_sha256": sha256_file(aag_path), **metadata}
            candidates.append(row)
            group_candidates.append(candidate_id)
        if len(group_candidates) != config["candidates_per_group"]:
            raise ValueError("group does not have required candidate count: " + group_id)
        groups.append({"group_id": group_id, "family": family, "pi_count": inputs,
                       "truth_table_hex": reference_truth,
                       "reference_candidate": group_candidates[0],
                       "candidate_ids": group_candidates})
    (root / "artifacts/m2/groups.json").write_text(json.dumps(groups, indent=2, sort_keys=True) + "\n")
    fields = list(candidates[0])
    with (root / "artifacts/m2/candidates.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(candidates)
    return groups, candidates


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    with args.config.open() as handle:
        config = yaml.safe_load(handle)
    groups, candidates = generate(args.root.resolve(), config)
    print(json.dumps({"groups": len(groups), "candidates": len(candidates)}, sort_keys=True))


if __name__ == "__main__":
    main()
