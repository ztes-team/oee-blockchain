"""The checks of the statements added in manuscript 1.36 (checks/review-v1.36)."""
import json
import subprocess
import sys

from conftest import ROOT

CHECK = ROOT / "checks" / "review-v1.36"


def test_the_checks_are_computed_again():
    r = subprocess.run([sys.executable, str(CHECK / "audit_names_and_branches.py"), "--check"], capture_output=True,
                       text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_numbers_of_the_readme():
    res = json.loads((CHECK / "results.json").read_text(encoding="utf-8"))
    text = (CHECK / "README.md").read_text(encoding="utf-8")
    basis = res["Proposition 12', proofs of B and the evaluation"]
    branch, final = res["Section 5.2, branches"], res["Section 5.2, final block of the decision"]
    for n, words in ((basis["cases"], "random systems of up to six events"),
                     (basis["outcome_proofs_differ"], "of the 3,000"), (basis["accepted_only_differs"], "of the 3,000"),
                     (branch["pairs_of_branches"], "pairs of branches"),
                     (branch["same_length_and_weight_other_Q"], "with another Q"),
                     (branch["proofs_of_B_from_direct_sources"], "proofs"),
                     (branch["proof_of_Q_fails_though_Q_is_the_same"], "pairs some proof does"),
                     (final["orders"], "orders of up to five events")):
        assert f"{n:,} {words}" in text, (n, words)
