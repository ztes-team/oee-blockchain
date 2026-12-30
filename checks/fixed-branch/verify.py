"""Finite checks of fixed certificates and of the six-event order. Python 3.10+, standard library only.

Each bit denotes a data event. A cut records events preceding D. A message
records which true comparisons with D are sent, including negative signs.
All streams have one event. Activation is constant and D is incomparable
with all events. See README.md for the domains and the two enumerations.
"""
import argparse
from collections import Counter
import csv
import io
from itertools import permutations, product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
EXPECTED = ROOT / "expected"


def orders(n):
    """All strict partial orders on n labeled events, as transitive relations."""
    pairs = tuple(permutations(range(n), 2))
    for bits in product((False, True), repeat=len(pairs)):
        edges = {e for e, take in zip(pairs, bits) if take}
        if all((x, z) in edges for x, y in edges for t, z in edges if y == t):
            yield edges


def cuts(n, edges):
    return [h for h in range(1 << n)
            if all(not h & (1 << j) or h & (1 << i) for i, j in edges)]


def subsets(z):
    return [s for s in range(z + 1) if s & z == s]


def shortest(messages):
    size = min(map(int.bit_count, messages))
    return {s for s in messages if s.bit_count() == size}


def direct(messages, histories, actual, goal):
    """All disclosures that force the actual goal on every agreeing history."""
    target = goal(actual)
    return {s for s in messages
            if all(goal(h) == target for h in histories if not (actual ^ h) & s)}


def boundary_covers(n, edges, actual, required, z):
    """Section 5.3. Sources covering each extremal required position."""
    for x in range(n):
        if not required & (1 << x):
            continue
        before = bool(actual & (1 << x))
        # Before D, look for later witnesses on the same side of D.
        # After D, look for earlier witnesses on that side.
        comparable = sum(1 << y for y in range(n)
                         if ((x, y) if before else (y, x)) in edges
                         and bool(actual & (1 << y)) == before)
        if not comparable & required:
            yield z & (comparable | (1 << x))


def audit_data(n, edges, actual, required, z, histories):
    """Compare direct recovery, all counterexamples and boundary constraints."""
    messages = subsets(z)
    good = direct(messages, histories, actual, lambda h: h & required)
    worlds = {z & ~(actual ^ h) for h in histories if (h ^ actual) & required}
    reduced = {z & ~c for c in boundary_covers(n, edges, actual, required, z)}
    for exclusions in (worlds, reduced):
        feasible = {t for t in messages if all(t & ~w for w in exclusions)}
        assert feasible == good
    return good, worlds, reduced


def check_branch(z, s, good, worlds):
    """Li, Definition 2. Compare all feasible supersets before computing K(S)."""
    # For the empty message, add one zero-cost mandatory atom to every world
    # and the branch. This respects the nonempty-anchor convention.
    dummy = (1 << z.bit_length()) if s == 0 else 0
    anchor = s | dummy
    candidates = (t | dummy for t in subsets(z) if anchor & (t | dummy) == anchor)
    result = {v & z for v in candidates if all(v & ~(w | dummy) for w in worlds)}
    assert result == {t for t in good if s & t == s}
    return min(map(int.bit_count, result))


def exhaustive():
    counts = Counter()
    for n in range(4):
        universe = range(1 << n)
        for edges in orders(n):
            histories = cuts(n, edges)
            counts["orders"] += 1
            for actual, required, z in product(histories, universe, universe):
                good, worlds, reduced = audit_data(n, edges, actual, required, z, histories)
                counts["audit_inputs"] += 1
                if not good:
                    counts["infeasible_audits"] += 1
                    continue
                projections = sorted({h & required for h in histories})
                messages = subsets(z)
                for table in product((0, 1), repeat=len(projections)):
                    mapping = dict(zip(projections, table))
                    gamma = shortest(direct(messages, histories, actual, lambda h: mapping[h & required]))
                    totals = set()
                    for s in gamma:
                        k = check_branch(z, s, good, worlds)
                        assert k == check_branch(z, s, good, reduced)
                        totals.add(k)
                        counts["shortest_branches"] += 1
                        counts["empty_branches"] += s == 0
                    counts["instances_with_finite_b"] += 1
                    counts["variable_total"] += len(totals) > 1
    return dict(sorted(counts.items()))


