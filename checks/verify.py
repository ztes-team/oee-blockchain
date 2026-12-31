"""Runs the checks of this repository and prints one line for each.

    python checks/verify.py             # the finite checks and the recorded Fabric ledgers, under a minute
    python checks/verify.py --long      # also the two long suites, several minutes
    python checks/verify.py --studies   # the registered studies, executed again on ZTES Minimal

The first two need Python 3.10 or later and nothing else. The third needs the packages in requirements.txt.
Each check runs in a process of its own, recomputes its numbers and compares them with the stored ones. No file
is written. The exit status is 0 only if every check passes. --list prints the commands without running them.
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLOUD, TESTNET = "fabric/ledgers/cloud-2026-12-25", "fabric/ledgers/testnet-2026-12-25"
EXTRA = "checks/complexity-and-extensions/"

# command, what it checks
FINITE = [
    ("checks/examples/article.py --check", "the small examples of the article"),
    ("checks/examples/notes.py --check", "the examples of the notes to the proofs"),
    ("checks/examples/appendix.py --check", "the constructions of Appendix A"),
    ("checks/examples/changing_rule.py --check", "Lemma 7, independent changes of the rule"),
    ("checks/examples/purpose.py --check", "what a cheaper audit reveals (§6.2)"),
    ("checks/examples/two_horizons.py --check", "Proposition 8″, separate permissions and partial audits (§6.4)"),
    ("checks/examples/table6.py --check", "Table 6, costs on ZTES Minimal and Hyperledger Fabric"),
    ("checks/realizability/verify.py", "Theorem 7′(i) with and without H2; the cuts of study X30"),
    ("checks/local-witnesses/verify.py", "local witnesses and one branch under two rules (companion §§S9.4, S9.7)"),
    ("checks/linked-rules-and-cycles/verify.py", "Lemma 8, Theorems 7D and 7E, the records of study X31"),
    ("checks/citation-savings/check_X31_orders.py", "what checked citations save an audit (§9.2)"),
    ("checks/fixed-branch/verify.py", "fixed certificates (§§5.3, 10.2); the six-event order (companion §S9.5)"),
    (EXTRA + "audit_formal.py --check", "Theorems 8 and 9, Propositions 12–15"),
    (EXTRA + "audit_first_proof.py --check", "Proposition 7′; Theorems 8(a) and 9 under H2"),
    (EXTRA + "audit_names_and_branches.py --check", "Proposition 12′; branches and finality"),
    (EXTRA + "audit_supplement_and_existence.py --check", "conditions of Theorems 8(c) and 9, Proposition 12(b)"),
    ("supplement/governance_dp.py", "Theorem 8(d) with a governance contribution"),
    (f"fabric/verify.py {CLOUD} --quiet", "the Fabric ledgers recorded in the cloud"),
    (f"fabric/verify.py {TESTNET} --quiet", "the Fabric ledgers recorded on a laptop"),
    (f"fabric/signatures.py {CLOUD} {TESTNET}", "the 1,166 signatures in both recordings"),
]
LONG = [
    ("checks/minima/verify.py", "Theorems 7′–7C, 9(C) and 9′, Lemma 6: 23 programs"),
    ("checks/run.py", "Theorems 1–7, Propositions 1–10′: the 12 original programs"),
]
STUDIES = [
    ("experiments/order-evidence/run.py --check", "X4, the second transfer and the passage"),
    ("experiments/purpose-limitation/run.py --check", "X24, purpose limitation and audit"),
    ("experiments/fabric-disclosure/run.py --check", "X25, comparisons on Fabric without read sets"),
    ("experiments/fabric-read-set/run.py --check", "X28, what the decision block discloses"),
    ("experiments/consent-on-ztes/run.py --check", "X29, consent revoked or renewed, 69 executions"),
    ("experiments/settlement-on-ztes/run.py --check", "X30, a settlement for two devices, 94 executions"),
    ("experiments/citations-on-ztes/run.py --check", "X31, citations of the rule, 396 executions"),
    ("experiments/two-horizons/run.py --check", "X34, a partner and two auditors, 347 executions"),
]
STORED = {"supplement/governance_dp.py": "supplement/governance_dp.json"}      # it prints; the others compare by themselves


def passes(command):
    r = subprocess.run([sys.executable, "-X", "utf8", *command.split()], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "PYTHONOPTIMIZE": ""})          # the checks are assertions, so they must not be switched off
    if r.returncode == 0 and command in STORED:
        if json.loads(r.stdout) != json.loads((ROOT / STORED[command]).read_text(encoding="utf-8")):
            return False, f"the output differs from {STORED[command]}"
    return r.returncode == 0, (r.stdout + r.stderr)[-2000:]


def main():
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("--long", action="store_true", help="also run the two long suites")
    cli.add_argument("--studies", action="store_true", help="run the registered studies instead; needs ZTES Minimal")
    cli.add_argument("--list", action="store_true", help="print the commands and stop")
    args = cli.parse_args()
    chosen = STUDIES if args.studies else FINITE + (LONG if args.long else [])
    failed = 0
    for command, subject in chosen:
        if args.list:
            print(f"python {command:<72} # {subject}")
            continue
        start = time.monotonic()
        ok, output = passes(command)
        failed += not ok
        print(f"{'pass' if ok else 'FAIL'} {time.monotonic() - start:6.1f} s  {subject}  [{command.split()[0]}]", flush=True)
        if not ok:
            print(output, file=sys.stderr)
    if not args.list:
        print(f"{len(chosen) - failed} of {len(chosen)} checks pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
