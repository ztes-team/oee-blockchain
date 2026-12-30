"""Checks of Proposition 7′ (longer initial messages), of Theorem 9 under H2 and of Theorem 8(a) with every source.

    python checks/complexity-and-extensions/audit_first_proof.py            # compute and write audit_first_proof.json
    python checks/complexity-and-extensions/audit_first_proof.py --check    # compute again and compare

A history is reduced to its cut, the set of events before the decision, held as a bit mask. A set of
confirmations proves a goal when every possible cut that agrees with the actual one on that set gives
the goal the same value. Costs are minima over all sets. Nothing is imported from the other checks.
Python 3.10 or later, standard library only.
"""
import argparse
import itertools
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INF = 10 ** 9


def bits(mask):
    return bin(mask).count("1")


def proofs(cuts, j, Z, value):
    """All subsets of the mask Z that prove the value on the actual cut j."""
    differ = {(c ^ j) & Z for c in cuts if value[c] != value[j]}
    out, s = [], Z
    while True:
        if all(s & x for x in differ):
            out.append(s)
        if not s:
            return out
        s = (s - 1) & Z


def two_step(cuts, j, Z, Q, B):
    """a, b and K_t for t = 0, ..., b - a: the least |S| + r(S) over the proofs S of Q with |S| <= a + t."""
    pq, pb = proofs(cuts, j, Z, Q), proofs(cuts, j, Z, B)
    if not pb:
        return None
    a, b = min(map(bits, pq)), min(map(bits, pb))
    pb_min = [t for t in pb if not any(u != t and u & t == u for u in pb)]
    total = {s: min(bits(s | t) for t in pb_min) for s in pq if bits(s) <= b}
    K = [min(k for s, k in total.items() if bits(s) <= a + t) for t in range(b - a + 1)]
    least = [s for s in pq if bits(s) == a]
    return a, b, K, {total[s] for s in least}


# ---------------------------------------------------------------- Proposition 7': a longer first proof

def longer_first_proof_random(cases=20000, seed=35):
    """Any family of cuts: K_t does not grow, K_0 = K_min, K_{b-a} = b, and b <= K_t."""
    rng, done, positive, late = random.Random(seed), 0, 0, 0
    while done < cases:
        n = rng.randint(2, 5)
        cuts = rng.sample(range(2 ** n), rng.randint(2, min(12, 2 ** n)))
        j, Z = rng.choice(cuts), rng.randrange(1, 2 ** n)
        R = rng.randrange(1, 2 ** n)
        B = {c: c & R for c in cuts}
        f = {v: rng.randint(0, 1) for v in set(B.values())}
        Q = {c: f[B[c]] for c in cuts}
        got = two_step(cuts, j, Z, Q, B)
        if got is None:
            continue
        a, b, K, first = got
        assert K[0] == min(first) and K[-1] == b and all(x >= y >= b for x, y in zip(K, K[1:] + [b]))
        done += 1
        positive += K[0] > b
        late += len(K) > 2 and K[-2] > b
    return {"cases": done, "with_an_excess": positive, "excess_until_the_last_step": late}


def prices(top):
    for b in range(1, top + 1):
        for a in range(b + 1):
            for d in range(b - a, b + 1):
                yield a, b, d


def construction_ii(a, b, d, E):
    """Theorem 7 (ii) after a confirmed admission, without the comparison of G with D."""
    m = a + d - b
    W = [("w", i) for i in range(b - d)]
    Y = [("y", i) for i in range(d)]
    X = [("x", i) for i in range(m)]
    at = {e: 1 << i for i, e in enumerate(W + Y + X)}
    n = len(at)
    G = 1 << n
    mask = lambda es: sum(at[e] for e in es)
    T = mask(W + Y)
    members = [T] + [mask(W + Y[:m - i] + X[:i]) for i in E]
    after_g = mask(W + X)                                   # G < x for x in W and X
    cuts = [c for c in range(2 ** n) if not c & after_g]     # before G: always admitted
    cuts += [c | G for c in range(2 ** n) if all(c & s for s in members)]
    Q = {c: c & G for c in cuts}
    B = {c: c for c in cuts}
    return cuts, 0, 2 ** n - 1, Q, B


