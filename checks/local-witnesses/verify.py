"""Verify the examples with local witnesses and the comparison of one branch under two rules (companion §§S9.4 and S9.7).

Run python checks/local-witnesses/verify.py from the repository root.
Python 3.10 or later, standard library only. No files are written.
"""
import argparse
import runpy
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "realizability"
previous = runpy.run_path(str(PREVIOUS / "verify.py"))
require = previous["require"]
subsets = previous["subsets"]


def baseline():
    """Repeat the earlier examples, including both H2 constructions and study X30."""
    rows = [*previous["examples"](), *previous["settlement"]()]
    expected = (PREVIOUS / "expected.txt").read_text(encoding="utf-8").splitlines()[1:]
    require(rows == expected, "checks/realizability or the X30 data changed")
    return rows


def certificates(full, records):
    """Enumerate all messages by Definition 5, with the full cut actual.

    All true signs are positive, so S leaves precisely the cuts containing S.
    This direct test is independent of the earlier difference-set algorithm.
    """
    actual_q, actual_b = records[full]
    decision, audit, given = [], [], []
    for s in subsets(full):
        possible = [pair for cut, pair in records.items() if s <= cut]
        if all(q == actual_q for q, b in possible):
            decision.append(s)
        if all(b == actual_b for q, b in possible):
            audit.append(s)
        if all(b == actual_b for q, b in possible if q == actual_q):
            given.append(s)
    # Subsets are generated in order of cardinality.
    a, b, d = (len(family[0]) for family in (decision, audit, given))
    k = {s: len(next(t for t in audit if s <= t)) for s in subsets(full)}
    shortest = {s: k[s] for s in decision if len(s) == a}
    return (a, b, d), shortest, k, set(audit)


V = frozenset("ABCTXYZ")
ABCT, ABC, XYZ = map(frozenset, ("ABCT", "ABC", "XYZ"))
ALL = set(subsets(V))


def fixed_branch():
    """The same fixed-branch disclosure test can accompany different families of branches."""
    cuts = {c for c in ALL if c == V or not ABCT <= c}
    require(len(cuts) == 121, "Restricted family")
    require({x for x in V if V - {x} not in cuts} == XYZ, "Missing single-event witnesses")
    shared = []
    for label, rule, expected, control in (
        ("F1", lambda c: ABC <= c or XYZ <= c, {ABC: 4, XYZ: 7}, (3, 7, 7)),
        ("F2", lambda c: XYZ <= c, {XYZ: 7}, (3, 7, 4)),
    ):
        records = {c: (rule(c), c) for c in cuts}
        triple, shortest, k, audit = certificates(V, records)
        require(triple == (3, 4, 4) and shortest == expected, label)
        require(all(price == len(s | ABCT) for s, price in k.items()), "All 128 completion costs")
        yield previous["summary"](label, records, (triple, shortest))

        worlds = {V - (V ^ c) for c, (q, b) in records.items() if b != records[V][1]}
        for branch in shortest:
            feasible = {t for t in ALL if branch <= t and all(not t <= w for w in worlds)}
            require(feasible == {t for t in audit if branch <= t}, "Li, Definition 2")
            require(min(map(len, feasible)) == k[branch], "Fixed-branch total")
            if branch == XYZ:
                shared.append((worlds, feasible))

        unrestricted = {c: (rule(c), c) for c in ALL}
        triple, shortest, _, _ = certificates(V, unrestricted)
        require(triple == control and shortest == {s: 7 for s in expected}, "All cuts, " + label)
        yield previous["summary"](label + " all cuts", unrestricted, (triple, shortest))
    require(shared == [(cuts - {V}, {V})] * 2, "Same excluded worlds and XYZ disclosures")
    worlds, feasible = shared[0]
    yield (f"XYZ under F1 and F2 | {len(worlds)} excluded worlds | {len(feasible)} feasible disclosure"
           f" | K = {len(V)} | supplement = {len(V - XYZ)}")


