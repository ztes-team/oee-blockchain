"""X29. Consent under a changing rule, executed on ZTES Minimal in every order (see DESIGN.md).

    python experiments/consent-on-ztes/run.py            # execute, compute and write the results
    python experiments/consent-on-ztes/run.py --check    # do it again and compare

69 executions of systems/consent-renewal, each on a new record and replayed by R2. The activation, the
outcome and the cut of D are read from each record, and the least proofs of Q and B over all partial
orders are computed from these values alone. A few seconds.
"""
import argparse
import csv
import importlib.util
import io
import itertools
import json
import shutil
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SYSTEM = ROOT / "systems" / "consent-renewal"
spec = importlib.util.spec_from_file_location("x4_run", ROOT / "experiments" / "order-evidence" / "run.py")
X4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X4)

from ztes.substrate.replay import verify  # noqa: E402

GRANT, REVOKE = "grant", "revoke"
# name -> (acts of the register, governing events, relations with D known in advance)
VARIANTS = {
    "revocation": ([("A", GRANT), ("B", REVOKE)], ("G", "H"), []),
    "renewal": ([("A", GRANT), ("C", GRANT)], ("G", "H"), []),
    "d2: renewal": ([("a", GRANT), ("c", GRANT)], ("G",), [("G", "a"), ("G", "D"), ("a", "D")]),
    "d2: revocation, renewal": ([("a", GRANT), ("b", REVOKE), ("c", GRANT)], ("G",), [("G", "a"), ("G", "D"), ("a", "D")]),
    "d2: renewal, revocation": ([("a", GRANT), ("c", GRANT), ("e", REVOKE)], ("G",), [("G", "a"), ("G", "D")]),
}


def chain(xs):
    return list(zip(xs, xs[1:]))


def linear(events, rel):
    """The orders of the events that keep the relation."""
    out = []
    for p in itertools.permutations(events):
        at = {x: i for i, x in enumerate(p)}
        if all(at[x] < at[y] for x, y in rel):
            out.append(p)
    return out


def with_acts(folder, acts):
    """A copy of the system whose register holds the given acts."""
    target = Path(folder) / "consent-renewal"
    shutil.copytree(SYSTEM, target)
    p = target / "system.json"
    s = json.loads(p.read_text(encoding="utf-8"))
    s["constants"]["ACTS"] = [{"act": a, "kind": k, "order": 1, "by": "payee"} for a, k in acts]
    s.pop("expect", None)
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return target


def declared_streams(system, version):
    """The streams the criterion of `payment` declares as inputs, without the payments themselves: the
    register of the order's own number is empty in every execution."""
    bindings = json.loads((system / "system.json").read_text(encoding="utf-8"))["bindings"]
    body = json.loads((system / f"abstractions/payment/criterion.v{version}.json").read_text(encoding="utf-8"))
    return {bindings[b]["from"] for b in body["inputs"]["context"]} - {"payment"}


def execute(system, variant, order):
    acts, govern, _ = VARIANTS[variant]
    names = [a for a, _ in acts]
    calls = [None if x == "D" else "governor" if x in govern else "consent" for x in order]
    C, at_d, steps = X4.execute(system, calls, "payment")
    # the events before D, named by their stream and place in it, read from the record
    J = set()
    for n, (stream, i) in X4.occurrences(C).items():
        if n < at_d["n"] and stream != "payment":
            J.add(govern[i - 1] if stream == "governor" else names[i - 1])
    s = X4.streams(C)
    version = ADDRESS[at_d["activation"][0]]
    streams = {"governor"} | declared_streams(system, version)
    required = (set(govern) if "governor" in streams else set()) | (set(names) if "consent" in streams else set())
    admitted = at_d["result"] == X4.ADMITTED
    governing = [x for x in govern if x in J]
    return {
        "variant": variant, "order": " ".join(order), "activation": f"d{version}",
        "activated_by": governing[-1] if governing else "initial", "admitted": admitted,
        "cut": " ".join(sorted(J)) or "∅", "ground": " ".join(sorted(J & required)) or "∅",
        "last_act": next((a for a in reversed(names) if a in J), "none"),
        "cut_equals_order": J == set(order[:order.index("D")]),
        "others_admitted": all(r == X4.ADMITTED for (name, r) in steps if name != "payment"),
        "events": len(C), "replayed": verify(C) == [],
        "streams": X4.canon({k: s.get(k, []) for k in ("governor", "consent")}),
    }