def inspect(n, edges, verdict):
    """Calculate a, b, d and the profile directly at the full cut with R = Z = V."""
    hs = cuts(n, edges)
    full = (1 << n) - 1
    good, worlds, reduced = audit_data(n, edges, full, full, full, hs)
    gamma = sorted(shortest(direct(subsets(full), hs, full, verdict)))
    equal_q = [h for h in hs if verdict(h) == verdict(full)]
    conditional = direct(subsets(full), equal_q, full, lambda h: h)
    costs = [check_branch(full, s, good, worlds) for s in gamma]
    assert costs == [check_branch(full, s, good, reduced) for s in gamma]
    b = min(map(int.bit_count, good))
    return dict(a=gamma[0].bit_count(), b=b, d=min(map(int.bit_count, conditional)),
                messages=gamma, totals=costs, profile=[costs.count(i) for i in range(b, max(costs) + 1)],
                legal_cuts=len(hs))


# Low to high bits on the six-event order. The ordering of bits in the
# program checks/minima/six_events.py is different.
X1, Y1, X2, Y2, Y3, Y4 = (1 << i for i in range(6))
X = X1 | X2
T = Y1 | Y2 | Y3 | Y4
CHAINS = {(0, 1), (2, 3)}


def examples():
    # The two verdicts use x < y with z isolated. The common message {y}
    # has mask 2. Both examples have a = 1, b = d = 2.
    first = inspect(3, {(0, 1)}, lambda h: bool(h & 6))
    second = inspect(3, {(0, 1)}, lambda h: bool(h & 1))
    assert first["messages"] == [2, 4] and first["totals"] == [2, 2]
    assert second["messages"] == [1, 2] and second["totals"] == [3, 2]
    for case in (first, second):
        assert [case[key] for key in ("a", "b", "d")] == [1, 2, 2]

    # Section 7.6. The two endpoint profiles on six events.
    p, q = X | Y3, Y1 | Y2 | Y4
    low = inspect(6, CHAINS, lambda h: h & p == p or h & q == q)
    high = inspect(6, CHAINS, lambda h: (h & (X | Y3 | Y4)).bit_count() >= 3)
    for case in (low, high):
        assert [case[key] for key in ("a", "b", "d")] == [3, 4, 4]
    assert low["profile"] == [2, 2, 1] and high["profile"] == [4, 6, 2]

    # H2'(Z) fails when only the empty and full cuts of x < y are realized.
    good = direct(subsets(3), [0, 3], 3, lambda h: h)
    reduced = list(boundary_covers(2, {(0, 1)}, 3, 3, 3))
    assert good == {1, 2, 3} and reduced == [2]
    assert check_branch(3, 1, good, {0}) == 1
    return dict(rule_y_or_z=first, rule_x=second, lower=low, upper=high,
                negative_control="compression fails as expected")


def antichains(possible):
    """Each nondecreasing rule corresponds to its minimal accepting cuts."""
    yield ()
    for i, v in enumerate(possible):
        incomparable = [w for w in possible[i + 1:] if v & w not in (v, w)]
        for tail in antichains(incomparable):
            yield (v,) + tail


def lemma_families():
    """Enumerate the families permitted by Lemma 6 on this particular order."""
    pairs = {}
    for o in (Y1, Y2, Y3, Y4):
        for h in subsets(X):
            image = h << 1  # x1 maps to y1 and x2 maps to y2
            if not o & image:
                pairs[o, h] = h | (T & ~(o | image))
    assert len(set(pairs.values())) == len(pairs) == 12
    for bits in product((False, True), repeat=len(pairs)):
        selected = {p for p, take in zip(pairs, bits) if take}
        if not {(Y3, 0), (Y4, 0)} <= selected or not any(h == X for o, h in selected):
            continue
        if all((o, g) in selected for o, h in selected for g in subsets(h)):
            yield frozenset(pairs[p] for p in selected)


