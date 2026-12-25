"""Runs the cold-chain probe again and compares it with the stored results and records.

The probe, its results and its records are in probe/, unchanged. This driver checks their digests,
runs probe/probe_m2m.py in a temporary directory, compares the new results and records with the
stored ones by content, and replays every stored record with the tool of ZTES Minimal.

    python experiments/cold-chain/check.py --ztes PATH

PATH is an unmodified checkout of ZTES Minimal at release 0.1.5 (revision f322459a). The probe names
revision bc3c7a92, seven commits earlier; between the two nothing changed in the substrate (ztes/)
or in the structural-memoization example it uses, and both give the same results and records.
"""
import argparse
import gzip
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROBE = HERE / "probe"
REVISIONS = {"f322459a95062d5c5587058584c4009d8eedc51f": "0.1.5",
             "bc3c7a92cf46315dbb220aa35871d68843e842f5": "the revision the probe names"}


def check_digests():
    for line in (PROBE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        if hashlib.sha256((PROBE / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"probe/{name} does not match SHA256SUMS")


def revision(root):
    head = root / ".git" / "HEAD"
    if not head.is_file():
        return None
    ref = head.read_text().strip()
    if ref.startswith("ref:"):
        target = root / ".git" / ref[4:].strip()
        return target.read_text().strip() if target.is_file() else None
    return ref


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--ztes", type=Path, required=True, help="ZTES Minimal 0.1.5 checkout")
    root = cli.parse_args().ztes.resolve(strict=True)
    rev = revision(root)
    if rev is not None and rev not in REVISIONS:
        raise SystemExit(f"{root} is at {rev}; expected release 0.1.5 (f322459a)")
    check_digests()
    stored_results = json.loads((PROBE / "results.json").read_text(encoding="utf-8"))
    with gzip.open(PROBE / "records.json.gz", "rt", encoding="utf-8") as f:
        stored_records = json.load(f)

    with tempfile.TemporaryDirectory() as tmp:
        records = Path(tmp) / "new-records.json.gz"
        run = subprocess.run([sys.executable, "-I", "-B", str(PROBE / "probe_m2m.py"), str(root), str(records)],
                             cwd=tmp, capture_output=True, text=True, encoding="utf-8")
        if run.returncode:
            raise SystemExit("the probe stopped:\n" + run.stderr[-2000:])
        with gzip.open(records, "rt", encoding="utf-8") as f:
            new_records = json.load(f)
    same_results = json.loads(run.stdout) == stored_results
    same_records = new_records == stored_records
    print(f"probe run again: results {'agree' if same_results else 'DIFFER'}, "
          f"{len(new_records)} records {'agree' if same_records else 'DIFFER'}")

    example = root / "examples" / "computability" / "structural-memoization"
    env = dict(os.environ, PYTHONPATH=str(root))
    replay = subprocess.run([sys.executable, "-B", str(example / "experiment.py"), "--verify", str(PROBE / "records.json.gz")],
                            cwd=root, env=env, capture_output=True, text=True, encoding="utf-8")
    replayed = sum("full replay OK" in line for line in replay.stdout.splitlines())
    print(f"stored records replayed by ZTES Minimal: {replayed} of {len(stored_records)} full replay OK")

    counts = stored_results["counts"]
    for mode in ("direct", "gateway_only", "checked_window"):
        c = counts[mode]
        print(f"  {mode:15} settled {c['settled']}/6, waiting for diagnosis {c['waiting_for_diagnosis']}/6, "
              f"replay {c['replay_ok']}/6")
    if not (same_results and same_records and replay.returncode == 0 and replayed == len(stored_records)):
        raise SystemExit("the cold-chain probe does not agree with its stored results")


if __name__ == "__main__":
    main()