ADDRESS = {}


def addresses(system):
    """address -> version of the criterion of `payment`, from three short executions."""
    out = {}
    for k in range(3):
        _, at_d, _ = X4.execute(system, ["governor"] * k + [None], "payment")
        out[at_d["activation"][0]] = k + 1
    assert len(out) == 3
    return out


# ---- the partial orders and the least proofs, from the values read in the records

def partial_orders(events, base):
    """All transitively closed strict orders on the events that contain the base relation."""
    pairs = [p for p in itertools.combinations(events, 2) if p not in base and p[::-1] not in base]
    seen = set()
    for choice in itertools.product((0, 1, 2), repeat=len(pairs)):
        rel = set(base) | {p if c == 1 else p[::-1] for p, c in zip(pairs, choice) if c}
        while True:
            new = {(a, d) for a, b in rel for c, d in rel if b == c} - rel
            if not new:
                break
            rel |= new
        if all((y, x) not in rel for x, y in rel) and all(x != y for x, y in rel):
            seen.add(frozenset(rel))
    return seen


def least(cuts, j, events, value):
    """The least sufficient sets of confirmations for the value on cut j among the cuts."""
    for n in range(len(events) + 1):
        found = [frozenset(s) for s in itertools.combinations(events, n)
                 if len({value[k] for k in cuts if all((x in k) == (x in j) for x in s)}) == 1]
        if found:
            return found
    raise AssertionError


def sufficient_sets(cuts, j, events, value):
    return {s for n in range(len(events) + 1) for s in map(frozenset, itertools.combinations(events, n))
            if len({value[k] for k in cuts if all((x in k) == (x in j) for x in s)}) == 1}


def supplement(cuts, j, events, B, s):
    rest = [x for x in events if x not in s]
    for n in range(len(rest) + 1):
        for t in itertools.combinations(rest, n):
            if len({B[k] for k in cuts if all((x in k) == (x in j) for x in set(s) | set(t))}) == 1:
                return n
    raise AssertionError


def values(rows):
    Q, B = {}, {}
    for r in rows:
        k = frozenset(() if r["cut"] == "∅" else r["cut"].split())
        q = (r["activated_by"], r["admitted"])
        b = (r["activated_by"], r["ground"])
        assert Q.setdefault(k, q) == q and B.setdefault(k, b) == b, "one cut, two values"
    return Q, B


def counts(rows, acts, govern):
    """Over all partial orders: the least numbers for Q and B, and the supplements where d = 1."""
    Q, B = values(rows)
    names = [a for a, _ in acts]
    events = [*govern, *names]
    base = set(chain(govern) + chain(names))
    orders = partial_orders(["D", *events], base)
    all_linear = [set(itertools.combinations(p, 2)) for p in linear(["D", *events], base)]
    pairs, cost_q, cost_b, same, d, split = 0, Counter(), Counter(), 0, Counter(), Counter()
    for P in orders:
        cuts = {frozenset(x for x in events if (x, "D") in h) for h in all_linear if P <= h}
        for j in cuts:
            pairs += 1
            qs = least(cuts, j, events, Q)
            cost_q[len(qs[0])] += 1
            cost_b[len(least(cuts, j, events, B)[0])] += 1
            same += sufficient_sets(cuts, j, events, Q) == sufficient_sets(cuts, j, events, B)
            known = {k for k in cuts if Q[k] == Q[j]}
            dd = len(least(known, j, events, B)[0])
            d[dd] += 1
            if dd == 1:
                r = {supplement(cuts, j, events, B, s) for s in qs}
                last = next((a for a in reversed(names) if a in j), "none")
                split[last, "always 1" if r == {1} else "always 0" if r == {0} else "depends"] += 1
    return {"partial_orders": len(orders), "pairs": pairs,
            "least_for_Q": {str(k): v for k, v in sorted(cost_q.items())},
            "least_for_B": {str(k): v for k, v in sorted(cost_b.items())},
            "pairs_with_the_same_sufficient_sets": same,
            "d": {str(k): v for k, v in sorted(d.items())},
            "supplement_where_d_is_1": {f"{a}, {k}": v for (a, k), v in sorted(split.items())}}


