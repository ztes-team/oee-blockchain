"""Finite checks of the statements added in manuscript 1.31 (Theorems 8 and 9, Propositions 12-15).

Every statement is checked from the definitions: a history is reduced to its cut (the events before the
decision D), a set S of events is a proof of a goal T when every possible cut that agrees with the actual
one on S gives the same T, and costs are minima over all S. The program uses only the standard library
and imports nothing from the other checks. It writes results.json; with --check it computes everything
again and compares. The checks test the statements and the reductions on small cases; they do not
replace the proofs.
"""
import argparse
import json
import random
import sys
from itertools import combinations, permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
INF = float("inf")


# ---------------------------------------------------------------- definitions

def size(s):
    return bin(s).count("1")


def subsets(z):
    s = z
    while True:
        yield s
        if s == 0:
            return
        s = (s - 1) & z


def proves(val, s, j, cuts):
    vj = val[j]
    return all(val[k] == vj for k in cuts if (k ^ j) & s == 0)


def proof_sets(val, j, cuts, z):
    return [s for s in subsets(z) if proves(val, s, j, cuts)]


def least(sets, weight=size):
    return min(map(weight, sets), default=INF)


def supplement(s, b_proofs, weight=size):
    return min((weight(t & ~s) for t in b_proofs), default=INF)


def posets(n, required=()):
    """Strict partial orders on 0..n-1 as sets of pairs, containing the required pairs."""
    pairs = [p for p in combinations(range(n), 2) if p not in required and (p[1], p[0]) not in required]
    for digits in product((-1, 0, 1), repeat=len(pairs)):
        rel = set(required)
        for (u, v), d in zip(pairs, digits):
            if d:
                rel.add((u, v) if d == 1 else (v, u))
        if all((a, d) in rel for a, b in rel for c, d in rel if b == c):
            yield frozenset(rel)


def cuts_of(rel, events, dec):
    """The cuts of the linear extensions of rel: down-sets with every x < dec inside and dec < x outside."""
    out = []
    for j in range(1 << events):
        ok = True
        for a, b in rel:
            if b == dec and a < events:
                ok = ok and j >> a & 1
            elif a == dec and b < events:
                ok = ok and not j >> b & 1
            elif a < events and b < events:
                ok = ok and (not j >> b & 1 or j >> a & 1)
            if not ok:
                break
        if ok:
            out.append(j)
    return out


def extensions(rel, n):
    for p in permutations(range(n)):
        pos = {x: i for i, x in enumerate(p)}
        if all(pos[a] < pos[b] for a, b in rel):
            yield pos


def min_hitting(family, ground):
    sets = [s for s in subsets(ground) if all(s & f for f in family)]
    return least(sets), sets


# ---------------------------------------------------------------- Theorem 8

def theorem8a():
    """H2 and auxiliary sources: c_B is the least set cover (A.3); with Z = R it is |M| + |N|."""
    n = bad = 0
    ground = 3
    all_sets = list(range(1, 1 << ground))
    for pick in range(1, 1 << len(all_sets)):
        fam = [all_sets[i] for i in range(len(all_sets)) if pick >> i & 1]
        if len(fam) > 5:
            continue
        ev = ground + len(fam)
        rel = {(x, ground + i) for i, f in enumerate(fam) for x in range(ground) if f >> x & 1}
        cuts = cuts_of(rel, ev, ev)
        r = (1 << ground) - 1
        val = {k: k & r for k in cuts}
        j = (1 << ev) - 1
        cover = min((len(c) for m in range(len(fam) + 1) for c in combinations(fam, m)
                     if __import__("functools").reduce(int.__or__, c, 0) == r), default=INF)
        aux = j & ~r
        n += 1
        bad += least(proof_sets(val, j, cuts, aux)) != cover
        whole = min((len(c) for m in range(ground + 1) for c in combinations(fam + [1, 2, 4], m)
                     if __import__("functools").reduce(int.__or__, c, 0) == r), default=INF)
        bad += least(proof_sets(val, j, cuts, j)) != whole
        bad += least(proof_sets(val, j, cuts, r)) != ground
    return {"families": n, "violations": bad}


