"""Runs the finite checks of the manuscript again and compares them with the stored results.

The twelve programs and their tables are in supplement-v1.25/, unchanged. This driver copies that
folder to a temporary directory, checks its digests, runs every program there with the options its
README gives, and compares each output with the stored one. Nothing in the repository is written.

    python checks/run.py                          # the nine programs that need only Python
    python checks/run.py --ztes PATH              # all twelve; PATH is a ZTES Minimal 0.1.5 checkout

PATH must be an unmodified checkout of ZTES Minimal at revision f322459a (release 0.1.5):

    git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
    git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUPPLEMENT = HERE / "supplement-v1.25"
PIN = "f322459a95062d5c5587058584c4009d8eedc51f"

# name, arguments, stored output its JSON must equal (None: the program compares by itself and
# stops with an error on any difference), needs ZTES Minimal, sections of the manuscript
PROGRAMS = [
    ("verify", ["verify.py"], "results.json", False, "§§4.7.1–4.7.6, B.1–B.2"),
    ("audit", ["audit.py", "results.json"], "audit-results.json", False, "Theorem 3, Lemma 3, B.3"),
    ("criteria", ["criteria.py", "results.json"], "criteria-results.json", False, "Propositions 1–2, §§4.7.3, 4.7.7–4.7.8, B.4"),
    ("evidence", ["evidence.py", "--compare", "."], "evidence-results.json", False, "§§4.2.2–4.2.6, 4.3.6, 4.7.8–4.7.9, A.4, B.5"),
    ("extensions", ["extensions.py", "--compare", "."], "extensions-results.json", False, "Corollary 2, Lemma 4, Propositions 5–6, B.6"),
    ("bounds", ["bounds.py", "--compare", "."], "bounds-results.json", False, "Theorem 4, B.7"),
    ("sharpness", ["sharpness.py", "--compare", "."], "sharpness-results.json", False, "Proposition 7, Theorems 4–6, B.8"),
    ("joint_prices", ["joint_prices.py", "--compare", "nove_provere"], None, False, "Theorem 5 (Table 19), Proposition 8, B.8"),
    ("cost_sets", ["cost_sets.py", "--compare", "skupovi"], None, False, "Proposition 9, Theorem 7 (Table 20), B.10"),
    ("ztes_m2m", ["ztes_m2m.py", "{ztes}", "--compare", "ztes_podaci"], None, True, "§§4.9.1–4.9.2 (Table 15), B.9"),
    ("ztes_order", ["ztes_order.py", "{ztes}", "--compare", "nove_provere"], None, True, "§§4.9.1–4.9.3 (Table 16), B.9"),
    ("cut_families", ["cut_families.py", "{ztes}", "--compare", "porodice"], None, True, "Proposition 10 (§4.9.4), B.10"),
]


def check_digests(folder):
    listed = {}
    for line in (folder / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        listed[name.lstrip("*")] = digest
    present = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    extra = present - set(listed) - {"SHA256SUMS"}
    missing = set(listed) - present
    wrong = [n for n, d in listed.items() if n in present
             and hashlib.sha256((folder / n).read_bytes()).hexdigest() != d]
    if extra or missing or wrong:
        raise SystemExit(f"supplement digests: extra {sorted(extra)}, missing {sorted(missing)}, changed {wrong}")
    return len(listed)


def ztes_revision(root):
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
    cli.add_argument("--ztes", type=Path, help="ZTES Minimal 0.1.5 checkout, for the three programs that execute systems")
    cli.add_argument("--only", nargs="+", metavar="NAME", help="run only these programs")
    args = cli.parse_args()

    root = None
    if args.ztes:
        root = args.ztes.resolve(strict=True)
        rev = ztes_revision(root)
        if rev is not None and rev != PIN:
            raise SystemExit(f"{root} is at {rev}, not at {PIN} (release 0.1.5)")

    n = check_digests(SUPPLEMENT)
    print(f"supplement-v1.25: {n} files match SHA256SUMS")
    failed, skipped = [], []
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "supplement"
        shutil.copytree(SUPPLEMENT, work)
        for name, argv, stored, needs_ztes, sections in PROGRAMS:
            if args.only and name not in args.only:
                continue
            if needs_ztes and root is None:
                skipped.append(name)
                print(f"  {name:13} skipped: needs --ztes")
                continue
            cmd = [sys.executable, "-I", "-B"] + [a.replace("{ztes}", str(root)) for a in argv]
            t0 = time.monotonic()
            run = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8")
            secs = time.monotonic() - t0
            ok = run.returncode == 0
            if ok and stored:
                ok = json.loads(run.stdout) == json.loads((work / stored).read_text(encoding="utf-8"))
            verdict = "agrees" if ok else "DIFFERS"
            print(f"  {name:13} {verdict:8} {secs:6.1f} s   {sections}")
            if not ok:
                failed.append(name)
                sys.stderr.write(run.stderr[-2000:])
    if failed:
        raise SystemExit(f"failed: {', '.join(failed)}")
    ran = [name for name, *_ in PROGRAMS if (not args.only or name in args.only) and name not in skipped]
    done = "all twelve programs agree" if len(ran) == len(PROGRAMS) else f"the {len(ran)} programs run agree"
    print(done + (f"; skipped {', '.join(skipped)}" if skipped else ""))


if __name__ == "__main__":
    main()