def local_witnesses():
    """H2'(V) at the actual cut leaves the projection in Appendix A.7.3 unproved."""
    records = {c: (len(c & ABCT) >= 3, c & ABCT) for c in ALL
               if not XYZ <= c or len(c & ABCT) >= 3}
    approvals = sum(q for q, b in records.values())
    require(len(records) == 117 and approvals == 40, "Quorum cuts")
    for x in ABCT:
        require(records[V - {x}] == (True, ABCT - {x}), "Missing witness for " + x)
    triple, shortest, _, audit = certificates(V, records)
    require(audit == {s for s in ALL if ABCT <= s}, "Exact boundary test for B")
    expected = {ABCT - {x}: 4 for x in ABCT}
    expected[XYZ] = 7
    require(triple == (3, 4, 4) and shortest == expected, "Quorum messages and costs")

    # The empty cut exists. Forcing XYZ cannot leave the required part empty.
    require(frozenset() in records and not any(XYZ <= c and not c & ABCT for c in records),
            "Projection obstruction")
    b = triple[1]
    excesses = {cost - b for cost in shortest.values()}
    u = max(excesses)
    start = min(j for j in excesses if set(range(j, u + 1)) <= excesses)
    require(len(V) == b + u == 7 and b + u + 2 * start == 13, "Event counts")
    yield previous["summary"]("Local witnesses", records, (triple, shortest))
    yield (f"Local witnesses | {approvals} approving cuts | {len(V)} events"
           f" | H2 minimum for these parameters = {b + u + 2 * start}")


def governance():
    """Lemma 7, with G1 < G2 and no data events. The activation is the prefix."""
    g1, g2 = frozenset({"G1"}), frozenset({"G2"})
    full, empty = g1 | g2, frozenset()
    records = {c: (c, c) for c in (empty, g1, full)}
    triple, shortest, k, _ = certificates(full, records)
    reduced, gamma, fixed, _ = certificates(empty, {empty: (full, full)})
    require(triple == (1, 1, 0) and reduced == (0, 0, 0), "Activation costs")
    require(shortest == {g2: 1} and gamma == {empty: 0}, "Only G2 is needed")
    require(k[g2] - fixed[empty] == 1 and k[g1] - fixed[empty] == 2, "Scope of Lemma 7")
    yield f"Governance | K(G2) = {k[g2]} | K(G1) = {k[g1]} | fixed K(empty) = {fixed[empty]}"


def swaps():
    """All four cuts occur, yet a single-event change may lack a realizable adjacent swap."""
    histories = {"Dxy", "xDy", "yDx", "xyD"}
    extensions = {"".join(p) for p in permutations("Dxy")}

    def cut(h):
        return frozenset(h[:h.index("D")])

    def adjacent(h, k):
        i, j = h.index("D"), k.index("D")
        return abs(i - j) == 1 and h.replace("D", "") == k.replace("D", "")

    require({cut(h) for h in histories} == {cut(h) for h in extensions} == set(subsets("xy")),
            "Cut coverage")
    edges = [(h, k) for h in histories for k in histories if h < k and adjacent(h, k)]
    require(len(edges) == 2 and all("yDx" not in edge for edge in edges), "Isolated order")
    verdict = {h: cut(h) == {"x"} for h in histories}
    require(all(verdict[h] != verdict[k] for h, k in edges), "Both available swaps change Q")
    possible = [h for h in histories if "x" not in cut(h)]
    require(len({verdict[h] for h in possible}) == 1 and len({cut(h) for h in possible}) == 2,
            "D before x settles Q and leaves B open")
    require(adjacent("Dyx", "yDx") and "Dyx" in extensions - histories, "Missing swap")
    yield f"Appendix A.4 | {len(histories)} of {len(extensions)} orders | 4 cuts | {len(edges)} adjacent D swaps"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", action="store_true",
                        help="print computed rows instead of comparing the new snapshot")
    args = parser.parse_args()
    earlier = baseline()
    rows = ["Case | Cuts | (a, b, d) | Message counts by excess, starting at zero",
            *fixed_branch(), *local_witnesses(), *governance(), *swaps(),
            "cases of checks/realizability reproduced", *earlier]
    if args.show:
        print(*rows, sep="\n")
        return
    if rows != (HERE / "expected.txt").read_text(encoding="utf-8").splitlines():
        raise SystemExit("FAIL: results differ from expected.txt. Use --show to inspect the computed rows.")
    print("PASS: disclosure, local witnesses, projection, activation and adjacent swaps")
    print("PASS: examples of checks/realizability, ZTES settlement records and Table 6")


if __name__ == "__main__":
    main()
