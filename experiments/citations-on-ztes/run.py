"""X31. What a citation of the rule is worth to an auditor, executed on ZTES Minimal (see DESIGN.md).

    python experiments/citations-on-ztes/run.py            # execute, compute and write the results
    python experiments/citations-on-ztes/run.py --check    # do it again and compare

396 executions, each on a new record and replayed by R2: systems/terms with its citations (C) and with empty lists of
citations (N), 144 orders each, systems/terms-as-data (T), 60 orders, and C without the last consent (S), 48 orders. The
activation, the outcome, the cut of D and the citations are read from the records. The shortest certificates and their
total costs are found by search from these values alone.
"""
import argparse
import csv
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from collections import Counter
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TERMS, AS_DATA = ROOT / "systems" / "terms", ROOT / "systems" / "terms-as-data"
spec = importlib.util.spec_from_file_location("x4_run", ROOT / "experiments" / "order-evidence" / "run.py")
X4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X4)

from ztes.substrate.replay import verify  # noqa: E402

# the events in the order in which an execution asks for them, on each side of D
EVENTS = ["G", "r1", "o", "H", "r2", "g3", "r3", "n"]
PLACE = {"G": ("rule", 1), "H": ("rule", 2), "r1": ("consent_1", 1), "r2": ("consent_2", 1), "o": ("objection", 1),
         "g3": ("consent_3", 1), "r3": ("consent_3", 2), "n": ("notice", 1)}
SAME_STREAM = [("G", "H"), ("g3", "r3")]
EMPTY = {"R1": "accepts", "R2": "accepts"}


def name(events):
    events = set(events)
    return " ".join(x for x in EVENTS if x in events) or "∅"


def cuts(events, relations):
    """Every set of events that contains, with each event, those known to precede it."""
    for n in range(len(events) + 1):
        for c in combinations(events, n):
            if all(x in c for x, y in relations if y in c and x in events):
                yield frozenset(c)


def without_citations(target):
    """A copy of systems/terms in which no entry cites another."""
    shutil.copytree(TERMS, target)
    path = Path(target) / "system.json"
    s = json.loads(path.read_text(encoding="utf-8"))
    for constant, field in EMPTY.items():
        s["constants"][constant][field] = []
    s["constants"]["ANSWERS"] = [[] for _ in s["constants"]["ANSWERS"]]
    path.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return Path(target)


def declared_streams(system):
    """version of the payment criterion -> the streams it declares, without the payments themselves"""
    bindings = json.loads((system / "system.json").read_text(encoding="utf-8"))["bindings"]
    out = {}
    for path in sorted((system / "abstractions" / "payment").glob("criterion.v*.json")):
        body = json.loads(path.read_text(encoding="utf-8"))
        out[int(path.stem.split(".v")[1])] = {bindings[b]["from"] for b in body["inputs"]["context"]} - {"payment"}
    return out


def versions(system, rule):
    """address -> version of the payment criterion, from three short executions"""
    first = {"governor": [[], ["governor"], ["governor", "objection", "governor"]], "terms": [[]]}[rule]
    out = {}
    for before in first:
        _, at_d, _ = X4.execute(system, [*before, None], "payment")
        out[at_d["activation"][0]] = len(out) + 1
    assert len(out) == len(first)
    return out


def citations(C, event_of):
    """The pairs (cited event, citing event) that the entries of a record state."""
    out, position = set(), X4.occurrences(C)
    for n, where in position.items():
        payload = C[n]["payload"]
        if isinstance(payload, dict):
            for c in payload.get("accepts", []) + payload.get("answers", []):
                out.add((event_of[c["stream"], c["no"]], event_of[where]))
    return out


