"""Theorems 8 and 9 and Propositions 12–15 (checks/complexity-and-extensions/audit_formal.py): the program gives its
stored results and reports no violation, and it notices a broken statement."""
import importlib.util
import json
import subprocess
import sys

from conftest import ROOT

FOLDER = ROOT / "checks" / "complexity-and-extensions"


def load():
    spec = importlib.util.spec_from_file_location("audit_formal", FOLDER / "audit_formal.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_program_gives_the_stored_results():
    r = subprocess.run([sys.executable, "-B", str(FOLDER / "audit_formal.py"), "--check"],
                       capture_output=True, text=True, encoding="utf-8", timeout=900)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]


def test_no_statement_is_violated():
    results = json.loads((FOLDER / "audit_formal.json").read_text(encoding="utf-8"))
    assert len(results) == 9
    for name, part in results.items():
        counts = [n for key, n in part.items() if key.startswith("violations")]
        assert counts and not any(counts), name


def test_a_wrong_rule_breaks_the_reduction_of_theorem_8c():
    """Without the clause "or some pair has both events before D" the rule no longer encodes the formula."""
    m = load()
    original = m.qsat_rule

    def wrong(phi, nx, ny):
        rule = original(phi, nx, ny)
        both = [3 << 2 * i for i in range(nx)]
        return lambda k: rule(k) and not any(k & pair == pair for pair in both)

    m.qsat_rule = wrong
    assert m.theorem8c()["violations"] > 0
    m.qsat_rule = original
    assert m.theorem8c()["violations"] == 0
