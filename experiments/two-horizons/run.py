"""X34. One horizon for a partner and one for an auditor, executed on ZTES Minimal (see DESIGN.md).

    python experiments/two-horizons/run.py            # execute, compute and write the results
    python experiments/two-horizons/run.py --check    # do it again and compare

347 executions of systems/two-horizons, each on a new record and replayed by R2: 210 orders of the
decision, 126 messages with their supplements and 11 runs with a permission that is too narrow. The rule in
force, the verdict and the prefixes it read are taken from the records, and every cost is computed from them
by exhaustive search. Under a minute.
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
SYSTEM = ROOT / "systems" / "two-horizons"
spec = importlib.util.spec_from_file_location("x4_run", ROOT / "experiments" / "order-evidence" / "run.py")
X4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(X4)

from ztes.substrate.replay import verify  # noqa: E402
from ztes.substrate.z0 import FALSE, NOT_YET  # noqa: E402

# event -> (its stream, its number in the stream)
EVENTS = {"G": ("governor", 1), "A": ("consent", 1), "C": ("consent", 2), "K1": ("account", 1), "K2": ("account", 2),
          "S": ("statement", 1)}
NAME = {v: k for k, v in EVENTS.items()}
V = list(EVENTS)
KNOWN = [("A", "C"), ("K1", "K2"), ("G", "S"), ("C", "S"), ("K2", "S")]      # local orders and the citations of S
SETS = [frozenset(s) for n in range(len(V) + 1) for s in itertools.combinations(V, n)]
RECIPIENTS = ("partner", "consent_auditor", "auditor")
AUDITS = {"consent audit": ("consent_auditor", ("consent",)), "full audit": ("auditor", ("consent", "account"))}
NO_STATEMENT = ("governor", "consent", "account")
EVERY = (*NO_STATEMENT, "statement")
REGIMES = {"every stream for both": (EVERY, EVERY), "no comparison with S": (NO_STATEMENT, NO_STATEMENT),
           "S for the auditors only": (NO_STATEMENT, EVERY)}


def named(s):
    return " ".join(x for x in V if x in s) or "∅"


def linear(events):
    """The orders of the events that keep the known order."""
    for p in itertools.permutations(events):
        at = {x: i for i, x in enumerate(p)}
        if all(at[x] < at[y] for x, y in KNOWN if x in at and y in at):
            yield p


def configured(folder, **constants):
    """A copy of the system with other constants."""
    target = Path(folder) / "two-horizons"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(SYSTEM, target)
    p = target / "system.json"
    s = json.loads(p.read_text(encoding="utf-8"))
    assert set(constants) <= set(s["constants"])
    s["constants"].update(constants)
    s.pop("expect")
    p.write_text(json.dumps(s, ensure_ascii=False), encoding="utf-8")
    return target


def plan(events):
    return [{"stream": EVENTS[x][0], "no": EVENTS[x][1]} for x in V if x in events]


def declared_streams(version):
    """The streams the criterion of `payment` declares as inputs, without the payments themselves."""
    bindings = json.loads((SYSTEM / "system.json").read_text(encoding="utf-8"))["bindings"]
    body = json.loads((SYSTEM / f"abstractions/payment/criterion.v{version}.json").read_text(encoding="utf-8"))
    return {bindings[b]["from"] for b in body["inputs"]["context"]} - {"payment"}


# ---- Part A: the decision in every order -----------------------------------------------------------

def decide(system, order, after=()):
    """Execute the events and D in this order, then the invocations `after`; what the record says about D."""
    calls = [None if x == "D" else EVENTS[x][0] for x in order]
    C, at_d, steps = X4.execute(system, calls + list(after), "payment")
    assert verify(C) == []
    here = steps[:len(order)]
    assert all(r == X4.ADMITTED for x, (_, r) in zip(order, here) if x != "D")
    cut = frozenset(NAME[s, i] for n, (s, i) in X4.occurrences(C).items() if n < at_d["n"])
    version = 1 + ("G" in cut)
    assert at_d["activation"][0] == ADDRESS[version]
    admitted = at_d["result"] == X4.ADMITTED
    if admitted:      # the payment names its reads: they are the cut
        read = {r["stream"]: r["no"] for r in at_d["candidate"]["read"]}
        assert read == {s: sum(1 for x in cut if EVENTS[x][0] == s) for s in EVERY}
    return C, steps[len(order):], cut, (version, admitted)


ADDRESS = {}


def addresses(system):
    """version -> address of the criterion of `payment`, from two short executions."""
    for k in (0, 1):
        _, at_d, _ = X4.execute(system, ["governor"] * k + [None], "payment")
        ADDRESS[1 + k] = at_d["activation"][0]
    assert len(set(ADDRESS.values())) == 2


def basis(cut, version, scope):
    """The prefixes in scope that the active criterion declares."""
    streams = declared_streams(version) & set(scope)
    return tuple((s, sum(1 for x in cut if EVENTS[x][0] == s)) for s in ("consent", "account") if s in streams)


# ---- the costs, from the values read in the records ------------------------------------------------

def certificates(value, j):
    """All sets of comparisons that settle the value at the cut j."""
    return [s for s in SETS if all(value[k] == value[j] for k in value if k & s == j & s)]


def costs(cert_q, cert_t, z1, z2):
    """a, b, and for each shortest certificate for Q within z1 its least completions within z2."""
    q, t = [s for s in cert_q if s <= z1], [s for s in cert_t if s <= z2]
    if not q or not t:
        return None
    a, b = min(map(len, q)), min(map(len, t))
    out = {}
    for s in q:
        if len(s) == a:
            above = [u for u in t if s <= u]
            k = min(map(len, above))
            out[s] = [u for u in above if len(u) == k]
    return a, b, out


def permissions(Q, T):
    """Every pair Z1 within Z2 of sets of events, every cut, both audits: the bounds of Proposition 8″."""
    n, wrong = {audit: Counter() for audit in T}, []
    for j in Q:
        cq = certificates(Q, j)
        ct = {audit: certificates(T[audit], j) for audit in T}
        for sides in itertools.product((0, 1, 2), repeat=len(V)):
            z1 = frozenset(x for x, d in zip(V, sides) if d == 2)
            z2 = frozenset(x for x, d in zip(V, sides) if d)
            totals = {}
            decides = any(s <= z1 for s in cq)
            if decides != (z1 in cq):
                wrong.append(("exists", named(j), named(z1)))
            for audit in T:
                c = n[audit]
                c["cases"] += 1
                settles = any(s <= z2 for s in ct[audit])
                if settles != (z2 in ct[audit]):
                    wrong.append(("exists", audit, named(j), named(z2)))
                c["neither"] += not decides and not settles
                c["audit only"] += settles and not decides
                c["decision only"] += decides and not settles
                r = costs(cq, ct[audit], z1, z2)
                if r is None:
                    continue
                a, b, done = r
                K = [len(us[0]) for us in done.values()]
                totals[audit] = K
                c["both"] += 1
                c["a above b"] += a > b
                c["some total above 2b"] += max(K) > 2 * b
                c["some total equal to a + b"] += max(K) == a + b
                if not all(max(a, b) <= k <= a + b for k in K):
                    wrong.append(("bounds", audit, named(j), named(z1), named(z2)))
                if z1 == z2:
                    c["same permission"] += 1
                    if a > b or max(K) > 2 * b:
                        wrong.append(("same permission", audit, named(j), named(z1)))
            if len(totals) == 2 and any(x > y for x, y in zip(*totals.values())):
                wrong.append(("consent audit above full audit", named(j), named(z1), named(z2)))
    return {audit: dict(sorted(c.items())) for audit, c in n.items()}, wrong


# ---- Parts B and C: the messages --------------------------------------------------------------------

def order_with(cut):
    """The events of the cut, D, the remaining events, each part in an order that keeps the known one."""
    return (*next(linear([x for x in V if x in cut])), "D", *next(linear([x for x in V if x not in cut])))


def findings(C):
    return {r: X4.streams(C).get(r, []) for r in RECIPIENTS}


def expected_finding(q, prefixes):
    return [{"rule": q[0], "admitted": q[1], "read": [{"stream": s, "no": k} for s, k in prefixes]}]


def send(folder, regime, cut, audit, message, completion, Q, T):
    """One message, comparison by comparison, then the supplement; when does each recipient decide?"""
    may = REGIMES[regime]
    extra = completion - message
    system = configured(folder, MESSAGE=plan(message), SUPPLEMENT=plan(extra), PARTNER_MAY=list(may[0]), AUDITOR_MAY=list(may[1]))
    after = ["message", *RECIPIENTS] * len(message) + ["supplement", *RECIPIENTS[1:]] * len(extra)
    C, steps, j, q = decide(system, order_with(cut), after)
    assert j == cut and q == Q[cut]
    sent, log = 0, {r: [] for r in RECIPIENTS}
    for name, result in steps:
        if name in log:
            log[name].append((sent, result))
        else:
            assert result == X4.ADMITTED
            sent += 1
    at = {r: next((n for n, res in log[r] if res == X4.ADMITTED), None) for r in log}
    waits = all(res == NOT_YET for r in log for n, res in log[r] if n != at[r])
    found = findings(C)
    right = all(found[r] == (expected_finding(q, p) if at[r] is not None else [])
                for r, p in (("partner", ()), *((who, T[name][cut][1]) for name, (who, _) in AUDITS.items())))
    who = AUDITS[audit][0]
    return {"part": "B", "regime": regime, "cut": named(cut), "audit": audit, "message": named(message), "supplement": named(extra),
            "partner_decides_after": at["partner"], "audit_decides_after": at[who], "waits_until_then": waits,
            "findings_equal_the_record": right, "events": len(C)}


def narrow(folder, cut, Q):
    """The partner may see the rule and the consents only; then `privacy` adds the account."""
    said = ["G", "A", "C", "K1"]
    system = configured(folder, MESSAGE=[{"stream": EVENTS[x][0], "no": EVENTS[x][1]} for x in said], SUPPLEMENT=[],
                        PARTNER_MAY=["governor", "consent"], PARTNER_MAY_2=list(NO_STATEMENT), WIDEN=True)
    after = ["message", "partner"] * 4 + ["privacy", "message", "partner"]
    C, steps, j, q = decide(system, order_with(cut), after)
    assert j == cut and q == Q[cut]
    results = [r for _, r in steps]
    before = results[:8] == [X4.ADMITTED, NOT_YET] * 3 + [FALSE, NOT_YET]
    then = results[8:] == [X4.ADMITTED] * 3
    s = X4.streams(C)
    return {"part": "C", "regime": "account withheld from the partner, then permitted", "cut": named(cut), "audit": "", "message": " ".join(said),
            "supplement": "", "partner_decides_after": 4 if before and then else None, "audit_decides_after": None,
            "waits_until_then": before and len(s["message"]) == 4 and len(s["privacy"]) == 1,
            "findings_equal_the_record": findings(C)["partner"] == expected_finding(q, ()), "events": len(C)}


def compute():
    Q, seen, orders = {}, Counter(), 0
    with tempfile.TemporaryDirectory() as folder:
        system = configured(folder)
        addresses(system)
        one = True
        for order in ((*p[:i], "D", *p[i:]) for p in linear(V) for i in range(len(V) + 1)):
            _, _, cut, q = decide(system, order)
            one = one and cut == frozenset(order[:order.index("D")]) and Q.setdefault(cut, q) == q
            seen[cut] += 1
            orders += 1
        cuts = sorted(Q, key=lambda c: (len(c), [V.index(x) for x in V if x in c]))
        Q = {c: Q[c] for c in cuts}
        T = {name: {c: (Q[c], basis(c, Q[c][0], scope)) for c in cuts} for name, (_, scope) in AUDITS.items()}
        counted, wrong = permissions(Q, T)
        admitted = [c for c in cuts if Q[c][1]]
        rows, table = [], {}
        for regime, (p, r) in REGIMES.items():
            z1, z2 = (frozenset(x for x in V if EVENTS[x][0] in may) for may in (p, r))
            pairs = 0
            for cut in admitted:
                cq = certificates(Q, cut)
                for audit in AUDITS:
                    a, b, done = costs(cq, certificates(T[audit], cut), z1, z2)
                    pairs += audit == "full audit" and len(done)
                    if cut == frozenset(V):
                        table.setdefault(regime, {"a": a, "certificates for Q": [named(s) for s in done]})[audit] = {
                            "b": b, "totals": sorted(len(us[0]) for us in done.values())}
                    for s, us in done.items():
                        u = min(us, key=lambda x: [V.index(y) for y in V if y in x])
                        rows.append(send(folder, regime, cut, audit, s, u, Q, T))
                        rows[-1].update(a=a, b=b, total=len(u))
            table[regime]["pairs of a cut and a certificate"] = pairs
        rows += [{**narrow(folder, cut, Q), "a": "", "b": "", "total": ""} for cut in admitted]
    summary = {
        "executions": {"A": orders, "B": sum(r["part"] == "B" for r in rows), "C": sum(r["part"] == "C" for r in rows)},
        "cuts": [{"cut": named(c), "orders": seen[c], "rule": f"d{Q[c][0]}", "admitted": Q[c][1],
                  "read": " ".join(f"{s}:{k}" for s, k in T["full audit"][c][1])} for c in cuts],
        "one value for each cut": one,
        "permissions": {"pairs": 3 ** len(V), **counted, "exceptions": len(wrong)},
        "all events before D": table,
    }
    return rows, summary


def expected(rows, s):
    B, C = ([r for r in rows if r["part"] == p] for p in "BC")
    p, t = s["permissions"], s["all events before D"]
    four = ["G A K1", "G A K2", "G C K1", "G C K2"]

    def row(regime):
        x = t[regime]
        return (x["a"], x["certificates for Q"], x["consent audit"]["b"], x["consent audit"]["totals"], x["full audit"]["b"],
                x["full audit"]["totals"])

    return {
        "W1": s["executions"]["A"] == 210 and len(s["cuts"]) == 19 and sum(c["admitted"] for c in s["cuts"]) == 11
        and s["one value for each cut"],
        "W2": p["pairs"] == 729 and all(p[a]["cases"] == 729 * 19 for a in AUDITS) and p["exceptions"] == 0,
        "W3": [(p[a]["both"], p[a]["some total above 2b"]) for a in AUDITS] == [(1683, 25), (1382, 25)],
        "W4": row("every stream for both") == (1, ["S"], 1, [1], 1, [1])
        and row("no comparison with S") == (3, four, 3, [3, 3, 4, 4], 3, [3, 4, 4, 5])
        and row("S for the auditors only") == (3, four, 1, [3, 3, 4, 4], 1, [3, 4, 4, 4]),
        "W5": len(B) == 126 and [t[r]["pairs of a cut and a certificate"] for r in REGIMES] == [19, 22, 22],
        "W6": all(r["waits_until_then"] and r["findings_equal_the_record"] and r["partner_decides_after"] == r["a"]
                  and r["audit_decides_after"] == r["total"] for r in B),
        "W7": len(C) == 11 and all(r["waits_until_then"] and r["findings_equal_the_record"] and r["partner_decides_after"] == 4 for r in C),
    }


def render():
    rows, summary = compute()
    summary["expected"] = expected(rows, summary)
    out = io.StringIO()
    fields = ["part", "regime", "cut", "audit", "a", "b", "message", "supplement", "total", "partner_decides_after", "audit_decides_after",
              "waits_until_then", "findings_equal_the_record", "events"]
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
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
