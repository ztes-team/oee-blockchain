"""Study X25: what a verifier receives from the recorded Fabric ledgers (experiments/fabric-disclosure).
The stored results are computed again from the ledgers, and every prediction holds. No Fabric is needed."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDY = ROOT / "experiments" / "fabric-disclosure"


def test_the_results_are_computed_again():
    r = subprocess.run([sys.executable, str(STUDY / "run.py"), "--check"], capture_output=True, text=True,
                       encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "results agree" in r.stdout


def test_every_prediction_holds():
    res = json.loads((STUDY / "results.json").read_text(encoding="utf-8"))
    assert res["predictions"] == {"M1": True, "M2": True, "M3": True}
    assert res["runs"] == 20
