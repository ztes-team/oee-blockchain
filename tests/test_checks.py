"""The finite checks of the manuscript: the supplement in checks/supplement-v1.25 and the independent
checks in checks/review-v1.25 are unchanged (their own SHA256SUMS), and their programs, run again, give
the stored results. The three programs that execute systems also run when ZTES_MINIMAL_ROOT names a
checkout of ZTES Minimal 0.1.5."""
import hashlib
import os
import subprocess
import sys

import pytest

from conftest import ROOT

FOLDERS = [ROOT / "checks" / "supplement-v1.25", ROOT / "checks" / "review-v1.25"]


@pytest.mark.parametrize("folder", FOLDERS, ids=lambda f: f.name)
def test_the_folder_is_unchanged(folder):
    listed = {}
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        listed[name] = digest
    present = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
               if p.is_file() and "__pycache__" not in p.parts}
    assert present == set(listed) | {"SHA256SUMS"}
    for name, digest in listed.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


@pytest.mark.slow
def test_the_programs_give_the_stored_results():
    cmd = [sys.executable, str(ROOT / "checks" / "run.py")]
    if os.environ.get("ZTES_MINIMAL_ROOT"):
        cmd += ["--ztes", os.environ["ZTES_MINIMAL_ROOT"]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", timeout=1800)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    assert "DIFFERS" not in r.stdout and "agree" in r.stdout.splitlines()[-1]
