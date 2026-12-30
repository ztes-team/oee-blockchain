"""Proposition 7′ and Theorems 8(a) and 9 under H2 (checks/complexity-and-extensions/audit_first_proof.py)."""
import json
import subprocess
import sys

from conftest import ROOT

CHECK = ROOT / "checks" / "complexity-and-extensions"


def test_the_checks_are_computed_again():
    r = subprocess.run([sys.executable, str(CHECK / "audit_first_proof.py"), "--check"], capture_output=True,
                       text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_numbers_of_the_readme():
    res = json.loads((CHECK / "audit_first_proof.json").read_text(encoding="utf-8"))
    text = (CHECK / "README.md").read_text(encoding="utf-8")
    second = res["Proposition 7', construction (ii)"]["choices_of_a_b_d_E"]
    first = res["Proposition 7', construction (i), E = {m}, under H2"]
    graphs = res["Theorem 9 under H2"]
    assert f"all {second} choices" in text
    assert f"all {first['triples']} triples" in text and f"{first['also_by_exhaustive_search']} of them also" in text
    pairs, true = (sum(g[k] for g in graphs) for k in ("pairs_of_graphs", "positive"))
    assert f"{pairs} pairs of graphs" in text and f"{true} of them true" in text
    assert f"{res['Theorem 8(a), every source']['families']} families" in text
