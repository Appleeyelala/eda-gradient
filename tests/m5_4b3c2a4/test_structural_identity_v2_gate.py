import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from m5_4b3b1_common import norm_blif_hash


def write(path, text):
    path.write_text(text)
    return norm_blif_hash(path)


def test_legacy_blif_hash_does_not_preserve_sharing_identity(tmp_path):
    # Both networks implement (a & b) | (a & b).  The first shares the
    # internal node; the second has two independently reachable copies.
    shared = write(tmp_path / "shared.blif", ".model x\n.inputs a b\n.outputs y\n.names a b n\n11 1\n.names n n y\n1- 1\n-1 1\n.end\n")
    duplicated = write(tmp_path / "duplicated.blif", ".model x\n.inputs a b\n.outputs y\n.names a b n1\n11 1\n.names a b n2\n11 1\n.names n1 n2 y\n1- 1\n-1 1\n.end\n")
    assert shared == duplicated
