"""Runs the finite checks of the manuscript again and compares them with the stored results.

The twelve programs and their tables are in supplement-v1.25/, unchanged; the three programs that
check the statements added in manuscript 1.26 are in review-v1.25/, unchanged. This driver copies
both folders to a temporary directory, checks their digests, runs every program there with the
options its README gives, and compares each output with the stored one. Nothing in the repository is
written.

    python checks/run.py                          # the twelve programs that need only Python
    python checks/run.py --ztes PATH              # all fifteen; PATH is a ZTES Minimal 0.1.5 checkout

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
REVIEW = HERE / "review-v1.25"
PIN = "f322459a95062d5c5587058584c4009d8eedc51f"

# name, arguments, stored output its JSON must equal (None: the program compares by itself and
# stops with an error on any difference), needs ZTES Minimal, statements of the paper and elaborations
PROGRAMS = [
    ("verify", ["verify.py"], "results.json", False, "the payment model; Elaborations 1–3"),
    ("audit", ["audit.py", "results.json"], "audit-results.json", False, "Theorem 3, Lemma 3; Elaborations 1–3, 6"),
    ("criteria", ["criteria.py", "results.json"], "criteria-results.json", False, "Propositions 1–2; Elaborations 2, 4–6"),
    ("evidence", ["evidence.py", "--compare", "."], "evidence-results.json", False, "Theorem 2, Propositions 1–4; Elaborations 4–6"),
    ("extensions", ["extensions.py", "--compare", "."], "extensions-results.json", False, "Corollary 2, Lemma 4, Propositions 5–6; Elaborations 4–6"),
    ("bounds", ["bounds.py", "--compare", "."], "bounds-results.json", False, "Theorem 4; Elaborations 4, 6, 7"),
    ("sharpness", ["sharpness.py", "--compare", "."], "sharpness-results.json", False, "Proposition 7, Theorems 4–6; Elaboration 7"),
    ("joint_prices", ["joint_prices.py", "--compare", "nove_provere"], None, False, "Theorem 5, Proposition 8; Elaboration 7"),
    ("cost_sets", ["cost_sets.py", "--compare", "skupovi"], None, False, "Proposition 9, Theorem 7; Elaboration 8"),
    ("ztes_m2m", ["ztes_m2m.py", "{ztes}", "--compare", "ztes_podaci"], None, True, "the second transfer and the passage; Elaboration 9"),
    ("ztes_order", ["ztes_order.py", "{ztes}", "--compare", "nove_provere"], None, True, "visibility and a rule of the scheduler; Elaboration 9"),
    ("cut_families", ["cut_families.py", "{ztes}", "--compare", "porodice"], None, True, "Proposition 10; Elaboration 9"),
]

# the independent checks of the statements added in manuscript 1.26: name, output folder, the tables
# it must write byte for byte as stored in review-v1.25/test, statements
REVIEW_PROGRAMS = [
    ("audit7", "t7", ["T7.csv", "T7_ideals.csv"], "Theorem 7 (both constructions), the linear construction, Proposition 8′; Elaboration 8"),
    ("audit9", "t9", ["T9.csv", "T9_two_max.csv"], "Proposition 9, Proposition 9′; Elaboration 8"),
    ("audit10", "t10", ["T10_counts.csv", "T10_grid.csv"], "Propositions 10 and 10′; Elaboration 9"),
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
    n = check_digests(REVIEW)
    print(f"review-v1.25: {n} files match SHA256SUMS")
    failed, skipped, ran = [], [], 0
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "supplement"
        shutil.copytree(SUPPLEMENT, work)
        review = Path(tmp) / "review"
        shutil.copytree(REVIEW, review)
        for name, argv, stored, needs_ztes, sections in PROGRAMS:
            if args.only and name not in args.only:
                continue
            if needs_ztes and root is None:
                skipped.append(name)
                print(f"  {name:13} skipped: needs --ztes")
                continue
            cmd = [sys.executable, "-I", "-B", "-X", "utf8"] + [a.replace("{ztes}", str(root)) for a in argv]
            t0 = time.monotonic()
            run = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8")
            secs = time.monotonic() - t0
            ok = run.returncode == 0
            if ok and stored:
                ok = json.loads(run.stdout) == json.loads((work / stored).read_text(encoding="utf-8"))
            verdict = "agrees" if ok else "DIFFERS"
            print(f"  {name:13} {verdict:8} {secs:6.1f} s   {sections}")
            ran += 1
            if not ok:
                failed.append(name)
                sys.stderr.write(run.stderr[-2000:])
        for name, out, tables, sections in REVIEW_PROGRAMS:
            if args.only and name not in args.only:
                continue
            cmd = [sys.executable, "-I", "-B", "-X", "utf8", f"{name}.py", out, "--paper", str(work)]
            t0 = time.monotonic()
            run = subprocess.run(cmd, cwd=review, capture_output=True, text=True, encoding="utf-8")
            secs = time.monotonic() - t0
            ok = run.returncode == 0 and all(
                (review / out / t).read_bytes() == (review / "test" / t).read_bytes() for t in tables)
            verdict = "agrees" if ok else "DIFFERS"
            print(f"  {name:13} {verdict:8} {secs:6.1f} s   {sections}")
            ran += 1
            if not ok:
                failed.append(name)
                sys.stderr.write(run.stderr[-2000:])
    if failed:
        raise SystemExit(f"failed: {', '.join(failed)}")
    total = len(PROGRAMS) + len(REVIEW_PROGRAMS)
    done = f"all {total} programs agree" if ran == total else f"the {ran} programs run agree"
    print(done + (f"; skipped {', '.join(skipped)}" if skipped else ""))


if __name__ == "__main__":
    main()
