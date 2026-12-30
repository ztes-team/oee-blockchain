"""Checks of Proposition 12′ (hidden contents) and of the statements on branches and finality (companion S5.2).

    python checks/complexity-and-extensions/audit_names_and_branches.py            # compute and write audit_names_and_branches.json
    python checks/complexity-and-extensions/audit_names_and_branches.py --check    # compute again and compare

A history is a linear order of the events and the decision D. The control stream is a chain; each
activation names the streams that its ground B needs and has its own evaluation of their prefixes. A set
of confirmations proves a goal when every possible history that agrees with the actual one on that set
gives the goal the same value. Nothing is imported from the other checks. Python 3.10 or later, standard
library only.
"""
import argparse
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def bits(mask):
    return bin(mask).count("1")


class System:
    """Events 0, ..., n-1 with a partial order; the first `control` events are the control chain."""

    def __init__(self, n, control, below, needs, grade):
        self.n, self.control, self.below = n, control, below            # below[x]: mask of events before x
        self.needs = needs                                              # needs[g]: mask read after g activations
        self.grade = grade                                              # grade[g][prefix]: 0 or 1

    def cuts(self):
        """The cuts of all linear extensions: every down-set (D is not related to any event by P)."""
        return [c for c in range(2 ** self.n) if all(self.below[x] & ~c == 0 for x in range(self.n) if c >> x & 1)]

    def activation(self, c):
        return bits(c & (2 ** self.control - 1))

    def ground(self, c):
        g = self.activation(c)
        return g, c & self.needs[g]

    def outcome(self, c):
        g = self.activation(c)
        return g, self.grade[g][c & self.needs[g]]


def random_system(rng, n, control):
    order = list(range(control, n))
    rng.shuffle(order)
    rank = {x: i for i, x in enumerate(order)}
    below = [0] * n
    for x in range(1, control):
        below[x] |= 1 << (x - 1)
    for x in range(control, n):
        for y in range(control, n):
            if rank[y] < rank[x] and rng.random() < 0.35:
                below[x] |= 1 << y
        for y in range(control):
            if rng.random() < 0.2:
                below[x] |= 1 << y
    for _ in range(n):                                                  # transitive closure
        for x in range(n):
            for y in range(n):
                if below[x] >> y & 1:
                    below[x] |= below[y]
    chain = 2 ** control - 1
    needs = [chain | sum(1 << x for x in range(control, n) if rng.random() < 0.6) for _ in range(control + 1)]
    return System(n, control, below, needs, random_grade(rng, needs, n))


def random_grade(rng, needs, n):
    return [{p: rng.randint(0, 1) for p in range(2 ** n) if p & ~need == 0} for need in needs]


def proofs(cuts, j, Z, value):
    """All subsets of the mask Z that prove the value on the actual cut j."""
    differ = {(c ^ j) & Z for c in cuts if value(c) != value(j)}
    out, s = [], Z
    while True:
        if all(s & x for x in differ):
            out.append(s)
        if not s:
            return frozenset(out)
        s = (s - 1) & Z


def two_step(cuts, j, Z, Q, B):
    """a, b, d and the set of the totals K(S) over the shortest proofs S of Q."""
    pq, pb = proofs(cuts, j, Z, Q), proofs(cuts, j, Z, B)
    if not pb:
        return None
    a, b = min(map(bits, pq)), min(map(bits, pb))
    known = [c for c in cuts if Q(c) == Q(j)]
    d = min(map(bits, proofs(known, j, Z, B)))
    return a, b, d, sorted({min(bits(s | t) for t in pb) for s in pq if bits(s) == a})


# ------------------------------------------- Proposition 12': the ground is checked without the contents

def ground_without_contents(cases=3000, seed=36):
    rng, res = random.Random(seed), {"cases": 0, "outcome_proofs_differ": 0, "accepted_only_differs": 0}
    while res["cases"] < cases:
        control = rng.randint(1, 2)
        s = random_system(rng, rng.randint(control + 1, control + 4), control)
        cuts, Z = s.cuts(), 2 ** s.n - 1
        j = rng.choice(cuts)
        other = System(s.n, s.control, s.below, s.needs, random_grade(rng, s.needs, s.n))
        first = proofs(cuts, j, Z, s.ground)
        # (a) the proofs of B are the same for every evaluation of the prefixes
        assert first == proofs(other.cuts(), j, Z, other.ground)
        res["outcome_proofs_differ"] += proofs(cuts, j, Z, s.outcome) != proofs(cuts, j, Z, other.outcome)
        # and the price of the check without contents is at most d more than the check of Q
        a, b, d, totals = two_step(cuts, j, Z, s.outcome, s.ground)
        assert 0 <= b - a <= d
        # (b) the ground fixes the outcome, and only its prefixes are read
        for c in cuts:
            g, prefix = s.ground(c)
            assert s.outcome(c) == (g, s.grade[g][prefix]) and prefix == c & s.needs[g]
        # when only the histories with the actual outcome remain possible, the contents matter again
        if s.outcome(j)[1] == other.outcome(j)[1]:
            keep = [[c for c in cuts if t.outcome(c)[1] == t.outcome(j)[1]] for t in (s, other)]
            res["accepted_only_differs"] += proofs(keep[0], j, Z, s.ground) != proofs(keep[1], j, Z, s.ground)
        res["cases"] += 1
    assert res["outcome_proofs_differ"] and res["accepted_only_differs"]
    return res


