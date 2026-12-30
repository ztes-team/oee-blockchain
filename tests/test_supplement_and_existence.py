"""The conditions of Theorems 8(c) and 9 and of Proposition 12(b)
(checks/complexity-and-extensions/audit_supplement_and_existence.py)."""
import json
import subprocess
import sys

from conftest import ROOT

CHECK = ROOT / "checks" / "complexity-and-extensions"


def test_the_checks_are_computed_again():
    r = subprocess.run([sys.executable, str(CHECK / "audit_supplement_and_existence.py"), "--check"],
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_the_numbers_of_the_readme():
    res = json.loads((CHECK / "audit_supplement_and_existence.json").read_text(encoding="utf-8"))
    text = " ".join((CHECK / "README.md").read_text(encoding="utf-8").split())
    known = res["Theorem 8(c), B after confirmed admission and defining sets"]
    limit, exist = res["Proposition 12(b), inclusion and number"], res["Theorem 9, existence of the proofs"]
    for s in (f"{known['solutions']:,} solutions of {known['formulas']:,} formulas",
              f"{limit['pairs_by_inclusion']:,} pairs of certificates and {limit['purpose_limited_proofs']:,} purpose-limited",
              f"in {limit['systems_where_fewer_bases_cost_more']} of the {limit['systems']:,} systems",
              f"{exist['systems']:,} random systems, with b infinite in {exist['b_infinite']:,}, and in "
              f"{exist['b_infinite_though_a_finite']:,} of these a is finite"):
        assert s in text, s


def test_the_examples_of_section_5_3():
    res = json.loads((CHECK / "audit_supplement_and_existence.json").read_text(encoding="utf-8"))
    assert res["Section 5.3, example on the number of bases"] == {
        "y, z": {"bases_left": 5, "supplement": 1}, "x4": {"bases_left": 4, "supplement": 2}}
    assert res["Section 5.3, example without the condition"] == {
        "bases_left": 2, "supplement_after_D<z": 1, "d": 2}
