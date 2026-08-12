"""Single-coordinator, all-or-nothing identity acceptance for four-candidate bundles."""
from dataclasses import dataclass

GROUP_FIELDS = ("function_signature", "group_identity", "source_topology_hash", "embedded_context_hash")
CANDIDATE_FIELDS = ("candidate_topology_hash", "parser_topology_hash", "netlist_sha256", "stable_key")


@dataclass(frozen=True)
class Acceptance:
    accepted: bool
    reason: str
    field: str = ""
    source: str = ""


def rows(group):
    result = []
    for candidate in group["candidates"]:
        result.append({**{key: group.get(key) for key in GROUP_FIELDS}, **{key: candidate.get(key) for key in CANDIDATE_FIELDS}})
    return result


def evaluate_group_identity_acceptance(group, frozen, accepted):
    candidates = group.get("candidates", [])
    if [candidate.get("assignment_id") for candidate in candidates] != [0, 1, 2, 3]:
        return Acceptance(False, "group_bundle_contract", "assignment_id")
    bundle = rows(group)
    for field in (*GROUP_FIELDS, *CANDIDATE_FIELDS):
        values = [row.get(field) for row in bundle]
        if any(value is None or value == "" for value in values):
            return Acceptance(False, "missing_identity_field", field)
        # Group facts repeat across candidates; candidate fields must be 4-way unique.
        if field in CANDIDATE_FIELDS and len(set(values)) != 4:
            return Acceptance(False, "group_candidate_identity_duplicate", field)
        if any(value in frozen[field] for value in set(values)):
            return Acceptance(False, "historical_identity_overlap", field, "frozen_historical_registry")
        if any(value in accepted[field] for value in set(values)):
            return Acceptance(False, "internal_run_identity_overlap", field, "accepted_run_registry")
    return Acceptance(True, "accepted")


def commit_group(group, accepted):
    """Called only by the coordinator after a successful evaluation."""
    for row in rows(group):
        for field, value in row.items():
            accepted[field].add(value)
