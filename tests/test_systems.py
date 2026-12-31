"""The systems of this repository: each runs to the end stated in its system.json and replays (R2).
For debit-rule-change, the checks of the cause of §4.8: both versions of the debit rule judged on the
same constructed inputs."""
import subprocess
import sys

import pytest

from conftest import ROOT

SYSTEMS = ROOT / "systems"


@pytest.mark.parametrize("name", ["debit-rule-change", "consent-renewal", "settlement", "terms", "terms-as-data", "two-horizons"])
def test_the_system_meets_its_expected_end_and_replays(name):
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(SYSTEMS / name)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert "R2  replay of" in r.stdout and ": OK" in r.stdout
    assert "Expect  OK" in r.stdout


def test_the_two_refusals_leave_no_event():
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(SYSTEMS / "debit-rule-change")],
                       capture_output=True, text=True, timeout=600)
    refused = [line for line in r.stdout.splitlines() if "debit" in line and "→ false" in line]
    assert len(refused) == 2
    assert '"no": 1, "amount": 30' in refused[0] and '"no": 3, "amount": 20' in refused[1]


def judge(ref, credits, debits, w):
    from ztes.model.epistemic import prepared
    from ztes.model.language import evaluate
    from ztes.system.system import System
    spec = System(str(SYSTEMS / "debit-rule-change")).specs[ref]
    env = {**spec.get("constants", {}), "credits": credits, "debits": debits, "w": w}
    return evaluate(spec["body"], env, prepared(spec).ns)


def order(no, amount, to, recipient=True):
    return {"no": no, "amount": amount, "to": to, "sig_owner": True, "sig_recipient": recipient}


def test_the_checks_of_the_cause():
    d1, d2 = "debit/criterion.v1", "debit/criterion.v2"
    c100 = [{"to": "a", "amount": 100, "by": "authority"}]
    e4 = order(1, 60, "b")
    assert judge(d1, c100, [], e4) and not judge(d2, c100, [], e4)          # d2 refuses e4 ...
    assert judge(d2, c100, [], order(1, 50, "b"))                            # ... only for the limit of 50
    e6 = order(2, 30, "c")
    assert judge(d1, c100, [e4], e6) and judge(d2, c100, [e4], e6)           # both admit e6
    unsigned = order(2, 30, "c", recipient=False)
    assert judge(d1, c100, [e4], unsigned) and not judge(d2, c100, [e4], unsigned)