def theorem8b():
    """H2, nondecreasing rule given as a CNF without negation, P empty, unit streams: c_Q is the least
    hitting set of the clauses; and a proof is checked on the least and the greatest agreeing cut."""
    n = bad = 0
    for v in (2, 3, 4):
        full = (1 << v) - 1
        clauses_all = list(range(1, 1 << v))
        cuts = list(range(1 << v))
        picks = range(1, 1 << len(clauses_all)) if v < 4 else random.Random(8).sample(range(1, 1 << 15), 3000)
        for pick in picks:
            cl = [clauses_all[i] for i in range(len(clauses_all)) if pick >> i & 1]
            val = {k: all(k & c for c in cl) for k in cuts}
            n += 1
            bad += least(proof_sets(val, full, cuts, full)) != min_hitting(cl, full)[0]
            j = pick % (1 << v)
            for s in subsets(full):
                two = val[j & s] == val[j | (full & ~s)] == val[j]
                bad += two != proves(val, s, j, cuts)
    return {"rules": n, "violations": bad}


def qsat_rule(phi, nx, ny):
    """F of the reduction: events p_i, q_i for each x_i, and y_1..y_ny; phi(x, y) as a table."""
    def rule(k):
        both = False
        x = 0
        for i in range(nx):
            p, q = k >> 2 * i & 1, k >> 2 * i + 1 & 1
            if not p and not q:
                return False
            both = both or (p and q)
            x |= p << i
        return bool(both or phi[(x, k >> 2 * nx)])
    return rule


def theorem8c():
    """H2, arbitrary rule: c_Q <= n exactly when (exists x)(for all y) phi; and after an independent
    confirmation of admission c_B of the rule 'not F or everything before D' equals the same cost."""
    n = yes = bad = 0
    rnd = random.Random(31)
    tables = []
    for nx, ny in ((1, 1), (1, 2), (2, 1)):
        keys = [(x, y) for x in range(1 << nx) for y in range(1 << ny)]
        tables += [(nx, ny, dict(zip(keys, bits))) for bits in product((0, 1), repeat=len(keys))]
    keys = [(x, y) for x in range(4) for y in range(4)]
    for _ in range(300):
        tables.append((2, 2, {k: int(rnd.random() < 0.72) for k in keys}))
    for nx, ny, phi in tables:
        v = 2 * nx + ny
        full = (1 << v) - 1
        cuts = list(range(1 << v))
        rule = qsat_rule(phi, nx, ny)
        val = {k: rule(k) for k in cuts}
        want = any(all(phi[(x, y)] for y in range(1 << ny)) for x in range(1 << nx))
        c = least(proof_sets(val, full, cuts, full))
        n += 1
        yes += want
        bad += (c <= nx) != want
        accepted = [k for k in cuts if not val[k] or k == full]       # H+ of F' = (not F) or J = V
        cb = least(proof_sets({k: k for k in accepted}, full, accepted, full))
        bad += cb != c
    return {"formulas": n, "true": yes, "violations": bad}


def additive_cost(streams, phi, theta, actual, known, allowed, gov):
    """The dynamic program of Theorem 8(d). streams: lists of event indices; phi[i][l] the contribution
    of prefix length l; known[i] = (lo, hi); allowed: bit set Z; gov: index of the governing stream."""
    total = sum(phi[i][actual[i]] for i in range(len(streams)) if i != gov)
    positive = total >= theta
    table = {0: 0}
    cost_g = None
    for i, st in enumerate(streams):
        p = actual[i]
        lo, hi = known[i]
        lows = [(0, lo)] + [(1, l + 1) for l in range(lo, p) if allowed >> st[l] & 1][-1:]
        ups = [(0, hi)] + [(1, l) for l in range(p, hi) if allowed >> st[l] & 1][:1]
        if i == gov:
            ok = [a + b for a, l in lows for b, u in ups if l == u == p]
            if not ok:
                return INF
            cost_g = min(ok)
            continue
        opts = {}
        for a, l in lows:
            for b, u in ups:
                vals = [phi[i][x] for x in range(l, u + 1)]
                w = min(vals) if positive else -max(vals)
                opts[a + b] = max(opts.get(a + b, -INF), w)
        new = {}
        for c, w in table.items():
            for c2, w2 in opts.items():
                new[c + c2] = max(new.get(c + c2, -INF), w + w2)
        table = new
    good = [c for c, w in table.items() if (w >= theta if positive else -w < theta)]
    return min(good, default=INF) + (cost_g or 0)


