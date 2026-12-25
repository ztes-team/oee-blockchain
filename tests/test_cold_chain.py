"""The cold-chain probe: its files are unchanged (probe/SHA256SUMS), and, when ZTES_MINIMAL_ROOT names
a checkout of ZTES Minimal 0.1.5, running it again gives the stored results and records, and every
stored record replays."""
import hashlib
import os
import subprocess
import sys

import pytest

from conftest import ROOT

HERE = ROOT / "experiments" / "cold-chain"


def test_the_probe_is_unchanged():
    lines = (HERE / "probe" / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    listed = dict(reversed(line.split(maxsplit=1)) for line in lines)
    assert set(listed) == {"README.md", "probe_m2m.py", "results.json", "records.json.gz"}
    for name, digest in listed.items():
        assert hashlib.sha256((HERE / "probe" / name).read_bytes()).hexdigest() == digest, name


@pytest.mark.skipif(not os.environ.get("ZTES_MINIMAL_ROOT"), reason="needs a ZTES Minimal 0.1.5 checkout")
def test_the_probe_runs_again_and_replays():
    r = subprocess.run([sys.executable, str(HERE / "check.py"), "--ztes", os.environ["ZTES_MINIMAL_ROOT"]],
                       capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert r.returncode == 0, r.stdout[-3000:] + r.stderr[-3000:]
    assert "results agree, 26 records agree" in r.stdout
    assert "26 of 26 full replay OK" in r.stdout
