"""Checks of the conditions of Theorems 8(c) and 9 and of Proposition 12(b).

    python checks/complexity-and-extensions/audit_supplement_and_existence.py            # compute and write audit_supplement_and_existence.json
    python checks/complexity-and-extensions/audit_supplement_and_existence.py --check    # compute again and compare

A cut is a bit mask of the events before the decision D. A set of confirmations is a mask of the events whose
place it fixes; it proves a goal when every possible cut that agrees with the actual one on that set gives the
goal the same value. Nothing is imported from the other checks. Python 3.10 or later, standard library only.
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


def subsets(Z):
    s = Z
    while True:
        yield s
        if not s:
            return
        s = (s - 1) & Z


def proves(cuts, j, s, value):
    return all(value(c) == value(j) for c in cuts if not (c ^ j) & s)


def proofs(cuts, j, Z, value):
    return [s for s in subsets(Z) if proves(cuts, j, s, value)]


def bases_left(cuts, j, s, B):
    """beta(S): the values of B that stay possible after the confirmations s."""
    return frozenset(B(c) for c in cuts if not (c ^ j) & s)


def supplement(cuts, j, Z, s, B):
    """r(S): the least number of further confirmations from Z that prove B after s; None if there is none."""
    return min((bits(t) for t in subsets(Z & ~s) if proves(cuts, j, s | t, B)), default=None)


def random_order(rng, n, density=0.3):
    """below[x]: the events before x in a random partial order."""
    below = [0] * n
    for x in range(n):
        for y in range(x):
            if rng.random() < density:
                below[x] |= 1 << y | below[y]
    return below


def down_sets(below):
    n = len(below)
    return [c for c in range(2 ** n) if all(below[x] & ~c == 0 for x in range(n) if c >> x & 1)]


# ------------------------------------------- Theorem 8(c) and the defining sets of Hatami and Maserrat

def random_cnf(rng, n):
    """Clauses of three literals; a literal is (variable, wanted value)."""
    return [[(x, rng.random() < 0.5) for x in rng.sample(range(n), 3)] for _ in range(rng.randint(1, 2 * n))]


def least_defining_set(cnf, n, solution):
    """The least part of the solution, as variable-value pairs, that no other solution contains."""
    solutions = [t for t in itertools.product((False, True), repeat=n)
                 if all(any(t[x] == v for x, v in clause) for clause in cnf)]
    assert solution in solutions
    for k in range(n + 1):
        for part in itertools.combinations(range(n), k):
            if sum(all(t[x] == solution[x] for x in part) for t in solutions) == 1:
                return k


def least_proof_after_admission(cnf, n, solution):
    """c_B(R | H+) from linear orders of the events and D: no relations, one activation, every stream required."""
    D, accepted = n, []
    for h in itertools.permutations(range(n + 1)):
        before = {x: h.index(x) < h.index(D) for x in range(n)}
        if all(any(before[x] == v for x, v in clause) for clause in cnf):
            accepted.append(tuple(before[x] for x in range(n)))         # the ground is the whole cut
    for k in range(n + 1):
        for confirmed in itertools.combinations(range(n), k):
            left = {b for b in accepted if all(b[x] == solution[x] for x in confirmed)}
            if left == {solution}:
                return k


def least_proof_of_outcome(cnf, n, solution):
    """c_Q(R) for the rule that accepts the actual cut and every cut that does not satisfy the formula."""
    D, verdicts = n, {}
    for h in itertools.permutations(range(n + 1)):
        cut = tuple(h.index(x) < h.index(D) for x in range(n))
        verdicts[cut] = cut == solution or not all(any(cut[x] == v for x, v in clause) for clause in cnf)
    assert verdicts[solution]
    for k in range(n + 1):
        for confirmed in itertools.combinations(range(n), k):
            if all(f for cut, f in verdicts.items() if all(cut[x] == solution[x] for x in confirmed)):
                return k


def defining_sets(cases=400, seed=39):
    rng, res, largest = random.Random(seed), {"formulas": 0, "solutions": 0}, 0
    while res["formulas"] < cases:
        n = rng.randint(3, 5)
        cnf = random_cnf(rng, n)
        solutions = [t for t in itertools.product((False, True), repeat=n)
                     if all(any(t[x] == v for x, v in clause) for clause in cnf)]
        if not solutions:
            continue
        for t in rng.sample(solutions, min(3, len(solutions))):
            k = least_defining_set(cnf, n, t)
            assert k == least_proof_after_admission(cnf, n, t) == least_proof_of_outcome(cnf, n, t)
            largest = max(largest, k)
            res["solutions"] += 1
        res["formulas"] += 1
    return {**res, "largest_least_set": largest}


# ------------------------------------------------- Proposition 12(b): inclusion, not the number of bases

def inclusion_and_number(cases=1500, seed=40):
    rng = random.Random(seed)
    res = {"systems": 0, "pairs_by_inclusion": 0, "purpose_limited_proofs": 0,
           "systems_where_fewer_bases_cost_more": 0}
    while res["systems"] < cases:
        n = rng.randint(3, 5)
        cuts = down_sets(random_order(rng, n))
        j, R, Z = rng.choice(cuts), rng.randrange(1, 2 ** n), 2 ** n - 1
        grade = {p: rng.random() < 0.7 for p in subsets(R)}
        B, Q = lambda c: c & R, lambda c: grade[c & R]
        rows = [(bases_left(cuts, j, s, B), supplement(cuts, j, Z, s, B)) for s in proofs(cuts, j, Z, Q)]
        known = [c for c in cuts if Q(c) == Q(j)]
        d, all_left = supplement(known, j, Z, 0, B), frozenset(map(B, known))
        other_way = False
        for left, r in rows:
            assert r <= len(left) - 1
            if left == all_left:
                assert r == d
                res["purpose_limited_proofs"] += 1
            for left2, r2 in rows:
                if left < left2:
                    assert r <= r2
                    res["pairs_by_inclusion"] += 1
                other_way |= len(left) < len(left2) and r > r2
        res["systems_where_fewer_bases_cost_more"] += other_way
        res["systems"] += 1
    return res


def example_number():
    """§5.3: x1 < x2 < x3 < x4 and y, z on their own streams, all before D, constant verdict."""
    below = [0, 1, 3, 7, 0, 0]
    cuts, j, Z, B = down_sets(below), 63, 63, lambda c: c
    out = {}
    for name, s in (("y, z", 0b110000), ("x4", 0b001000)):
        out[name] = {"bases_left": len(bases_left(cuts, j, s, B)), "supplement": supplement(cuts, j, Z, s, B)}
    return out


def example_condition():
    """§5.3: without the condition of part (b), a proof that excludes no basis has a cheaper supplement."""
    x, y, z = 1, 2, 4
    cuts, j, Z, B = [x, y, z], x, y | z, lambda c: c & x
    assert bases_left(cuts, j, z, B) == bases_left(cuts, j, 0, B)
    return {"bases_left": len(bases_left(cuts, j, z, B)), "supplement_after_D<z": supplement(cuts, j, Z, z, B),
            "d": supplement(cuts, j, Z, 0, B)}


# ------------------------------------------------------- Theorem 9: when the proofs of B exist

def existence(cases=6000, seed=41):
    """b is finite exactly when all allowed comparisons together prove B; then a, d and every r(S) are finite."""
    rng = random.Random(seed)
    res = {"systems": 0, "b_infinite": 0, "b_infinite_though_a_finite": 0, "a_infinite": 0}
    while res["systems"] < cases:
        n = rng.randint(2, 5)
        cuts = down_sets(random_order(rng, n))
        if rng.random() < 0.5:                                          # a family given by a list
            cuts = rng.sample(cuts, rng.randint(1, len(cuts)))
        j, R, Z = rng.choice(cuts), rng.randrange(1, 2 ** n), rng.randrange(2 ** n)
        grade = {p: rng.random() < 0.6 for p in subsets(R)}
        B, Q = lambda c: c & R, lambda c: grade[c & R]
        pq, pb = proofs(cuts, j, Z, Q), proofs(cuts, j, Z, B)
        assert bool(pb) == proves(cuts, j, Z, B) and bool(pq) == proves(cuts, j, Z, Q)
        if pb:
            a, b = min(map(bits, pq)), min(map(bits, pb))
            known = [c for c in cuts if Q(c) == Q(j)]
            d = supplement(known, j, Z, 0, B)
            assert a <= b and b - a <= d <= b
            assert all(supplement(cuts, j, Z, s, B) is not None for s in pq)
        else:
            res["b_infinite"] += 1
            res["b_infinite_though_a_finite"] += bool(pq)
            res["a_infinite"] += not pq
            assert all(supplement(cuts, j, Z, s, B) is None for s in pq)
        res["systems"] += 1
    return res


def compute():
    return {"Theorem 8(c), B after confirmed admission and defining sets": defining_sets(),
            "Proposition 12(b), inclusion and number": inclusion_and_number(),
            "Section 5.3, example on the number of bases": example_number(),
            "Section 5.3, example without the condition": example_condition(),
            "Theorem 9, existence of the proofs": existence()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="compare with audit_supplement_and_existence.json instead of writing it")
    args = ap.parse_args()
    res, path = compute(), HERE / "audit_supplement_and_existence.json"
    if args.check:
        if res != json.loads(path.read_text(encoding="utf-8")):
            sys.exit("the results differ from audit_supplement_and_existence.json")
        print("results agree with audit_supplement_and_existence.json")
    else:
        path.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