def theorem8d():
    """Additive rules on local streams with known positions towards D: the dynamic program against
    exhaustive search, with an activation-dependent rule, on random instances with a fixed seed."""
    rnd = random.Random(2026)
    n = bad = infinite = 0
    for _ in range(4000):
        ns = rnd.randint(1, 3)
        lens = [rnd.randint(1, 3) for _ in range(ns)]
        while sum(lens) > 7:
            lens[lens.index(max(lens))] -= 1
        gov = 0 if rnd.random() < 0.5 else None
        streams, c = [], 0
        for m in lens:
            streams.append(list(range(c, c + m)))
            c += m
        ev = c
        actual = [rnd.randint(0, m) for m in lens]
        known = [(rnd.randint(0, p) if rnd.random() < .3 else 0,
                  rnd.randint(p, m) if rnd.random() < .3 else m) for p, m in zip(actual, lens)]
        ng = lens[0] + 1 if gov == 0 else 1
        phis = [[[rnd.randint(-3, 3) for _ in range(m + 1)] for m in lens] for _ in range(ng)]
        thetas = [rnd.randint(-3, 3) for _ in range(ng)]
        cuts, val = [], {}
        for pref in product(*[range(lo, hi + 1) for lo, hi in known]):
            k = 0
            for st, l in zip(streams, pref):
                for x in st[:l]:
                    k |= 1 << x
            g = pref[0] if gov == 0 else 0
            s = sum(phis[g][i][pref[i]] for i in range(ns) if i != gov)
            cuts.append(k)
            val[k] = (g, s >= thetas[g])
        j = sum(1 << x for st, l in zip(streams, actual) for x in st[:l])
        z = (1 << ev) - 1 if rnd.random() < .5 else rnd.randrange(1 << ev)
        g0 = actual[0] if gov == 0 else 0
        got = additive_cost(streams, phis[g0], thetas[g0], actual, known, z, gov)
        want = least(proof_sets(val, j, cuts, z))
        n += 1
        bad += got != want
        infinite += want == INF
    return {"instances": n, "without_a_proof": infinite, "violations": bad}


# ---------------------------------------------------------------- Theorem 9

def theorem9():
    """The reduction from tau(G) <= tau(H): delta = 0, K_min = b and K_min <= 2N - 1 all decide it."""
    n = bad = yes = 0
    for nv in (2, 3):
        edges = list(combinations(range(nv), 2))
        graphs = [[e for i, e in enumerate(edges) if m >> i & 1] for m in range(1 << len(edges))]
        big = nv + 1
        x = [1 << i for i in range(big)]
        y = [1 << big + i for i in range(big)]
        gv = [1 << 2 * big + i for i in range(nv)]
        hv = [1 << 2 * big + nv + i for i in range(nv)]
        full = (1 << 2 * big + 2 * nv) - 1

        def tau(g):
            return min(size(s) for s in range(1 << nv) if all(s >> a & 1 or s >> b & 1 for a, b in g))
        for g in graphs:
            for h in graphs:
                qfam = [a | b for a in x for b in y] + [gv[a] | gv[b] | t for a, b in g for t in y] \
                    + [hv[a] | hv[b] | t for a, b in h for t in x]
                bfam = qfam + x
                a = b = INF
                best_q, bsets = [], []
                for s in range(full + 1):
                    if all(s & f for f in qfam):
                        z = size(s)
                        if z < a:
                            a, best_q = z, []
                        if z == a:
                            best_q.append(s)
                        if all(s & f for f in x):
                            b = min(b, z)
                            bsets.append(s)
                kmin = min(a + supplement(s, bsets) for s in best_q)
                want = tau(g) <= tau(h)
                n += 1
                yes += want
                bad += ((a == b) != want) + ((kmin == b) != want) + ((kmin <= 2 * big - 1) != want)
    return {"pairs_of_graphs": n, "true": yes, "violations": bad}


# ---------------------------------------------------------------- Proposition 12

def median(a, b, c):
    return a & b | a & c | b & c


