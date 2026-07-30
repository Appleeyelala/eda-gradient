#!/usr/bin/env python3
"""Shared, deterministic data helpers for M2."""

import csv
import hashlib
import json
import math
from pathlib import Path


RESULT_FIELDS = [
    "group_id", "candidate_id", "config_sha256", "status", "failure_reason",
    "pi_count", "po_count", "aig_nodes", "depth", "edge_count",
    "tree_like", "structural_signature", "aiger_sha256", "truth_table_hex",
    "cut_count", "match_count", "selected_cells", "m0_area",
    "mockturtle_area", "mockturtle_cells", "abc_fixed_area",
    "abc_fixed_cells", "abc_reference_area", "abc_reference_cells",
    "reference_cec", "m0_cec", "mockturtle_cec", "abc_fixed_cec",
    "abc_reference_cec", "runtime_seconds",
]


def canonical_json(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(Path(path).read_bytes())


def config_fingerprint(config, root):
    material = dict(config)
    for key in ("library", "library_manifest"):
        material[key + "_sha256"] = sha256_file(Path(root) / config[key])
    return sha256_bytes(canonical_json(material).encode())


def load_areas(path):
    with Path(path).open(newline="") as handle:
        return {row["cell_name"]: float(row["area"]) for row in csv.DictReader(handle)}


def blif_cells_and_area(path, areas):
    cells = {}
    for line in Path(path).read_text().splitlines():
        if line.startswith(".gate "):
            cell = line.split()[1]
            if cell not in areas:
                raise ValueError("mapped BLIF uses unknown cell: " + cell)
            cells[cell] = cells.get(cell, 0) + 1
    return cells, round(sum(areas[cell] * count for cell, count in cells.items()), 12)


def topology_metrics(topology):
    nodes = {node["id"]: node for node in topology["nodes"]}
    pi_ids = {item["node"] for item in topology["ordered_pis"]}
    internal = {node_id for node_id, node in nodes.items()
                if not node["is_pi"] and not node["is_constant"]}
    internal_fanout = {node_id: 0 for node_id in internal}
    edge_count = 0
    for node_id in internal:
        for fanin in nodes[node_id]["fanins"]:
            edge_count += 1
            if fanin["node"] in internal_fanout:
                internal_fanout[fanin["node"]] += 1
    tree_like = all(value <= 1 for value in internal_fanout.values())

    pi_order = {node: index for index, node in enumerate(
        item["node"] for item in topology["ordered_pis"])}
    memo = {}

    def token(node_id):
        if node_id in memo:
            return memo[node_id]
        node = nodes[node_id]
        if node["is_constant"]:
            result = "0"
        elif node_id in pi_ids:
            result = "p{}".format(pi_order[node_id])
        else:
            children = []
            for fanin in node["fanins"]:
                children.append(("!" if fanin["complemented"] else "") + token(fanin["node"]))
            result = "&(" + ",".join(sorted(children)) + ")"
        memo[node_id] = result
        return result

    output = topology["outputs"][0]
    root_token = ("!" if output["complemented"] else "") + token(output["node"])

    depths = {}
    for node in topology["nodes"]:
        if node["is_constant"] or node["is_pi"]:
            depths[node["id"]] = 0
        else:
            depths[node["id"]] = 1 + max(depths[x["node"]] for x in node["fanins"])
    return {
        "edge_count": edge_count,
        "depth": depths[output["node"]],
        "tree_like": tree_like,
        "max_internal_fanout": max(internal_fanout.values(), default=0),
        "structural_signature": sha256_bytes(root_token.encode()),
        "structural_token": root_token,
    }


def average_ranks(values):
    order = sorted(range(len(values)), key=lambda index: (values[index], index))
    result = [0.0] * len(values)
    position = 0
    while position < len(order):
        end = position + 1
        while end < len(order) and values[order[end]] == values[order[position]]:
            end += 1
        rank = (position + 1 + end) / 2.0
        for index in order[position:end]:
            result[index] = rank
        position = end
    return result


def spearman(xs, ys):
    if len(xs) != len(ys) or len(xs) < 2:
        return None
    rx, ry = average_ranks(xs), average_ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    numerator = sum((x - mx) * (y - my) for x, y in zip(rx, ry))
    dx = math.sqrt(sum((x - mx) ** 2 for x in rx))
    dy = math.sqrt(sum((y - my) ** 2 for y in ry))
    return None if dx == 0 or dy == 0 else numerator / (dx * dy)
