"""Reproduce the finite checks for Event Order and the Cost of Auditing Decisions under Evolving Rules."""

import argparse
from dataclasses import dataclass
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Task:
    stdout: str | None = None
    files: tuple[str, ...] = ()
    args: tuple[str, ...] = ()


TASKS = {
    "recheck": Task("original.json"),
    "families": Task("families.json"),
    "checks": Task(files=("paths.csv", "results.json")),
    "two_blocks": Task(files=("two_blocks.json",)),
    "parity": Task(files=("parity.json",)),
    "worst": Task("worst.json"),
    "worst_direct": Task("worst_direct.json"),
    "three": Task("three.json"),
    "boolean": Task("boolean.json"),
    "grid": Task("grid.json"),
    "finite": Task("finite.json"),
    "verify7b": Task(files=("verify7b.csv",)),
    "interval_edge": Task("interval_edge.txt"),
    "all_orders": Task("all_orders.txt"),
    "six_events": Task("six_events.txt"),
    "spectrum": Task("spectrum.txt"),
    "verify_interval_transversals": Task(
        "interval_summary.json", ("interval_cases.csv",),
        ("--max-b", "10", "--csv", "interval_cases.csv"),
    ),
    "interval_families": Task("interval_families.txt", ("family_counts.csv",)),
    "nested": Task("nested.txt", ("nested_counts.csv",)),
    "five": Task("five.json"),
    "profiles": Task("profiles.json"),
    "criterion": Task("criterion.json"),
    "profile_realizations": Task("profile_realizations.json"),
}

INTERVAL = (
    "interval_edge", "all_orders", "six_events", "spectrum",
    "verify_interval_transversals", "interval_families", "nested", "five",
)


def compare(filename, text):
    reference = (ROOT / "expected" / filename).read_text(encoding="utf-8")
    if filename.endswith(".json"):
        matches = json.loads(text) == json.loads(reference)
    else:
        matches = text.splitlines() == reference.splitlines()
    if not matches:
        raise SystemExit(f"FAIL {filename} differs from its reference")
    print("PASS", filename, flush=True)


def run(program):
    task = TASKS[program]
    # Some checks import sibling modules or write output next to the script.
    # A fresh copy per run prevents stale data and leaves the source tree intact.
    with TemporaryDirectory(prefix="event-order-") as work:
        base = Path(work).resolve()
        for name in TASKS:
            shutil.copyfile(ROOT / (name + ".py"), base / (name + ".py"))
        print("Running", program + ".py", flush=True)
        process = subprocess.run(
            [sys.executable, "-E", "-S", "-B", "-X", "utf8", program + ".py", *task.args],
            cwd=base,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            check=True,
            encoding="utf-8",
        )
        if task.stdout:
            compare(task.stdout, process.stdout)
        for filename in task.files:
            compare(filename, (base / filename).read_text(encoding="utf-8"))
    return int(task.stdout is not None) + len(task.files)


def main():
    if sys.version_info < (3, 10) or not __debug__:
        raise SystemExit("Use Python 3.10 or later with assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", action="store_true",
                        help="Run the eight full-interval checks for a < b.")
    parser.add_argument("programs", nargs="*", metavar="CHECK",
                        help="Run selected checks only. Choices: " + ", ".join(TASKS))
    args = parser.parse_args()
    if args.interval and args.programs:
        parser.error("Use either --interval or a list of check names.")
    requested = [p.removesuffix(".py") for p in args.programs]
    unknown = [p for p in requested if p not in TASKS]
    if unknown:
        parser.error("Unknown check " + ", ".join(unknown))
    selected = INTERVAL if args.interval else list(dict.fromkeys(requested)) or list(TASKS)
    matches = sum(run(name) for name in selected)
    files = "file" if matches == 1 else "files"
    programs = "program" if len(selected) == 1 else "programs"
    print(f"Matched {matches} reference {files} from {len(selected)} {programs}.")


if __name__ == "__main__":
    main()