def compute():
    rows, summary = [], {}
    for variant, (acts, govern, known) in VARIANTS.items():
        names = [a for a, _ in acts]
        with tempfile.TemporaryDirectory() as folder:
            system = with_acts(folder, acts)
            if not ADDRESS:
                ADDRESS.update(addresses(system))
            mine = [execute(system, variant, order)
                    for order in linear([*govern, *names, "D"], chain(govern) + chain(names) + known)]
        rows += mine
        if known:
            Q, B = values(mine)
            free = [x for x in names if (x, "D") not in known]
            out = {}
            for r in mine:
                j = frozenset(r["cut"].split())
                out[r["order"]] = [len(least(set(Q), j, free, Q)[0]), len(least(set(Q), j, free, B)[0])]
            summary[variant] = {"executions": len(mine), "least_for_Q_and_B": out}
        else:
            summary[variant] = {"executions": len(mine), "admitted": sum(r["admitted"] for r in mine),
                                **counts(mine, acts, govern)}
    return rows, summary


def expected(rows, s):
    kind = {a: k for acts, _, _ in VARIANTS.values() for a, k in acts}
    base = {v: min(r["events"] for r in rows if r["variant"] == v and not r["admitted"])
            for v in VARIANTS if any(r["variant"] == v and not r["admitted"] for r in rows)}
    return {
        "W1": all(r["others_admitted"] and r["replayed"] and r["cut_equals_order"] for r in rows)
        and all(len({r["streams"] for r in rows if r["variant"] == v}) == 1 for v in VARIANTS),
        "W2": all(r["activated_by"] == {"d1": "initial", "d2": "G", "d3": "H"}[r["activation"]] for r in rows)
        and all(r["admitted"] == {"d1": True, "d2": kind.get(r["last_act"]) == GRANT, "d3": False}[r["activation"]]
                for r in rows),
        "W3": all(r["events"] == base[r["variant"]] + r["admitted"] for r in rows if r["variant"] in base),
        "W4": all(s[v]["partial_orders"] == 355 and s[v]["pairs"] == 997 for v in ("revocation", "renewal"))
        and s["revocation"]["least_for_Q"] == s["revocation"]["least_for_B"]
        == {"0": 179, "1": 574, "2": 188, "3": 52, "4": 4}
        and s["revocation"]["pairs_with_the_same_sufficient_sets"] == 997,
        "W5": s["renewal"]["d"] == {"0": 827, "1": 170} and s["renewal"]["supplement_where_d_is_1"] == {
            "A, always 1": 68, "A, depends": 17, "C, always 0": 6, "C, always 1": 36, "C, depends": 43},
        "W6": [list(s[v]["least_for_Q_and_B"].values()) for v in list(VARIANTS)[2:]] == [
            [[0, 1], [0, 1]], [[1, 1], [2, 2], [1, 1]], [[1, 1], [2, 2], [2, 2], [1, 1]]],
    }


def render():
    rows, summary = compute()
    summary["executions"] = len(rows)
    summary["expected"] = expected(rows, summary)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=[k for k in rows[0] if k != "streams"], lineterminator="\n",
                       extrasaction="ignore")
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
