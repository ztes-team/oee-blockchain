"""Check the examples on realizability and disclosure (article §§3.5, 7.3 and 9.1, companion §S9.4).

Run python checks/realizability/verify.py from the repository root.
Python 3.10 or later, standard library only. No files are written.
"""
import argparse
import csv
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition, description):
    if not condition:
        raise ValueError(description)


def subsets(events):
    for size in range(len(events) + 1):
        for row in combinations(sorted(events), size):
            yield frozenset(row)


def ideals(events, edges):
    return [c for c in subsets(events) if all(y not in c or x in c for x, y in edges)]


def costs(events, records, actual):
    """Map each cut to (Q, B) in records. All events are available as signs."""
    q, b = records[actual]
    dq = [c ^ actual for c, (v, _) in records.items() if v != q]
    db = [c ^ actual for c, (_, w) in records.items() if w != b]
    dg = [c ^ actual for c, (v, w) in records.items() if v == q and w != b]

    def sufficient(differences):
        # A sign distinguishes c from the actual cut exactly on their symmetric difference.
        differences.sort(key=len)
        return [s for s in subsets(events) if all(not s.isdisjoint(t) for t in differences)]

    decision, audit, given = map(sufficient, (dq, db, dg))
    # Lists are in order of size. For each shortest message, keep its signs
    # and find the first sufficient superset for the audit.
    minima = tuple(len(family[0]) for family in (decision, audit, given))
    totals = {s: len(next(t for t in audit if s <= t)) for s in decision if len(s) == minima[0]}
    return minima, totals


def summary(name, records, result):
    (a, b, d), totals = result
    counts = Counter(k - b for k in totals.values())
    profile = tuple(counts[j] for j in range(max(counts) + 1))
    return f"{name} | {len(records)} | {(a, b, d)} | {profile}"


def pair(name, events, edges, required, rule):
    """Compare a fixed activation with an independent, unresolved activation G."""
    records = {c: (rule(c), c & required) for c in ideals(events, edges)}
    fixed = costs(events, records, frozenset(events))
    yield summary(name, records, fixed)

    larger = events | {"G"}
    # Both activations use the same rule. Q and B each identify the activation.
    changing = {c: (("G" in c, rule(c)), ("G" in c, c & required)) for c in ideals(larger, edges)}
    shifted = costs(larger, changing, frozenset(larger))
    (a, b, d), totals = fixed
    require(shifted == ((a + 1, b + 1, d), {s | {"G"}: k + 1 for s, k in totals.items()}),
            f"{name}: activation shift or message correspondence")
    yield summary(name + " with G", changing, shifted)


def examples():
    grants = set("abc")
    events = grants | set("ijkn")
    yield from pair("Three grants", events, list(zip("abc", "ijk")), events, lambda c: grants <= c)

    lower = {f"{p}{i}" for i in range(1, 4) for p in "lr"}
    y = {f"y{i}" for i in range(1, 5)}
    x = {f"x{i}" for i in range(1, 4)}
    edges = []
    for i in range(1, 4):
        edges.extend([(f"l{i}", f"x{i}"), (f"r{i}", f"x{i}"),
                      (f"l{i}", f"y{i}"), (f"r{i}", f"y{i+1}")])
    yield from pair("Thirteen events", lower | x | y, edges, lower | y,
                    lambda c: lower <= c or len(y & c) >= 3)

    # In the remaining examples every stream is required, so B is the entire cut.
    events = frozenset("ABCTXYZ")
    family = [c for c in subsets(events) if c == events or not set("ABCT") <= c]
    left, right = frozenset("ABC"), frozenset("XYZ")
    for name, rule, expected in [
        ("F1", lambda c: left <= c or right <= c, {left: 4, right: 7}),
        ("F2", lambda c: right <= c, {right: 7}),
    ]:
        records = {c: (rule(c), c) for c in family}
        result = costs(events, records, events)
        require(result[1] == expected, f"{name}: unexpected shortest messages or total costs")
        yield summary("Restricted cuts, " + name, records, result)

    records = {c: ("x" not in c, c) for c in map(frozenset, ("", "y", "z", "xy", "xz"))}
    yield summary("Missing local witness", records, costs("xyz", records, frozenset()))

    records = {c: ("x" in c, c) for c in ideals("xy", [("x", "y")])}
    result = costs("xy", records, frozenset("xy"))
    require(result[1] == {frozenset("x"): 2, frozenset("y"): 1}, "Stream endpoint costs")
    yield summary("Two one-event streams", records, result)

    records = {c: (set("xy") <= c, c) for c in ideals("xyz", [("x", "z"), ("y", "z")])}
    result = costs("xyz", records, frozenset("xyz"))
    require(result[1] == {frozenset("z"): 1}, "Shortest disclosure")
    require(sum("z" in c for c in records) == 1 and sum(set("xy") <= c for c in records) == 2,
            "Inferences from the two disclosures")
    yield summary("Explicit disclosure", records, result)