class Variant:
    def __init__(self, label, system, rule, events=EVENTS):
        self.label, self.system, self.rule, self.events = label, Path(system), rule, events
        self.stream = {x: rule if s == "rule" else s for x, (s, _) in PLACE.items()}
        self.event_of = {(self.stream[x], PLACE[x][1]): x for x in events}
        self.version_of, self.declared = versions(self.system, rule), declared_streams(self.system)
        self.rows, self.payloads, self.cited = [], set(), set()

    def execute(self, cut):
        after = [x for x in self.events if x not in cut]
        plan = [x for x in self.events if x in cut] + [None] + after
        C, at_d, steps = X4.execute(self.system, [x and self.stream[x] for x in plan], "payment")
        position = {n: self.event_of[w] for n, w in X4.occurrences(C).items() if w[0] != "payment"}
        J = frozenset(x for n, x in position.items() if n < at_d["n"])
        version = self.version_of[at_d["activation"][0]]
        in_force = version if self.rule == "governor" else 1 + len(J & {"G", "H"})     # T: the versions read at D
        required = self.declared[version] | ({"governor"} if self.rule == "governor" else set())
        refused = [x for x, (_, r) in zip(plan, steps) if x and r != X4.ADMITTED]
        occurs = J == cut and not refused
        if occurs:
            self.payloads.add(X4.canon(X4.streams(C) | {"payment": None}))
            self.cited |= citations(C, self.event_of)
        self.rows.append({
            "variant": self.label, "cut": name(cut), "occurs": occurs, "refused": " ".join(refused), "terms": in_force,
            "admitted": at_d["result"] == X4.ADMITTED, "required_before_D": name(x for x in J if self.stream[x] in required),
            "events": len(C), "replayed": verify(C) == [], "J": J})


# ---- certificates, from the values read in the records; a set of comparisons is a bit mask

def minimal(masks):
    kept = []
    for m in sorted(set(masks), key=int.bit_count):
        if not any(k & ~m == 0 for k in kept):
            kept.append(m)
    return kept


class Costs:
    """a, b, d and the total cost of every shortest certificate for Q, at one actual cut."""
    def __init__(self, rows, events, actual):
        bit = {x: 1 << i for i, x in enumerate(events)}
        mask = {r["cut"]: sum(bit[x] for x in r["J"]) for r in rows}
        q0, b0 = self.answers(actual)
        differ_q, differ_b, differ_given = [], [], []
        for r in rows:
            q, b = self.answers(r)
            m = mask[r["cut"]] ^ mask[actual["cut"]]
            if q != q0:
                differ_q.append(m)
            elif b != b0:
                differ_given.append(m)
            if b != b0:
                differ_b.append(m)
        sets = [[sum(c) for c in combinations(bit.values(), n)] for n in range(len(events) + 1)]

        def least(family, chosen=0):
            family = [m for m in minimal(family) if not m & chosen]
            return next((n, found) for n in range(len(sets))
                        if (found := [s for s in sets[n] if all(m & s for m in family)]))

        self.a, shortest = least(differ_q)
        self.b, self.d = least(differ_b)[0], least(differ_given)[0]
        self.totals = {name(x for x in events if s & bit[x]): self.a + least(differ_b, s)[0] for s in shortest}

    @staticmethod
    def answers(r):
        q = r["terms"], r["admitted"]
        return q, (r["terms"], r["required_before_D"])

    def profile(self):
        return {str(k): v for k, v in sorted(Counter(self.totals.values()).items())}


def compute():
    with tempfile.TemporaryDirectory() as tmp:
        C, T = Variant("C", TERMS, "governor"), Variant("T", AS_DATA, "terms")
        N = Variant("N", without_citations(Path(tmp) / "terms"), "governor")
        S = Variant("S", TERMS, "governor", [x for x in EVENTS if x != "r2"])
        for v in (C, N):
            for cut in cuts(EVENTS, SAME_STREAM):
                v.execute(cut)
        known = SAME_STREAM + sorted(C.cited)                                  # read from the records, not assumed
        for v in (T, S):
            for cut in cuts(v.events, known):
                v.execute(cut)
    for v in (C, N, T, S):
        rows = [r for r in v.rows if r["occurs"]]
        v.costs = {r["cut"]: Costs(rows, v.events, r) for r in rows}
        for r in v.rows:
            c = v.costs.get(r["cut"])
            r |= {"a": c.a, "b": c.b, "d": c.d, "totals": " ".join(f"{t}:{n}" for t, n in c.profile().items())} if c else \
                {"a": "", "b": "", "d": "", "totals": ""}
    return {v.label: v for v in (C, N, T, S)}, known


def spread(pairs):
    return {str(k): v for k, v in sorted(Counter(pairs).items())}


