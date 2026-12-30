"""Recompute and compare the finite checks of Lemma 8, Theorems 7D and 7E and study X31."""
import argparse
from difflib import unified_diff
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1] / "experiments" / "citations-on-ztes" / "runs.csv"
CHECKS = (
    "check_lemma8.py",
    "check_7d.py",
    "u8_witnesses.py",
    "incidence_check.py",
    "incidence_independent.py",
    "verify_X31.py",
)


def normalize(text):
    """Accept LF, CRLF and CR files. Preserve internal whitespace and order."""
    return text.replace("\r\n", "\n").replace("\r", "\n").removesuffix("\n")


def run(name, study):
    command = [sys.executable, "-I", "-B", "-X", "utf8", str(HERE / name)]
    if name == "verify_X31.py":
        command.append(str(study))
    proc = subprocess.run(command, cwd=HERE, capture_output=True, encoding="utf-8")
    if proc.returncode or proc.stderr:
        raise SystemExit(f"FAIL: {name} (exit {proc.returncode})\n{proc.stdout}{proc.stderr}")
    return f"[{name}]\n{normalize(proc.stdout)}"


def main():
    if not __debug__:
        raise SystemExit("Run without -O or -OO. The checks require assertions.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true",
                        help="show computed rows instead of comparing expected.txt")
    parser.add_argument("--runs", type=Path, default=STUDY,
                        help="alternate path to the X31 runs.csv file")
    args = parser.parse_args()
    study = args.runs.resolve()
    if not study.is_file():
        parser.error(f"X31 table not found at {study}")
    actual = "\n\n".join(run(name, study) for name in CHECKS)
    if args.show:
        print(actual)
        return
    expected = normalize((HERE / "expected.txt").read_text(encoding="utf-8-sig"))
    if actual != expected:
        diff = unified_diff(expected.split("\n"), actual.split("\n"),
                            fromfile="expected.txt", tofile="computed", lineterm="")
        raise SystemExit("FAIL: the computed rows differ.\n" + "\n".join(diff))
    print("PASS: Lemma 8, Theorems 7D and 7E, and both incidence checks")
    print("PASS: X31, 396 attempts and 312 verification cost profiles")


if __name__ == "__main__":
    main()
