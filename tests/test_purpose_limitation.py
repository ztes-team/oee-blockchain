"""Study X24: purpose limitation and readiness for audit on the 170 pairs of Table 13
(experiments/purpose-limitation). The stored results are computed again, and every prediction holds."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "experiments" / "purpose-limitation"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_every_prediction_holds_and_the_supplement_agrees():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["predictions"] == {"P1": True, "P2": True, "P3": True, "P4": True, "P5": True}
    assert res["agrees_with_supplement_dopune_csv"] is True
    assert res["categories"] == {"all": 6, "none": 104, "some": 60}
