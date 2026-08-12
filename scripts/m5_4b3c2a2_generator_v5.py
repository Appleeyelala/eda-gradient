"""Controlled generator v5: bounded exact SOP with distinct reachable factor trees."""
from __future__ import annotations
import hashlib
import random
from pathlib import Path
from m5_4b3c2a2_backend import Candidate, CandidateBundle


def digest(value): return hashlib.sha256(repr(value).encode()).hexdigest()
def minterm(index):
    return "(" + " & ".join((f"pi{i}" if index & (1 << i) else f"~pi{i}") for i in range(4)) + ")"
def signature(minterms): return format(sum(1 << x for x in minterms), "04x")


def expr(terms, mode):
    """Four exact but structurally distinct OR/factor trees; all nodes are reachable."""
    if mode == 0:
        current = terms[0]
        for term in terms[1:]: current = f"({current} | {term})"
        return current
    if mode == 1:
        items = list(terms)
        while len(items) > 1:
            items = [f"({items[i]} | {items[i + 1]})" if i + 1 < len(items) else items[i] for i in range(0, len(items), 2)]
        return items[0]
    if mode == 2:
        pivot = terms[0]
        # x | y == (x & !y) | y; repeated bounded Shannon-style decompositions.
        for term in terms[1:]: pivot = f"(({pivot} & ~({term})) | {term})"
        return pivot
    even = terms[::2]; odd = terms[1::2]
    left = expr(even, 1) if len(even) > 1 else even[0]
    right = expr(odd, 0) if len(odd) > 1 else odd[0]
    return f"({left} | {right})"


def emit(group_id, assignment, minterms):
    source = f"v5src_{group_id}_c{assignment}"
    expression = expr([minterm(index) for index in minterms], assignment)
    return "\n".join([f"module {source}(pi0,pi1,pi2,pi3,y);", "input pi0,pi1,pi2,pi3;", "output y;", f"assign y = {expression};", "endmodule", "", f"module {group_id}_c{assignment}(pi0,pi1,pi2,pi3,y);", "input pi0,pi1,pi2,pi3;", "output y;", "wire q;", f"{source} u_source(pi0,pi1,pi2,pi3,q);", "assign y = q;", "endmodule", ""])


class ControlledGeneratorV5:
    backend_name = "ControlledGeneratorBackend"
    backend_version = "v5"
    families = ("F0_left_deep", "F1_balanced", "F2_shannon", "F3_partitioned", "F4_left_deep", "F5_balanced")
    regimes = ("R0", "R1", "R2", "R3", "R4", "R5")
    topology_regimes = ("left", "balanced", "shannon", "partitioned")
    def build_bundle(self, group_id, seed, family, regime, topology_regime):
        rng = random.Random(seed)
        minterms = tuple(sorted(rng.sample(range(16), 8)))
        sig = signature(minterms); candidates = []
        for assignment in range(4):
            candidates.append(Candidate(f"{group_id}_c{assignment}", assignment, "verilog", "", "", "", sig, {"generator": "v5"}, {"mode": assignment, "minterms": minterms}))
        return CandidateBundle(self.backend_name, self.backend_version, group_id, seed, {"minterms": minterms}, "full_function", digest(minterms), family, regime, topology_regime, {"minterms": minterms}, tuple(candidates))
