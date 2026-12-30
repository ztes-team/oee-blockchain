"""Study X31: what a citation of the rule is worth to an auditor, executed on ZTES Minimal
(experiments/citations-on-ztes, systems/terms, systems/terms-as-data)."""
import json
import subprocess
import sys

from conftest import ROOT

STUDY = ROOT / "experiments" / "citations-on-ztes"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_expected_values_and_the_table():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["expected"] == {f"W{i}": True for i in range(1, 8)}
    assert res["executions"] == 396
    page = (STUDY / "README.md").read_text(encoding="utf-8")
    for position, variants in res["positions_of_D"].items():
        for key, label in (("C", "with citations"), ("N", "without citations"), ("T", "terms as data")):
            c = variants[key]
            totals = ", ".join(f"{t} ({n})" for t, n in c["totals"].items())
            assert f"| {position} | {label} | {c['a']} | {c['b']} | {c['d']} | {totals} |" in page


def test_the_two_systems_share_their_library_and_the_payment():
    a, b = ROOT / "systems" / "terms", ROOT / "systems" / "terms-as-data"
    assert (a / "lib.py").read_bytes() == (b / "lib.py").read_bytes()
    first, second = (json.loads((s / "system.json").read_text(encoding="utf-8"))["constants"] for s in (a, b))
    for name in ("BALANCE", "W", "THIRD", "OBJECTION", "NOTICE"):
        assert first[name] == second[name]