def longer_first_proof_ii(top):
    cases = 0
    for a, b, d in prices(top):
        m = a + d - b
        for k in range(1, m + 2):
            for E in itertools.combinations(range(m + 1), k):
                if a == b and 0 not in E:
                    continue
                got = two_step(*construction_ii(a, b, d, E))
                assert got[:2] == (a, b)
                assert got[3] == {b + i for i in E}
                assert got[2] == [b + min(E)] * (b - a) + [b], (a, b, d, E, got)
                cases += 1
    return {"choices_of_a_b_d_E": cases, "largest_b": top}


def construction_i_total(a, b, d):
    """Theorem 7 (i) with E = {m}, under H2: the K_t by search over the choices that matter.

    All events are before D and the rule asks for a set of events, so a set S proves a goal exactly when
    its down-closure holds what the goal needs. A proof of Q holds all of W. With p members of X and all
    but q members of Y, each of the (m - p) q pairs below no chosen member needs both its lower events."""
    m, w = a + d - b, b - d
    size_and_total = []
    for p in range(m + 1):
        for q in range(d + 1):
            lower = 2 * (m - p) * q
            size = w + p + (d - q) + lower
            size_and_total.append((size, size + q))         # B still needs the q missing members of Y
    least = min(s for s, _ in size_and_total)
    return least, [min(t for s, t in size_and_total if s <= least + x) for x in range(b - a + 1)]


def construction_i_exhaustive(a, b, d):
    """The same by exhaustive search over every set of confirmations, for small systems."""
    m = a + d - b
    W = [("w", i) for i in range(b - d)]
    Y = [("y", i) for i in range(d)]
    X = [("x", i) for i in range(m)]
    U = [("u", x, y, c) for x in range(m) for y in range(d) for c in (0, 1)]
    at = {e: 1 << i for i, e in enumerate(W + Y + X + U)}
    down = {e: at[e] for e in at}
    for (_, x, y, _c), e in zip(U, U):
        down["x", x] |= at[e]
        down["y", y] |= at[e]
    need_q = sum(at[e] for e in W + U)
    need_b = need_q | sum(at[e] for e in Y)
    events, best = list(at), {}
    for n in range(b + 1):
        for s in itertools.combinations(events, n):
            c = 0
            for e in s:
                c |= down[e]
            if c & need_q == need_q:
                best[n] = min(best.get(n, INF), n + bits(need_b & ~c))
    least = min(best)
    return least, [min(v for k, v in best.items() if k <= least + x) for x in range(b - a + 1)]


def longer_first_proof_i(top, small):
    cases = checked = 0
    for a, b, d in prices(top):
        if a == b or a + d == b:
            continue
        least, K = construction_i_total(a, b, d)
        assert least == a and K == [a + d] * (b - a) + [b], (a, b, d, least, K)
        cases += 1
        m = a + d - b
        if b + m + 2 * m * d <= small:
            assert construction_i_exhaustive(a, b, d) == (least, K), (a, b, d)
            checked += 1
    return {"triples": cases, "largest_b": top, "also_by_exhaustive_search": checked}


# ---------------------------------------------------------------- Theorem 9 under H2

def graphs(n):
    edges = list(itertools.combinations(range(n), 2))
    for k in range(2 ** len(edges)):
        yield [e for i, e in enumerate(edges) if k >> i & 1]


def cover(n, E):
    return min(bits(s) for s in range(2 ** n) if all(s >> u & 1 or s >> v & 1 for u, v in E))


