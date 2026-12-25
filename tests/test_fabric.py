"""Study X23: the independent verifier, fabric/verify.py, on the ledgers recorded on Fabric (F9), and on
altered copies of them, which it must reject. No Fabric is needed."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FABRIC = ROOT / "fabric"
RECORDINGS = sorted(p for p in (FABRIC / "ledgers").glob("*") if (p / "SHA256SUMS").is_file())


def verifier():
    spec = importlib.util.spec_from_file_location("x23_verify", FABRIC / "verify.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def run(ledgers, cases=FABRIC / "cases", tmp_path=None):
    out = (tmp_path or Path(ledgers)) / "report.json"
    code = verifier().main([str(ledgers), "--cases", str(cases), "--json", str(out), "--quiet"])
    return code, json.loads(out.read_text(encoding="utf-8"))


def test_there_is_a_recording():
    assert RECORDINGS


@pytest.mark.parametrize("ledgers", RECORDINGS, ids=lambda p: p.name)
def test_recorded_ledgers_meet_every_prediction(ledgers, tmp_path):
    code, items = run(ledgers, tmp_path=tmp_path)
    failed = [i for i in items if not i["ok"]]
    assert code == 0 and not failed, failed
    assert {i["prediction"] for i in items} == {f"F{n}" for n in range(1, 9)}


@pytest.mark.parametrize("ledgers", RECORDINGS, ids=lambda p: p.name)
def test_digests(ledgers):
    import hashlib
    for line in (ledgers / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(None, 1)
        assert hashlib.sha256((ledgers / name.strip()).read_bytes()).hexdigest() == digest, name


@pytest.fixture
def copy(tmp_path):
    shutil.copytree(RECORDINGS[0], tmp_path / "L")
    shutil.copytree(FABRIC / "cases", tmp_path / "cases")
    return tmp_path


def failures(tmp_path):
    code, items = run(tmp_path / "L", tmp_path / "cases", tmp_path)
    assert code == 1
    return [(i["case"], i["run"], i["check"]) for i in items if not i["ok"]]


def test_an_altered_byte_in_a_block_is_found(copy):
    b = copy / "L" / "C1" / "i" / "blocks" / "7.block"
    raw = bytearray(b.read_bytes())
    raw[len(raw) // 2] ^= 1
    b.write_bytes(raw)
    assert ("C1", "i", "chain of block hashes") in failures(copy)


def test_a_wrong_expected_proof_is_found(copy):
    f = copy / "cases" / "C3.json"
    case = json.loads(f.read_text(encoding="utf-8"))
    case["runs"]["ACGDH"]["expect"]["extract"]["B_proofs"] = ["AD DH GD"]
    f.write_text(json.dumps(case), encoding="utf-8")
    assert [x for x in failures(copy) if x[:2] == ("C3", "ACGDH")]


def test_a_wrong_read_set_is_found(copy):
    f = copy / "cases" / "C1.json"
    case = json.loads(f.read_text(encoding="utf-8"))
    case["runs"]["ii"]["expect"]["reads"]["D"]["CONSENT"] = "A"
    f.write_text(json.dumps(case), encoding="utf-8")
    assert [x for x in failures(copy) if x[:2] == ("C1", "ii")]


def test_a_client_record_that_disagrees_with_the_ledger_is_found(copy):
    f = copy / "L" / "C6" / "trace" / "transactions.json"
    rec = json.loads(f.read_text(encoding="utf-8"))
    rec["steps"][2]["code"] = "MVCC_READ_CONFLICT"
    f.write_text(json.dumps(rec), encoding="utf-8")
    assert [x for x in failures(copy) if x[:2] == ("C6", "trace")]
