"""Study X29: consent under a changing rule, executed on ZTES Minimal in every order
(experiments/consent-on-ztes, systems/consent-renewal)."""
import json
import subprocess
import sys

from conftest import ROOT

STUDY = ROOT / "experiments" / "consent-on-ztes"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_expected_values():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["expected"] == {f"W{i}": True for i in range(1, 7)}
    assert res["executions"] == 69


def test_the_numbers_of_the_elaboration_on_renewal():
    """The supplements found from the executed records equal the table of Elaboration 4."""
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))["renewal"]
    page = (ROOT / "elaborations" / "04-renewal-of-consent.md").read_text(encoding="utf-8")
    split = res["supplement_where_d_is_1"]
    for act, label in (("A", "A, before the renewal"), ("C", "A′, after the renewal")):
        cells = [split.get(f"{act}, {k}", 0) for k in ("always 1", "depends", "always 0")]
        assert "| {} | {} | {} | {} | {} |".format(label, *cells, sum(cells)) in page