def theorem_9(n, pairs):
    """The reduction from tau(E1) <= tau(E2) with H2 and one rule: two required events below the members
    of every set of the first group, and the x events required. All events are before D."""
    N, yes, count = n + 1, 0, 0
    x = [1 << i for i in range(N)]
    y = [1 << N + i for i in range(N)]
    v1 = [1 << 2 * N + i for i in range(n)]
    v2 = [1 << 2 * N + n + i for i in range(n)]
    all_x, upper = sum(x), 2 * N + 2 * n
    for E1, E2 in pairs:
        sets = [i | j for i in x for j in y]
        sets += [v1[u] | v1[v] | j for u, v in E1 for j in y]
        sets += [v2[u] | v2[v] | i for u, v in E2 for i in x]
        a, best = INF, []
        b = INF
        for s in range(2 ** upper):
            # a set that no chosen upper event meets needs both of its lower events
            size = bits(s) + 2 * sum(1 for h in sets if not s & h) if bits(s) <= 2 * N else INF
            if size < a:
                a, best = size, []
            if size == a:
                best.append(s)
            if s & all_x == all_x:
                b = min(b, size)
        k_min = min(a + bits(all_x & ~s) for s in best)
        t1, t2 = cover(n, E1), cover(n, E2)
        assert (a, b) == (N + min(t1, t2), N + t1)
        answer = t1 <= t2
        assert (a == b) == answer and (k_min == b) == answer and (k_min <= 2 * N - 1) == answer
        count, yes = count + 1, yes + answer
    return {"pairs_of_graphs": count, "positive": yes, "vertices": n}


def isomorphism_classes_3():
    """One labelled graph on three vertices for each number of edges: all four classes."""
    all_edges = [(0, 1), (0, 2), (1, 2)]
    return [all_edges[:k] for k in range(4)]


# ---------------------------------------------------------------- Theorem 8(a) with every source

def theorem_8a(events=3):
    """The least proof of B is a least cover also when the covered events themselves may be confirmed."""
    cases, subsets = 0, [s for s in range(1, 2 ** events)]
    full = 2 ** events - 1
    for k in range(1, 5):
        for fam in itertools.combinations(subsets, k):
            if sum(1 for i in range(events) if any(s >> i & 1 for s in fam)) < events:
                continue
            least = min(bits(c) for c in range(2 ** k)
                        if full == _union(fam[i] for i in range(k) if c >> i & 1))
            # events 0..events-1 required; auxiliary events after them; all before D
            down = [1 << i for i in range(events)] + [s | 1 << events + i for i, s in enumerate(fam)]
            n = events + k
            got = min(bits(c) for c in range(2 ** n)
                      if _union(down[i] for i in range(n) if c >> i & 1) & full == full)
            assert got == least
            cases += 1
    return {"families": cases}


def _union(masks):
    out = 0
    for x in masks:
        out |= x
    return out


# ---------------------------------------------------------------- the example after Proposition 12

def proposition_12_example():
    """Less disclosed about B does not mean a dearer supplement: a chain of four, a constant rule."""
    cuts = [0, 1, 3, 7, 15]
    j, B, Q = 3, {c: c for c in cuts}, {c: 0 for c in cuts}
    pb = proofs(cuts, j, 15, B)
    out = {}
    for name, s in (("empty", 0), ("x1 < D", 1)):
        left = [c for c in cuts if not (c ^ j) & s]
        out[name] = {"possible_grounds": len({B[c] for c in left}), "supplement": min(bits(t & ~s) for t in pb)}
    assert Q and out["empty"]["possible_grounds"] > out["x1 < D"]["possible_grounds"]
    assert out["empty"]["supplement"] == out["x1 < D"]["supplement"] == 2
    return out


def compute():
    return {
        "Proposition 7', any family of cuts": longer_first_proof_random(),
        "Proposition 7', construction (ii)": longer_first_proof_ii(4),
        "Proposition 7', construction (i), E = {m}, under H2": longer_first_proof_i(8, 22),
        "Theorem 9 under H2": [theorem_9(2, list(itertools.product(graphs(2), repeat=2))),
                               theorem_9(3, list(itertools.product(isomorphism_classes_3(), repeat=2)))],
        "Theorem 8(a), every source": theorem_8a(),
        "Proposition 12, the example of equal supplements": proposition_12_example(),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with audit_first_proof.json")
    args = ap.parse_args(argv)
    text = json.dumps(compute(), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        same = text == (HERE / "audit_first_proof.json").read_text(encoding="utf-8")
        print("results agree" if same else "results DIFFER")
        return 0 if same else 1
    (HERE / "audit_first_proof.json").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
