"""Study X34: one horizon for a partner and one for an auditor, executed on ZTES Minimal (experiments/two-horizons,
systems/two-horizons)."""
import json
import subprocess
import sys

from conftest import ROOT

STUDY = ROOT / "experiments" / "two-horizons"
SYSTEM = ROOT / "systems" / "two-horizons"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_expected_values_and_the_tables():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["expected"] == {f"W{i}": True for i in range(1, 8)}
    assert res["executions"] == {"A": 210, "B": 126, "C": 11}
    page = (STUDY / "README.md").read_text(encoding="utf-8")
    for regime, x in res["all events before D"].items():
        cells = [f"{x[a]['b']}: {', '.join(map(str, x[a]['totals']))}" for a in ("consent audit", "full audit")]
        assert f"| {regime} | {x['a']} | {', '.join(x['certificates for Q'])} | {cells[0]} | {cells[1]} |" in page
    p = [res["permissions"][a] for a in ("consent audit", "full audit")]
    for label, key in (("cases", "cases"), ("partner and auditor can both decide", "both"), ("only the auditor can", "audit only"),
                       ("only the partner can", "decision only"), ("neither can", "neither"), ("some total exceeds 2b", "some total above 2b")):
        assert f"| {label} | {p[0][key]:,} | {p[1][key]:,} |" in page


def test_the_recipients_read_neither_the_payment_nor_each_other():
    """The horizon of a recipient is the union of its declared inputs. The partner does not read the supplement."""
    bindings = json.loads((SYSTEM / "system.json").read_text(encoding="utf-8"))["bindings"]
    streams = {"governor", "consent", "account", "statement", "message"}
    for name, more in (("partner", set()), ("consent_auditor", {"supplement"}), ("auditor", {"supplement"})):
        read = set()
        for role in ("ontology", "criterion"):
            s = json.loads((SYSTEM / "abstractions" / name / f"{role}.v1.json").read_text(encoding="utf-8"))
            read |= {bindings[b]["from"] for b in s["inputs"]["context"]}
        assert read == streams | more | {name}
