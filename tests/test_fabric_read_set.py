"""Study X28: what the block of the decision itself discloses (experiments/fabric-read-set), and the
signatures of the recorded ledgers (fabric/signatures.py). No Fabric is needed."""
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "experiments" / "fabric-read-set"
RECORDINGS = sorted(p for p in (ROOT / "fabric" / "ledgers").iterdir() if p.is_dir())


@pytest.fixture(scope="module")
def signatures():
    spec = importlib.util.spec_from_file_location("x23_signatures", ROOT / "fabric" / "signatures.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_expected_values():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["expected"] == {"V1": False, "V1 corrected": True, "V2": True, "V3": True, "V4": True, "V5": True}
    assert {c: (v["Q"]["with_read_sets"], v["B"]["with_read_sets"]) for c, v in res["further_blocks"].items()} == {
        "C2": ([0], [1]), "C3": ([0], [1]), "C4": ([0], [0])}


def test_every_signature_is_valid(signatures):
    assert len(RECORDINGS) == 2
    for directory in RECORDINGS:
        ledgers, total, problems = signatures.check_recording(directory)
        assert (ledgers, problems) == (15, [])
        assert total["endorsement"] == 262 and min(total.values()) > 100


def test_a_changed_signature_is_found(signatures):
    """A client's signature is changed and the chain of hashes repaired: verify.py cannot see it."""
    V = signatures.V
    raws = V.load_blocks(RECORDINGS[0] / "C2" / "acD" / "blocks")
    k = len(raws) - 1
    block = V.decode_block(raws[k])
    env = block["data"][0]
    old = V.one(V.fields(env), 2)
    new = old[:-1] + bytes([old[-1] ^ 1])
    bad = env.replace(old, new)
    raw = raws[k].replace(env, bad).replace(block["data_hash"], hashlib.sha256(bad).digest())
    assert V.check_chain(raws[:k] + [raw]) == []
    problems, _ = signatures.check_ledger(raws[:k] + [raw])
    assert any("client signature" in p for p in problems)
    assert any("ordering signature" in p for p in problems)
