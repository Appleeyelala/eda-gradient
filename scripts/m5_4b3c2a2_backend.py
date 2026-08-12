"""Backend-neutral candidate bundle contracts for controlled and future E-graph engines."""
from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Candidate:
    candidate_id: str
    assignment_id: int
    representation: str
    parser_identity: str
    candidate_topology_identity: str
    canonical_netlist_identity: str
    function_signature: str
    provenance: dict
    construction_trace: dict


@dataclass(frozen=True)
class CandidateBundle:
    backend_name: str
    backend_version: str
    group_id: str
    source_seed: int
    source_design: dict
    window_id: str
    reference_identity: str
    family: str
    regime: str
    topology_regime: str
    rewrite_or_construction_trace: dict
    candidates: tuple[Candidate, ...]


class CandidateBackend(Protocol):
    backend_name: str
    backend_version: str
    def build_bundle(self, group_id: str, seed: int, family: str, regime: str, topology_regime: str) -> CandidateBundle: ...
