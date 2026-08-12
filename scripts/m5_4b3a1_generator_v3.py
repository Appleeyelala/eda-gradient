"""V3 generator for the D3 identity-capacity qualification stream.

The parser intentionally retains reachable AND/OR DAG structure.  This emitter
therefore changes real, function-preserving context DAGs, never identifiers or
textual formatting, to create candidate identities.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import shutil
import time
from pathlib import Path

from m5_1_soft_shared_dag import candidate_frontend_features
from m5_2b_build_features import feature_names, topology_descriptors
from m5_4b1_build_larger_development import cec


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def minterm(value):
    return "(" + " & ".join((f"pi{bit}" if value & (1 << bit) else f"!pi{bit}") for bit in range(4)) + ")"


def ordered_or_tree(parts, rng):
    parts = list(parts)
    while len(parts) > 1:
        left = parts.pop(rng.randrange(len(parts)))
        right = parts.pop(rng.randrange(len(parts)))
        parts.append(f"({left} | {right})")
    return parts[0]


def _identity_context(seed, input_name="q", output_name="y", prefix="u"):
    """Return a reachable, parser-visible identity circuit for q.

    Each layer is either ``previous & 1`` or ``previous | 0``.  The 1/0
    networks themselves have varied ordered fanin, depth, support, polarity,
    and reconvergence.  The parser retains these nodes in the shared DAG.
    """
    rng = random.Random(seed)
    lines = []
    previous = input_name
    layers = 4 + rng.randrange(8)
    for index in range(layers):
        a, b = rng.sample(range(4), 2)
        kind = rng.randrange(4)
        if kind == 0:
            identity = f"(pi{a} | !pi{a})"
            operation = "&"
        elif kind == 1:
            identity = f"((pi{a} | !pi{a}) & (pi{b} | !pi{b}))"
            operation = "&"
        elif kind == 2:
            identity = f"(pi{a} & !pi{a})"
            operation = "|"
        else:
            identity = f"((pi{a} & !pi{a}) | (pi{b} & !pi{b}))"
            operation = "|"
        wire = f"{prefix}{index}"
        lines.append(f"wire {wire}; assign {wire} = {previous} {operation} {identity};")
        previous = wire
    return " ".join(lines) + f" assign {output_name} = {previous};"


def emit(gid, candidate, minterms, token):
    """Emit assignment ``2*a+b`` from one source and two binary contexts."""
    choice_a, choice_b = divmod(candidate, 2)
    source_rng = random.Random(digest(["v3-source-tree", token]))
    source = ordered_or_tree([minterm(value) for value in minterms], source_rng)
    # A and B are independent selector alternatives.  Both are identity
    # contexts; their composition preserves the Boolean source function.
    context_a = _identity_context(digest(["v3-selector-a", token, choice_a]), "q", "z", "ua")
    context_b = _identity_context(digest(["v3-selector-b", token, choice_b]), "z", "y", "ub")
    source_name = f"d3v3_src_{gid}"
    return (
        f"module {source_name} (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; "
        f"assign y = {source}; endmodule\n"
        f"module {gid}_c{candidate} (pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; "
        f"wire q,z; {source_name} u_source(pi0,pi1,pi2,pi3,q); {context_a} {context_b} endmodule\n"
    )


def load_registry(root):
    result = {key: set() for key in ("function", "source", "context", "candidate", "parser", "net")}
    for path in root.glob("artifacts/**/*.jsonl"):
        if "m5_4b3a1" in str(path):
            continue
        try:
            values = [json.loads(line) for line in path.read_text().splitlines() if line]
        except Exception:
            continue

        def visit(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    target = {
                        "function_signature": "function", "source_function_signature": "function",
                        "source_topology_hash": "source", "embedded_context_hash": "context",
                        "candidate_topology_hash": "candidate", "topology_hash": "candidate",
                        "parser_topology_hash": "parser", "frontend_topology_hash": "parser",
                        "netlist_sha256": "net",
                    }.get(key)
                    if target:
                        result[target].add(str(item))
                    if isinstance(item, (dict, list)):
                        visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
        visit(values)
    for path in root.glob("artifacts/m5_4b3a_invalid_v*/**/*.v"):
        result["net"].add(sha(path))
    return result


def _append_jsonl(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as handle:
        handle.write(json.dumps(row, sort_keys=True) + "\n")
        handle.flush()


def _remove(paths):
    for path in paths:
        Path(path).unlink(missing_ok=True)


def generate(root, cfg):
    rng = random.Random(cfg["qualification_seed"])
    registry = load_registry(root)
    schema = hashlib.sha256("\n".join(feature_names()).encode()).hexdigest()
    out = root / "artifacts/m5_4b3a1"
    netdir = out / "qualification_netlists"
    netdir.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "qualification_manifest.progress.jsonl"
    rejection_path = out / "qualification_rejections.jsonl"
    progress_path = out / "qualification_progress.jsonl"
    for path in (manifest_path, rejection_path, progress_path):
        path.unlink(missing_ok=True)

    accepted, rejections, progress = [], [], []
    consecutive_parser_rejections = 0
    started = time.monotonic()
    for index in range(cfg["qualification_groups"]):
        family = cfg["families"][index % len(cfg["families"])]
        regime = cfg["regimes"][(index // len(cfg["families"])) % len(cfg["regimes"])]
        for local_attempt in range(1, cfg["max_attempts_per_group"] + 1):
            token = rng.getrandbits(63)
            minterms = tuple(sorted(rng.sample(range(16), cfg["source_minterm_count"])))
            function_signature = format(sum(1 << value for value in minterms), "04x")
            gid = f"qv3_{index:03d}"
            source_hash = digest(["v3-source", token, minterms, family, regime])
            context_hash = digest(["v3-context", token, family, regime])
            if function_signature in registry["function"] or source_hash in registry["source"] or context_hash in registry["context"]:
                row = {"attempt": len(rejections) + 1, "group_index": index, "family": family, "regime": regime, "reason": "historical_group_identity", "token": token}
                rejections.append(row); _append_jsonl(rejection_path, row); continue

            candidates, created = [], []
            failure = None
            for candidate in range(4):
                path = netdir / f"{gid}_a{local_attempt:03d}_c{candidate}.v"
                path.write_text(emit(gid, candidate, minterms, token))
                created.append(path)
                net_hash = sha(path)
                try:
                    parser_hash, frontend = candidate_frontend_features(path)
                    topology_hash, descriptors = topology_descriptors(path)
                    finite = all(math.isfinite(float(value)) for value in {**frontend, **descriptors}.values())
                except Exception:
                    finite = False; parser_hash = topology_hash = ""
                if not finite:
                    failure = "parser_or_feature_failure"; break
                seen_candidate = {item["candidate_topology_hash"] for item in candidates}
                seen_parser = {item["parser_topology_hash"] for item in candidates}
                if topology_hash in registry["candidate"] or parser_hash in registry["parser"] or net_hash in registry["net"]:
                    failure = "historical_parser_identity"; break
                if topology_hash in seen_candidate or parser_hash in seen_parser:
                    failure = "within_group_parser_identity"; break
                candidates.append({
                    "candidate_id": f"{gid}_c{candidate}", "assignment_id": candidate,
                    "choice_a": candidate // 2, "choice_b": candidate % 2,
                    "netlist_path": str(path.relative_to(root)), "netlist_sha256": net_hash,
                    "candidate_topology_hash": topology_hash, "parser_topology_hash": parser_hash,
                    "features": {**frontend, **descriptors}, "feature_schema_hash": schema,
                })
            if failure:
                _remove(created)
                row = {"attempt": len(rejections) + 1, "group_index": index, "family": family, "regime": regime, "reason": failure, "token": token}
                rejections.append(row); _append_jsonl(rejection_path, row)
                consecutive_parser_rejections += failure.endswith("parser_identity")
                if consecutive_parser_rejections >= cfg["max_consecutive_parser_identity_rejections"]:
                    raise RuntimeError("stagnation: parser identity rejection limit")
                continue

            reference = root / candidates[0]["netlist_path"]
            if not all(cec(root, reference, root / candidate["netlist_path"]) for candidate in candidates):
                _remove(created)
                row = {"attempt": len(rejections) + 1, "group_index": index, "family": family, "regime": regime, "reason": "candidate_reference_cec", "token": token}
                rejections.append(row); _append_jsonl(rejection_path, row); continue

            group = {
                "status": "generator_qualification_only", "eligible_for_training": False,
                "eligible_for_evaluation": False, "eligible_for_formal_d3": False,
                "group_id": gid, "family": family, "regime": regime,
                "function_signature": function_signature, "source_topology_hash": source_hash,
                "embedded_context_hash": context_hash, "generation_token": token, "candidates": candidates,
            }
            accepted.append(group); _append_jsonl(manifest_path, group)
            detail = {"accepted_groups": len(accepted), "attempts_for_group": local_attempt, "rejections_total": len(rejections), "family": family, "regime": regime, "elapsed_seconds": time.monotonic() - started}
            progress.append(detail); _append_jsonl(progress_path, detail)
            registry["function"].add(function_signature); registry["source"].add(source_hash); registry["context"].add(context_hash)
            registry["candidate"].update(candidate["candidate_topology_hash"] for candidate in candidates)
            registry["parser"].update(candidate["parser_topology_hash"] for candidate in candidates)
            registry["net"].update(candidate["netlist_sha256"] for candidate in candidates)
            consecutive_parser_rejections = 0
            break
        else:
            raise RuntimeError(f"capacity failure at group {index}")

    final_path = out / "qualification_manifest.jsonl"
    shutil.copyfile(manifest_path, final_path)
    return accepted, rejections, progress