def prop12():
    """Purpose limitation and readiness for audit, for every family of cuts of three events, every rule
    on the cuts, two activations or one, and every Z."""
    tested = bad_a = bad_c = outside = 0
    example = None
    models = []
    # events 0, 1, 2; model 1: constant activation, B is the cut on R; model 2: event 0 is governing
    for r in (0b001, 0b011, 0b111):
        models.append(("const", lambda k, r=r: (0, k & r), lambda k, r=r: r))
    models.append(("gov", lambda k: (k & 1, k & (0b011 if not k & 1 else 0b101)),
                   lambda k: 0b011 if not k & 1 else 0b101))
    rnd = random.Random(12)
    for name, base, req in models:
        for fam in range(1, 256):
            cuts = [k for k in range(8) if fam >> k & 1]
            closed = all(median(a, b, c) in cuts for a in cuts for b in cuts for c in cuts)
            bases = sorted({base(k) for k in cuts})
            rules = list(product((0, 1), repeat=len(bases)))
            if len(rules) > 32:
                rules = rnd.sample(rules, 32)
            for bits in rules:
                f = dict(zip(bases, bits))
                B = {k: base(k) for k in cuts}
                Q = {k: (B[k][0], f[B[k]]) for k in cuts}
                for j in cuts:
                    same = [k for k in cuts if Q[k] == Q[j]]
                    bq = {B[k] for k in same}
                    for z in range(8):
                        bp = [s for s in subsets(z) if proves(B, s, j, cuts)]
                        if not bp:
                            continue
                        d = least([s for s in subsets(z) if proves(B, s, j, same)])
                        info = []
                        for s in subsets(z):
                            if not proves(Q, s, j, cuts):
                                continue
                            rem = frozenset(k for k in cuts if (k ^ j) & s == 0)
                            beta = frozenset(B[k] for k in rem)
                            info.append((s, rem, beta, supplement(s, bp)))
                        good = closed or z & ~req(j) == 0
                        for s, rem, beta, rs in info:
                            tested += 1
                            bad_a += (rs == 0) != (len(beta) == 1) or rs > d
                            for s2, rem2, beta2, rs2 in info:
                                if rem <= rem2:
                                    bad_a += rs > rs2
                                if beta <= beta2 and rs > rs2:
                                    if good:
                                        bad_c += 1
                                    else:
                                        outside += 1
                            if beta == bq and rs != d or rs > len(beta) - 1:
                                if good:
                                    bad_c += 1
                                elif example is None and beta == bq and rs != d and name == "const":
                                    example = {"R": bin(req(j)), "Z": bin(z), "cuts": [bin(k) for k in cuts],
                                               "actual": bin(j), "F": {str(k): Q[k][1] for k in cuts},
                                               "S": bin(s), "r": rs, "d": d}
    return {"proofs_of_Q": tested, "violations_a": bad_a, "violations_b": bad_c,
            "failures_without_the_condition": outside, "example_without_the_condition": example}


# ---------------------------------------------------------------- Proposition 13

def prop13():
    """Weights. Every order on up to three events and D (H2), every cut, Z = R = V: the boundary is
    contained in every proof of B, so it is the lightest for any weights; the bounds on K; and
    K_min = b when a boundary event is never dearer than an event it covers."""
    rnd = random.Random(13)
    n = bad = above = 0
    ratio = 0.0
    for ev in (1, 2, 3):
        for rel in posets(ev + 1):
            cuts = cuts_of(rel, ev, ev)
            full = (1 << ev) - 1
            B = {k: k for k in cuts}
            for j in cuts:
                bp = proof_sets(B, j, cuts, full)
                low = [s for s in bp if size(s) == least(bp)]
                core = low[0]
                bad += len(low) != 1 or any(core & ~s for s in bp)
                for _ in range(3):
                    f = {k: rnd.randint(0, 1) for k in cuts}
                    qp = proof_sets(f, j, cuts, full)
                    for mode in ("free", "dominated"):
                        w = [rnd.randint(1, 9) for _ in range(ev)]
                        if mode == "dominated":
                            for x in range(ev):
                                if core >> x & 1:
                                    for y in range(ev):
                                        up = (y, x) in rel and j >> x & 1 and j >> y & 1
                                        dn = (x, y) in rel and not j >> x & 1 and not j >> y & 1
                                        if up or dn:
                                            w[x] = min(w[x], w[y])

                        def weight(s, w=tuple(w)):
                            return sum(w[i] for i in range(ev) if s >> i & 1)
                        b = least(bp, weight)
                        a = least(qp, weight)
                        same = [k for k in cuts if f[k] == f[j]]
                        d = least(proof_sets(B, j, same, full), weight)
                        ks = [a + supplement(s, bp, weight) for s in qp if weight(s) == a]
                        n += 1
                        bad += b != weight(core) or not a <= b <= a + d or min(ks) < b or max(ks) > 2 * b \
                            or max(ks) > a + d or (b > 0 and min(ks) >= 2 * b)
                        if mode == "dominated":
                            bad += min(ks) != b
                        elif min(ks) > b:
                            above += 1
                            ratio = max(ratio, min(ks) / b)
    return {"cases": n, "violations": bad, "K_min_above_b_with_free_weights": above,
            "greatest_K_min_over_b": round(ratio, 4)}


