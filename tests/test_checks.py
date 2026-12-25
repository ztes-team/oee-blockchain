"""The finite checks of the manuscript: the supplement in checks/supplement-v1.25 is unchanged (its
own SHA256SUMS), and its programs, run again, give the stored results. The three programs that execute
systems also run when ZTES_MINIMAL_ROOT names a checkout of ZTES Minimal 0.1.5."""
import hashlib
import os
import subprocess
import sys

import pytest

from conftest import ROOT

SUPPLEMENT = ROOT / "checks" / "supplement-v1.25"


def test_the_supplement_is_unchanged():
    listed = {}
    for line in (SUPPLEMENT / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        listed[name] = digest
    present = {p.relative_to(SUPPLEMENT).as_posix() for p in SUPPLEMENT.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    assert present == set(listed) | {"SHA256SUMS"}
    for name, digest in listed.items():
        assert hashlib.sha256((SUPPLEMENT / name).read_bytes()).hexdigest() == digest, name


@pytest.mark.slow
def test_the_programs_give_the_stored_results():
    cmd = [sys.executable, str(ROOT / "checks" / "run.py")]
    if os.environ.get("ZTES_MINIMAL_ROOT"):
        cmd += ["--ztes", os.environ["ZTES_MINIMAL_ROOT"]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=1800)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    assert "DIFFERS" not in r.stdout and "agree" in r.stdout.splitlines()[-1]
