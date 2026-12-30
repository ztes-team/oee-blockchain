"""Study X30: a settlement whose audit costs three or five comparisons, executed on ZTES Minimal
(experiments/settlement-on-ztes, systems/settlement)."""
import json
import subprocess
import sys

from conftest import ROOT

STUDY = ROOT / "experiments" / "settlement-on-ztes"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_expected_values_and_the_table():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["expected"] == {f"W{i}": True for i in range(1, 6)}
    assert res["executions"] == 94
    page = (STUDY / "README.md").read_text(encoding="utf-8")
    for label, key in (("Change of the rule G to be established", "all_before_D"),
                       ("G < D known in advance", "all_before_D_and_G_known"),
                       ("Only the streams that the rule reads may be compared", "all_before_D_required_streams_only")):
        c = res[key]
        total = lambda kind: next((v for k, v in c["totals"].items() if kind in k), "—")
        assert f"| {label} | {c['a']} | {c['b']} | {c['d']} | {total('closing')} | {total('receipt')} |" in page