# ---------------------------------------------------------------- Proposition 14

def prop14():
    """Partial orders of admission: for every order P on up to three events and D, the pasts of D in the
    partial orders that extend P are exactly the cuts of the linear extensions of P."""
    n = hist = bad = 0
    for ev in (1, 2, 3):
        allp = list(posets(ev + 1))
        for rel in allp:
            cuts = set(cuts_of(rel, ev, ev))
            pasts = set()
            for h in allp:
                if rel <= h:
                    hist += 1
                    pasts.add(sum(1 << x for x in range(ev) if (x, ev) in h))
            linear = {sum(1 << x for x in range(ev) if pos[x] < pos[ev]) for pos in extensions(rel, ev + 1)}
            n += 1
            bad += not pasts == cuts == linear
    return {"orders": n, "partially_ordered_histories": hist, "violations": bad}


# ---------------------------------------------------------------- Proposition 15

def prop15():
    """Two decisions D1 < D2 of known order: the maximal relevant facts are the unique least proof of
    both histories; compared with the sum and with the direct cost of one decision."""
    rnd = random.Random(15)
    n = bad = saved = shorter = 0
    for ev in (1, 2, 3):
        d1, d2 = ev, ev + 1
        for rel in posets(ev + 2, required=((d1, d2),)):
            exts = list(extensions(rel, ev + 2))
            states = sorted({tuple(tuple(pos[x] < pos[d] for x in range(ev)) for d in (d1, d2)) for pos in exts})
            full = (1 << ev) - 1
            reqs = [(full, full)]
            for _ in range(2):
                reqs.append((rnd.randint(1, full), rnd.randint(1, full)))
            for r in reqs:
                facts = [(x, i) for i in (0, 1) for x in range(ev) if r[i] >> x & 1]
                for h0 in states:
                    def goal(h, i):
                        return tuple(h[i][x] for x in range(ev) if r[i] >> x & 1)
                    le = lambda a, b: a == b or (a, b) in rel
                    pos_f = [(x, i) for x, i in facts if h0[i][x] and (x, ev + i) not in rel]
                    neg_f = [(x, i) for x, i in facts if not h0[i][x] and (ev + i, x) not in rel]
                    core = {f for f in pos_f if not any(g != f and le(f[0], g[0]) and g[1] <= f[1] for g in pos_f)} \
                        | {f for f in neg_f if not any(g != f and le(g[0], f[0]) and f[1] <= g[1] for g in neg_f)}

                    def ok(s, goals=(0, 1)):
                        return all(goal(h, i) == goal(h0, i) for h in states
                                   if all(h[i][x] == h0[i][x] for x, i in s) for i in goals)
                    suff = [frozenset(c) for m in range(len(facts) + 1) for c in combinations(facts, m) if ok(c)]
                    n += 1
                    bad += frozenset(core) not in suff or any(not core <= s for s in suff)
                    single = []
                    for i in (0, 1):
                        own = [f for f in facts if f[1] == i]
                        single.append(min(m for m in range(len(own) + 1) for c in combinations(own, m) if ok(c, (i,))))
                    bad += len(core) > sum(single)
                    saved += len(core) < sum(single)
                    shorter += len(core) < max(single)
    return {"cases": n, "violations": bad, "joint_proof_shorter_than_the_sum": saved,
            "joint_proof_shorter_than_one_direct_proof": shorter}


PARTS = {
    "Theorem 8(a): auxiliary sources": theorem8a, "Theorem 8(b): nondecreasing rules": theorem8b,
    "Theorem 8(c): arbitrary rules": theorem8c, "Theorem 8(d): additive rules": theorem8d,
    "Theorem 9: choice of the first proof": theorem9, "Proposition 12: purpose and audit": prop12,
    "Proposition 13: weights": prop13, "Proposition 14: partial orders": prop14,
    "Proposition 15: two decisions": prop15,
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the stored results")
    ap.add_argument("--only", help="run the parts whose name contains this text and print them")
    args = ap.parse_args(argv)
    res = {k: f() for k, f in PARTS.items() if not args.only or args.only in k}
    text = json.dumps(res, indent=2, ensure_ascii=False) + "\n"
    if args.only:
        print(text)
        return 0
    if args.check:
        same = text == (HERE / "results.json").read_text(encoding="utf-8")
        print("results agree" if same else "results DIFFER")
        return 0 if same else 1
    (HERE / "results.json").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
