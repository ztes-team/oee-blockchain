"""The systems in examples/ are copies of ZTES Minimal 0.1.5: their digests are those listed in
examples/SHA256SUMS.txt, and each runs to the end stated in its system.json and replays (R2)."""
import hashlib
import subprocess
import sys

import pytest

from conftest import ROOT

EXAMPLES = ROOT / "examples"
SYSTEMS = ["payment", "passage/snapshot"]


def test_the_copies_have_the_listed_digests():
    listed = {}
    for line in (EXAMPLES / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        digest, path = line.split(maxsplit=1)
        listed[path] = digest
    present = {str(p.relative_to(EXAMPLES)).replace("\\", "/") for p in EXAMPLES.rglob("*")
               if p.is_file() and p.name not in ("SHA256SUMS.txt", "README.md") and "__pycache__" not in p.parts}
    assert present == set(listed)
    for path, digest in listed.items():
        assert hashlib.sha256((EXAMPLES / path).read_bytes()).hexdigest() == digest, path


@pytest.mark.parametrize("name", SYSTEMS)
def test_the_system_meets_its_expected_end_and_replays(name):
    r = subprocess.run([sys.executable, "-m", "ztes", "run", str(EXAMPLES / name)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]
    assert "R2  replay of" in r.stdout and ": OK" in r.stdout
    assert "Expect  OK" in r.stdout