def renaming(cases=3000, seed=37):
    """An injective renaming of the events keeps a, b, d and every total."""
    rng, done = random.Random(seed), 0
    while done < cases:
        control = rng.randint(1, 2)
        s = random_system(rng, rng.randint(control + 1, control + 4), control)
        cuts, Z = s.cuts(), rng.randrange(1, 2 ** s.n)
        j = rng.choice(cuts)
        name = list(range(s.n))
        rng.shuffle(name)
        to = lambda m: sum(1 << name[x] for x in range(s.n) if m >> x & 1)
        back = {to(m): m for m in range(2 ** s.n)}
        here = two_step(cuts, j, Z, s.outcome, s.ground)
        there = two_step([to(c) for c in cuts], to(j), to(Z), lambda c: s.outcome(back[c]),
                         lambda c: (s.ground(back[c])[0], to(s.ground(back[c])[1])))
        assert here == there
        done += 1
    return {"cases": done}


# ------------------------------------------------------------------- Section 5.2: branches and finality

def branches(cases=3000, seed=38):
    """The same events on two branches: length and weight agree, the proof of B stands exactly while B does."""
    rng = random.Random(seed)
    res = {"cases": 0, "pairs_of_branches": 0, "same_length_and_weight_other_Q": 0,
           "proofs_of_B_from_direct_sources": 0, "proof_of_Q_fails_though_Q_is_the_same": 0}
    while res["cases"] < cases:
        control = rng.randint(1, 2)
        s = random_system(rng, rng.randint(control + 1, control + 3), control)
        cuts = s.cuts()
        j = rng.choice(cuts)
        weight = [rng.randint(1, 9) for _ in range(s.n + 1)]
        R = s.needs[s.activation(j)]
        pb, pq = proofs(cuts, j, R, s.ground), proofs(cuts, j, 2 ** s.n - 1, s.outcome)
        for c in cuts:
            if c == j:
                continue
            res["pairs_of_branches"] += 1
            # a branch lists the events of its cut, then D, then the rest; the sums run over all of them
            branch = [x for x in range(s.n) if c >> x & 1] + [s.n] + [x for x in range(s.n) if not c >> x & 1]
            assert len(branch) == s.n + 1 and sum(weight[x] for x in branch) == sum(weight)
            res["same_length_and_weight_other_Q"] += s.outcome(c) != s.outcome(j)
            for t in pb:
                agrees = not (c ^ j) & t
                assert agrees == (s.ground(c) == s.ground(j))
                res["proofs_of_B_from_direct_sources"] += 1
            for t in pq:
                agrees = not (c ^ j) & t
                assert not agrees or s.outcome(c) == s.outcome(j)
            if s.outcome(c) == s.outcome(j):
                res["proof_of_Q_fails_though_Q_is_the_same"] += any((c ^ j) & t for t in pq)
        res["cases"] += 1
    return res


def final_decision(top=5):
    """The prefix that ends with D fixes the sign of every event, whatever follows it."""
    orders = 0
    for n in range(1, top + 1):
        seen = {}
        for h in itertools.permutations(range(n + 1)):                  # the last number stands for D
            at = h.index(n)
            signs = tuple(h.index(x) < at for x in range(n))
            assert seen.setdefault(h[:at + 1], signs) == signs
            orders += 1
    return {"orders": orders, "largest_number_of_events": top}


def compute():
    return {"Proposition 12', proofs of B and the evaluation": ground_without_contents(),
            "Proposition 12', renaming": renaming(),
            "Section 5.2, branches": branches(),
            "Section 5.2, final block of the decision": final_decision()}


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true", help="compare with audit_names_and_branches.json instead of writing it")
    args = p.parse_args()
    res, path = compute(), HERE / "audit_names_and_branches.json"
    if args.check:
        same = json.loads(path.read_text(encoding="utf-8")) == res
        print("results agree" if same else "results differ")
        return 0 if same else 1
    path.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