def summarize(V, known):
    C, N, T, S = (V[k].costs for k in "CNTS")
    changed = [k for k in C if "G" in k.split()]
    dear = lambda c: max(c.totals.values())
    cheap = lambda c: min(c.totals.values())
    show = lambda c: {"a": c.a, "b": c.b, "d": c.d, "totals": c.profile()}
    between, everything = name({"G", "r1", "g3", "r3", "n"}), name(EVENTS)
    return {
        "executions": sum(len(v.rows) for v in V.values()),
        "orders_and_cuts": {k: [len(v.rows), len(v.costs)] for k, v in V.items()},
        "relations_read_from_the_records": [f"{x} < {y}" for x, y in known],
        "refused_entries_in_C": spread(x for r in V["C"].rows for x in r["refused"].split()),
        "positions_of_D": {
            label: {"C": show(C[k]), "N": show(N[k]), "T": show(T[k])}
            for label, k in (("before both changes", name({"g3", "r3", "n"})), ("between the changes", between),
                             ("after all events", everything))},
        "messages_after_all_events": {k: v[everything].totals for k, v in (("C", C), ("N", N))},
        "saved_in_the_least_audit": spread(N[k].b - C[k].b for k in C),
        "saved_in_the_decision": spread(N[k].a - C[k].a for k in C),
        "saved_in_the_dearest_total": spread(dear(N[k]) - dear(C[k]) for k in C),
        "mean_least_audit": {"C": round(sum(C[k].b for k in C) / len(C), 2), "N": round(sum(N[k].b for k in C) / len(C), 2)},
        "more_different_totals_in_C": sum(len(C[k].profile()) > len(N[k].profile()) for k in C),
        "fewer_different_totals_in_C": sum(len(C[k].profile()) < len(N[k].profile()) for k in C),
        "cuts_after_G": len(changed),
        "dearest_C_at_most_cheapest_N_after_G": sum(dear(C[k]) <= cheap(N[k]) for k in changed),
        "T_equals_C_after_G": sum(show(T[k]) == show(C[k]) for k in changed),
        "T_minus_C_before_G": spread(f"a {T[k].a - C[k].a}, b {T[k].b - C[k].b}" for k in C if k not in changed),
        "short_scenario_between_the_changes": show(S[between]),
    }


def expected(V, s):
    C, N = V["C"], V["N"]
    source = {y: x for x, y in (p.split(" < ") for p in s["relations_read_from_the_records"][len(SAME_STREAM):])}

    def refusals_are_the_early_entries():
        for r in C.rows:
            cut, there, early = set(() if r["cut"] == "∅" else r["cut"].split()), set(), []
            for x in [x for x in EVENTS if x in cut] + [x for x in EVENTS if x not in cut]:
                (early if x in source and source[x] not in there else there.add(x) or []).append(x)
            if r["refused"].split() != early:
                return False
        return True

    at = lambda label, v: s["positions_of_D"][label][v]
    row = lambda a, b, d, **t: {"a": a, "b": b, "d": d, "totals": {k[1:]: n for k, n in t.items()}}
    return {
        "W1": s["orders_and_cuts"] == {"C": [144, 60], "N": [144, 144], "T": [60, 60], "S": [48, 48]}
        and {"G < r1", "o < H", "H < r2"} == {f"{x} < {y}" for y, x in source.items()}
        and refusals_are_the_early_entries() and not any(r["refused"] for r in N.rows),
        "W2": all(len(v.payloads) == 1 and all(r["replayed"] for r in v.rows) for v in V.values()),
        "W3": at("before both changes", "C") == at("before both changes", "N") == row(2, 2, 1, _2=1, _3=1)
        and at("between the changes", "C") == row(3, 4, 4, _4=1, _5=3, _6=3, _7=1)
        and at("between the changes", "N") == row(3, 7, 5, _7=1, _8=1)
        and at("after all events", "C") == row(2, 4, 3, _4=1, _5=1)
        and at("after all events", "N") == row(3, 6, 4, _6=1, _7=1),
        "W4": s["saved_in_the_least_audit"] == {"0": 12, "1": 18, "2": 24, "3": 6}
        and s["saved_in_the_decision"] == {"0": 52, "1": 8}
        and all((N.costs[k].b > C.costs[k].b) == ("G" in k.split()) for k in C.costs),
        "W5": s["more_different_totals_in_C"] == 22 and s["fewer_different_totals_in_C"] == 0
        and s["dearest_C_at_most_cheapest_N_after_G"] == s["cuts_after_G"] == 48,
        "W6": s["T_equals_C_after_G"] == 48 and s["T_minus_C_before_G"] == {"a 0, b 2": 12},
        "W7": s["short_scenario_between_the_changes"] == row(3, 4, 4, _4=1, _5=3, _6=3, _7=1),
    }


def render():
    V, known = compute()
    summary = summarize(V, known)
    summary["expected"] = expected(V, summary)
    out = io.StringIO()
    rows = [r for v in V.values() for r in v.rows]
    w = csv.DictWriter(out, fieldnames=[k for k in rows[0] if k != "J"], lineterminator="\n", extrasaction="ignore")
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
