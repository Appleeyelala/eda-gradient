import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from m5_1_soft_shared_dag import candidate_frontend_features
from m5_4b3a1_generator_v3 import emit


def groups():
    return [json.loads(line) for line in (ROOT / "artifacts/m5_4b3a1/qualification_manifest.jsonl").read_text().splitlines() if line]


def test_invalid_attempts_are_isolated():
    status = json.loads((ROOT / "reports/m5_4b3a_invalid_attempt_status.json").read_text())
    assert status["generator_v1_status"] == "invalid_capacity_function_signature"
    assert status["generator_v2_status"] == "invalid_capacity_parser_topology_identity"
    assert (ROOT / "artifacts/m5_4b3a_invalid_v2").is_dir()


def test_seed_domains_and_qualification_exclusion():
    cfg = json.loads((ROOT / "configs/m5_4b3a1_generator_v3_qualification.json").read_text())
    assert len({cfg["qualification_seed"], cfg["pilot_seed"], cfg["formal_seed"], cfg["split_seed"]}) == 4
    assert all(group["status"] == "generator_qualification_only" and not group["eligible_for_formal_d3"] for group in groups())


def test_parser_visible_structure_is_deterministic_and_not_text_identity(tmp_path):
    first = tmp_path / "a.v"; second = tmp_path / "b.v"; renamed = tmp_path / "renamed.v"
    first.write_text(emit("fixture", 0, (1, 2, 4, 8, 16), 11))
    second.write_text(emit("fixture", 0, (1, 2, 4, 8, 16), 11))
    renamed.write_text(first.read_text().replace("fixture", "different_text_name"))
    assert candidate_frontend_features(first)[0] == candidate_frontend_features(second)[0]
    assert candidate_frontend_features(first)[0] == candidate_frontend_features(renamed)[0]


def test_qualification_identity_and_group_cardinality():
    data = groups(); candidates = [candidate for group in data for candidate in group["candidates"]]
    assert len(data) == 100 and len(candidates) == 400
    assert all(len(group["candidates"]) == 4 for group in data)
    assert all([(candidate["assignment_id"], candidate["choice_a"], candidate["choice_b"]) for candidate in group["candidates"]] == [(0, 0, 0), (1, 0, 1), (2, 1, 0), (3, 1, 1)] for group in data)
    assert len({candidate["candidate_topology_hash"] for candidate in candidates}) == 400
    assert len({candidate["parser_topology_hash"] for candidate in candidates}) == 400
    assert all(candidate["feature_schema_hash"] == candidates[0]["feature_schema_hash"] for candidate in candidates)


def test_all_families_and_regimes_have_qualification_samples():
    data = groups()
    assert len({group["family"] for group in data}) == 8
    assert len({group["regime"] for group in data}) == 6


def test_formal_and_zero_label_gates():
    assert not (ROOT / "artifacts/m5_4b3a/d3_formal_manifest.jsonl").exists()
    assert not (ROOT / "artifacts/m5_4b3a/d3_pre_abc_lock.json").exists()
    assert not (ROOT / "artifacts/m5_4b3a/d3_split_lock.json").exists()


def test_qualification_lock_and_verifier():
    completed = subprocess.run([sys.executable, "scripts/m5_4b3a1_verify_generator_qualification.py", "--root", str(ROOT)], cwd=ROOT, capture_output=True, text=True)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert '"qualification_candidates": 400' in completed.stdout


def test_lock_hash_covers_config():
    lock = json.loads((ROOT / "artifacts/m5_4b3a1/generator_v3_qualification_lock.json").read_text())
    actual = hashlib.sha256((ROOT / "configs/m5_4b3a1_generator_v3_qualification.json").read_bytes()).hexdigest()
    assert lock["config_sha256"] == actual