def settlement():
    """Check the recorded ZTES Minimal executions of the two-device settlement, study X30."""
    folder = ROOT / "experiments" / "settlement-on-ztes"
    below = {"receipt_1": {"reading_1", "consent_1"}, "receipt_2": {"reading_2", "consent_2"},
             "closing_reading": {"reading_1", "reading_2"}, "closing_consent": {"consent_1", "consent_2"}}
    inputs = set().union(*below.values())
    data = set(below) | inputs
    events = frozenset(data | {"governor"})
    cuts = set(ideals(events, [(x, y) for y in below for x in below[y]]))

    @lru_cache(None)
    def extensions(remaining):
        if not remaining:
            return 1
        return sum(extensions(remaining - {x}) for x in remaining if not below.get(x, set()) & remaining)

    n_data = extensions(frozenset(data))
    n_full = extensions(events | {"D"})
    require(n_full == n_data * 9 * 10, "Free placement of G and D")

    def parse(text):
        return frozenset() if text == "\u2205" else frozenset(text.split())

    records = {}
    with (folder / "runs.csv").open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            c = parse(row["cut"])
            require(c in cuts and c not in records, f"Unexpected or repeated cut {c}")
            require(all(row[k] == "True" for k in ("cut_as_chosen", "others_admitted", "replayed")),
                    f"Unsuccessful run at cut {c}")
            changed = "governor" in c
            require(row["activation"] == ("d2" if changed else "d1"), f"Active rule at {c}")
            require(row["activated_by"] == ("governor" if changed else "initial"), f"Activation at {c}")
            require(row["admitted"] == str(not changed or inputs <= c), f"Verdict at {c}")
            basis = parse(row["basis"])
            require(basis == (c - {"receipt_1", "receipt_2"} if changed else set()), f"Basis at {c}")
            activation = row["activated_by"]
            records[c] = ((activation, row["admitted"] == "True"), (activation, basis))
    require(cuts == records.keys(), "Missing X30 cuts")

    # Compute certificates directly from the recorded pairs (Q, B).
    spectrum = Counter()
    for c in cuts:
        (a, b, d), totals = costs(events, records, c)
        spectrum[f"a {a}, b {b}, d {d}, totals {sorted(set(totals.values()))}"] += 1
    stored = json.loads((folder / "results.json").read_text(encoding="utf-8"))
    require(dict(spectrum) == stored["costs_over_all_cuts"], "Distribution of costs over X30 cuts")
    full = costs(events, records, events)
    require(full[1] == {frozenset(("governor", "closing_reading", "closing_consent")): 3,
                        frozenset(("governor", "receipt_1", "receipt_2")): 5}, "X30 settlement messages")
    table = (HERE.parent / "examples" / "table6.txt").read_text(encoding="utf-8").splitlines()
    row, = [line.split(" | ") for line in table if line.startswith("Settlement for two devices,")]
    require(row[1] == f"1 of {len(cuts)}" and tuple(map(int, row[3:6])) == full[0]
            and sorted(full[1].values()) == list(map(int, row[6].split(", "))), "Settlement in Table 6")
    yield summary("X30 all before D", records, full)
    approvals = sum(q[1] for q, _ in records.values())
    yield f"X30 | {n_data} data orders | {n_full} linear extensions | {len(records)} cuts | {approvals} approvals"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true", help="print the computed table without checking expected.txt")
    args = parser.parse_args()
    lines = ["Case | Cuts | (a, b, d) | Message counts by excess, starting at zero", *examples(), *settlement()]
    if args.show:
        print(*lines, sep="\n")
        return
    expected = (HERE / "expected.txt").read_text(encoding="utf-8").splitlines()
    if lines != expected:
        raise SystemExit("FAIL: results differ from expected.txt. Use --show to inspect the computed table.")
    print("PASS: seven and thirteen events, activation shifts, restricted cuts, boundaries and disclosure")
    print("PASS: X30 cuts, linear extension counts, ZTES records, costs and settlement row of Table 6")


if __name__ == "__main__":
    main()
