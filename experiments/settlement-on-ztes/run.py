"""X30. A settlement whose audit costs three or five comparisons, executed on ZTES Minimal (see DESIGN.md).

    python experiments/settlement-on-ztes/run.py            # execute, compute and write the results
    python experiments/settlement-on-ztes/run.py --check    # do it again and compare

94 executions of systems/settlement, one for each cut of the nine events, each on a new record and replayed by R2.
The activation, the outcome and the cut of D are read from each record, and the shortest certificates and
their total costs are computed from these values alone. A few seconds.
"""
import argparse
import csv
import importlib.util
import io
import json
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SYSTEM = ROOT / "systems" / "settlement"
spec = importlib.util.spec_from_file_location("x4_run", ROOT / "experiments" / "order-evidence" / "run.py")
X4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X4)

from ztes.substrate.replay import verify  # noqa: E402

RECORDS = ["reading_1", "consent_1", "reading_2", "consent_2"]
BELOW = {"receipt_1": ("reading_1", "consent_1"), "receipt_2": ("reading_2", "consent_2"),
         "closing_reading": ("reading_1", "reading_2"), "closing_consent": ("consent_1", "consent_2")}
DATA = [*RECORDS, *BELOW]
EVENTS = ["governor", *DATA]


def cuts():
    """Every set of events that keeps the known relations, in the order of EVENTS."""
    for n in range(len(EVENTS) + 1):
        for c in combinations(EVENTS, n):
            if all(x in c for y in c for x in BELOW.get(y, ())):
                yield frozenset(c)


def declared_streams(version):
    """The streams that the criterion of `settlement` declares as inputs, without the settlements themselves."""
    bindings = json.loads((SYSTEM / "system.json").read_text(encoding="utf-8"))["bindings"]
    body = json.loads((SYSTEM / f"abstractions/settlement/criterion.v{version}.json").read_text(encoding="utf-8"))
    return {bindings[b]["from"] for b in body["inputs"]["context"]} - {"settlement"}


def execute(cut, version_of):
    order = [x for x in EVENTS if x in cut] + [None] + [x for x in EVENTS if x not in cut]
    C, at_d, steps = X4.execute(SYSTEM, order, "settlement")
    J = {stream for n, (stream, _) in X4.occurrences(C).items() if n < at_d["n"] and stream != "settlement"}
    version = version_of[at_d["activation"][0]]
    required = {"governor"} | declared_streams(version)
    s = X4.streams(C)
    return {
        "cut": " ".join(x for x in EVENTS if x in J) or "∅", "activation": f"d{version}",
        "activated_by": "governor" if "governor" in J else "initial", "admitted": at_d["result"] == X4.ADMITTED,
        "basis": " ".join(x for x in EVENTS if x in J & required) or "∅", "cut_as_chosen": J == cut,
        "others_admitted": all(r == X4.ADMITTED for name, r in steps if name != "settlement"),
        "events": len(C), "replayed": verify(C) == [],
        "payloads": X4.canon({k: s.get(k, []) for k in EVENTS}),
    }


def versions():
    """address -> version of the criterion of `settlement`, from two short executions."""
    out = {}
    for k in range(2):
        _, at_d, _ = X4.execute(SYSTEM, ["governor"] * k + [None], "settlement")
        out[at_d["activation"][0]] = k + 1
    assert len(out) == 2
    return out


# ---- certificates, from the values read in the records

def certificates(value, j, sources, size):
    """All certificates of the given size for the value on cut j."""
    differ = [k ^ j for k in value if value[k] != value[j]]
    return [frozenset(s) for s in combinations(sources, size) if all(x & set(s) for x in differ)]


def least(value, j, sources):
    for n in range(len(sources) + 1):
        found = certificates(value, j, sources, n)
        if found:
            return found
    return None


def costs(Q, B, j, sources):
    """a, b, d, and the total cost of every shortest certificate for Q."""
    shortest = least(Q, j, sources)
    b = least(B, j, sources)
    d = least({k: B[k] for k in B if Q[k] == Q[j]}, j, sources)
    totals = {}
    for s in shortest:
        left = {k: B[k] for k in B if B[k] == B[j] or not (k ^ j) & s}
        rest = [x for x in sources if x not in s]
        totals[" ".join(x for x in EVENTS if x in s) or "∅"] = len(s) + len(least(left, j, rest)[0])
    return {"a": len(shortest[0]), "b": len(b[0]), "d": len(d[0]), "totals": totals}


def compute():
    version_of = versions()
    rows = [execute(cut, version_of) for cut in cuts()]
    Q, B = {}, {}
    for r in rows:
        k = frozenset(() if r["cut"] == "∅" else r["cut"].split())
        Q[k] = (r["activated_by"], r["admitted"])
        B[k] = (r["activated_by"], r["basis"])
    full = frozenset(EVENTS)
    known = {k for k in Q if "governor" in k}
    required = [x for x in EVENTS if x == "governor" or x in declared_streams(2)]
    spread = Counter()
    for j in Q:
        c = costs(Q, B, j, EVENTS)
        spread[f"a {c['a']}, b {c['b']}, d {c['d']}, totals {sorted(set(c['totals'].values()))}"] += 1
    summary = {
        "executions": len(rows), "admitted": sum(r["admitted"] for r in rows), "data_events": len(DATA),
        "all_before_D": costs(Q, B, full, EVENTS),
        "all_before_D_and_G_known": costs({k: Q[k] for k in known}, {k: B[k] for k in known}, full, DATA),
        "all_before_D_required_streams_only": costs(Q, B, full, required),
        "costs_over_all_cuts": dict(sorted(spread.items())),
    }
    return rows, summary


def expected(rows, s):
    g_closings, g_receipts = "governor closing_reading closing_consent", "governor receipt_1 receipt_2"
    return {
        "W1": len(rows) == 94 and all(r["cut_as_chosen"] and r["others_admitted"] and r["replayed"] for r in rows)
        and len({r["payloads"] for r in rows}) == 1,
        "W2": all(r["activation"] == ("d2" if r["activated_by"] == "governor" else "d1") for r in rows)
        and all(r["admitted"] == (r["activation"] == "d1" or set(RECORDS) <= set(r["cut"].split())) for r in rows),
        "W3": s["all_before_D"] == {"a": 3, "b": 3, "d": 2, "totals": {g_receipts: 5, g_closings: 3}},
        "W4": s["all_before_D_and_G_known"] == {
            "a": 2, "b": 2, "d": 2, "totals": {"receipt_1 receipt_2": 4, "closing_reading closing_consent": 2}}
        and s["data_events"] == 2 + 3 * 2,
        "W5": s["all_before_D_required_streams_only"] == {"a": 3, "b": 3, "d": 2, "totals": {g_closings: 3}},
    }


def render():
    rows, summary = compute()
    summary["expected"] = expected(rows, summary)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=[k for k in rows[0] if k != "payloads"], lineterminator="\n", extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return json.dumps(summary, indent=2, ensure_ascii=False) + "\n", out.getvalue(), summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the stored results")
    args = ap.parse_args(argv)
    res, table, summary = render()
    if args.check:
        same = (res == (HERE / "results.json").read_text(encoding="utf-8")
                and table == (HERE / "runs.csv").read_text(encoding="utf-8"))
        print("results agree" if same else "results DIFFER")
        return 0 if same else 1
    (HERE / "results.json").write_text(res, encoding="utf-8")
    (HERE / "runs.csv").write_text(table, encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
