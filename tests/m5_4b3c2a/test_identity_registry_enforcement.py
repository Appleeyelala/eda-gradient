import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from m5_4b3c2a_atomic_group_acceptance import commit_group, evaluate_group_identity_acceptance


FIELDS = ("function_signature", "group_identity", "source_topology_hash", "embedded_context_hash", "candidate_topology_hash", "parser_topology_hash", "netlist_sha256", "stable_key")


def registry(): return defaultdict(set)
def bundle(prefix="x"):
 return {"function_signature":prefix+"f","group_identity":prefix+"g","source_topology_hash":prefix+"s","embedded_context_hash":prefix+"e","candidates":[{"assignment_id":n,"candidate_topology_hash":prefix+"ct"+str(n),"parser_topology_hash":prefix+"pt"+str(n),"netlist_sha256":prefix+"n"+str(n),"stable_key":prefix+"k"+str(n)} for n in range(4)]}


def test_atomic_acceptance_rejects_historical_and_internal_collisions():
 frozen, accepted = registry(), registry(); group = bundle()
 assert evaluate_group_identity_acceptance(group, frozen, accepted).accepted
 commit_group(group, accepted)
 duplicate = evaluate_group_identity_acceptance(group, frozen, accepted)
 assert not duplicate.accepted and duplicate.reason == "internal_run_identity_overlap"
 historical = bundle("h"); frozen["function_signature"].add(historical["function_signature"])
 rejected = evaluate_group_identity_acceptance(historical, frozen, registry())
 assert not rejected.accepted and rejected.field == "function_signature"


def test_group_bundle_contract_is_all_or_nothing():
 frozen, accepted = registry(), registry(); group = bundle(); group["candidates"][3]["parser_topology_hash"] = group["candidates"][2]["parser_topology_hash"]
 result = evaluate_group_identity_acceptance(group, frozen, accepted)
 assert not result.accepted and result.field == "parser_topology_hash" and not any(accepted.values())


def test_invalid_batch_is_not_valid_d4():
 status = json.loads((ROOT / "reports/m5_4b3c2a_invalid_batch_status.json").read_text())
 assert status["valid_formal_D4_groups"] == 0 and not status["eligible_for_mapping"]