def six_event_census():
    """Check all 8,790 rules using agreement on legal cuts before using Lemma 6."""
    hs = cuts(6, CHAINS)
    full = X | T
    assert len(hs) == 36 and hs[-1] == full
    # Encode sets of cuts by a second layer of bit masks, one bit per legal cut.
    # Each message s is true at the full cut and matches all cuts containing s.
    bit = {h: 1 << i for i, h in enumerate(hs)}
    agrees = {s: sum(bit[h] for h in hs if h & s == s) for s in subsets(full)}
    audit = [s for s, matching in agrees.items() if matching == bit[full]]
    b = min(map(int.bit_count, audit))
    assert b == 4
    costs = {s: min(t.bit_count() for t in audit if t & s == s) for s in agrees}
    families = {}
    total_rules = qualifying = 0
    for minima in antichains(hs):
        total_rules += 1
        # The empty antichain gives constant rejection, with a = 0.
        if not minima:
            continue
        accepted = 0
        for cut in minima:
            accepted |= agrees[cut]
        gamma = frozenset(shortest([s for s, m in agrees.items() if not m & ~accepted]))
        if min(gamma).bit_count() != 3:
            continue
        d = min(s.bit_count() for s, m in agrees.items() if m & accepted == bit[full])
        if d != 4 or {costs[s] - b for s in gamma} != {0, 1, 2}:
            continue
        qualifying += 1
        # Recompute each selected result by iterating over the histories themselves.
        case = inspect(6, CHAINS, lambda h: bool(bit[h] & accepted))
        assert (case["a"], case["b"], case["d"]) == (3, 4, 4)
        assert frozenset(case["messages"]) == gamma
        assert case["totals"] == [costs[s] for s in sorted(gamma)]
        assert gamma not in families
        families[gamma] = (tuple(case["profile"]), tuple(sorted(minima)))

    assert set(lemma_families()) == set(families)
    assert {len(s) for s in families} == set(range(5, 13))
    profiles = sorted({pr for pr, _ in families.values()})
    assert (2, 5, 1) not in profiles and (2, 2, 2) not in profiles
    # Find a chain by inclusion without specifying which message to add.
    paths = {s: [s] for s in families if len(s) == 5}
    for n in range(6, 13):
        paths = {s: paths[sm] + [s] for s in families if len(s) == n for sm in paths if sm < s}
        assert paths
    chain = next(iter(paths.values()))
    summary = dict(all_rules=total_rules, qualifying_rules=qualifying, distinct_families=len(families),
                   families_by_size=dict(sorted(Counter(map(len, families)).items())),
                   profiles=profiles, nested_chain=True)
    report = io.StringIO()
    rows = csv.writer(report, lineterminator="\n")
    rows.writerow(["g", "n0", "n1", "n2", "chain", "minimal_accepting_cuts", "shortest_messages"])
    for family in sorted(families, key=lambda s: (len(s), sorted(s))):
        profile, minima = families[family]
        rows.writerow([len(family), *profile, int(family in chain),
                       " ".join(map(str, minima)), " ".join(map(str, sorted(family)))])
    return summary, report.getvalue()


def main():
    if not __debug__:
        raise SystemExit("Enable assertions by removing -O and unsetting PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", choices=("json", "csv"), help="Print a fresh report without comparing.")
    args = parser.parse_args()
    six, csv_text = six_event_census()
    if args.show == "csv":
        sys.stdout.write(csv_text)
        return
    result = dict(examples=examples(), census=exhaustive(), six=six)
    json_text = json.dumps(result, indent=2)
    if args.show == "json":
        print(json_text)
        return
    if json.loads(json_text) != json.loads((EXPECTED / "results.json").read_text(encoding="utf-8")):
        raise SystemExit("DIFFERS: expected/results.json")
    if csv_text != (EXPECTED / "families.csv").read_text(encoding="utf-8"):
        raise SystemExit("DIFFERS: expected/families.csv")
    print("PASS: 26,138 finite-cost instances and 30,302 shortest messages")
    print("PASS: three-event examples, six-event endpoints and negative control")
    print("PASS: 8,790 nondecreasing rules, 81 families, 18 profiles and a nested chain")


if __name__ == "__main__":
    main()
