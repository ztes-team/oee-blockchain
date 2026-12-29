"""Direct cut enumeration for Theorem 7B and Table 4.

Run with Python 3.10+ and its standard library. The actual cut contains all
events. Each distinct cut suffices since the goals depend only on the cut.
This verifies attaining examples only. No lower bound on all possible orders
or all possible verdicts is inferred from these finite checks.
"""
from collections import Counter
from functools import cache
from math import comb
from pathlib import Path
import csv


class System:
    def __init__(self):
        self.above = []
        self.required = 0
        self.terms = [0]  # At least one positive conjunction is required.
        self.parity = 0
        self.equal = []

    def event(self, *above, auxiliary=False):
        # All relations in the examples are from lower to upper events.
        bit = 1 << len(self.above)
        self.above.append(sum(above))
        if not auxiliary:
            self.required |= bit
        return bit

    def bits(self, n, auxiliary=False):
        return [self.event(auxiliary=auxiliary) for i in range(n)]

    def require(self, *alternatives):
        self.terms = list({old | new for old in self.terms for new in alternatives})

    def cycle(self, n):
        x = self.bits(n, auxiliary=True)
        y = self.bits(n)
        left = [self.event(y[i], x[i]) for i in range(n)]
        right = [self.event(y[i], x[(i+1) % n]) for i in range(n)]
        return x, y, left, right

    def add_monotone(self, b, d, U, j):
        self.require(sum(self.bits(b-d)))
        r = d-U
        if j is None or U == 2:  # Full interval, including {0,1,2}.
            y = self.bits(d)
            p = [self.event(w) for w in y]
            self.require(sum(p[:U]) | sum(y[U:]),
                         *[(sum(y) ^ y[i]) | p[i] for i in range(U, d)])
        elif j == 1:
            x, y, left, right = self.cycle(U)
            H = sum(left + right)
            if r == 0:
                self.require(H, sum(y[1:]) | left[0])
            else:
                w = self.bits(r)
                p = [self.event(z) for z in w]
                self.require(H | sum(w),
                             *[sum(y) | (sum(w) ^ w[i]) | p[i] for i in range(r)])
        elif j == U-1:
            x, y, left, right = self.cycle(j)
            for i, w in enumerate(self.bits(d-j), start=j):
                left.append(self.event(w, x[0]) if i < U else self.event(w))
                right.append(self.event(w))
            self.require(sum(left + right))
        elif d == U:
            x1, y1, l1, r1 = self.cycle(j)
            x2, y2, l2, r2 = self.cycle(U-j)
            self.require(sum(l1+r1+l2+r2))
            if 2*j != U:
                self.require(self.event(x1[0], y2[0]))
        else:
            x, y, left, right = self.cycle(U)
            w = self.event()
            p, t = self.event(w, x[0]), self.event(w, x[j-1])
            self.require(sum(left + right))
            self.require(w, p | t | sum(y[j-1:]))
            for z in self.bits(r-1):
                self.require(self.event(z) | self.event(z))

    def add_equal(self, r):
        for z in self.bits(r):
            self.equal.append(z | self.event(z))

    def build(self, kind, b, d, U, j):
        r = d-U
        if kind == 'mon':
            self.add_monotone(b, d, U, j)
        elif j == 1 and U >= 3 and b == d > U:
            self.add_monotone(U+1, U+1, U, j)
            self.add_equal(r-1)
        else:
            self.add_monotone(U, U, U, j)
            if d == b:
                self.add_equal(r)
            else:
                self.parity = sum(self.bits(r+1))
                self.require(sum(self.bits(b-d-1)))
        return self

    def six(self, i):
        w1, w2, w3 = self.bits(3)
        p1, p2, p3 = self.event(w1), self.event(w2), self.event(w3)
        self.require(p1 | p2)
        if i == 0:
            self.equal.append(p3 | w3)
        else:
            self.require(p3)
            self.require(*[(w3, w1 | w2), (w1, w2), (w1, w2, w3)][i-1])
        return self

    def cuts(self, i=0, omitted=0):
        # Upper events are indexed first. An omitted event forces all of its
        # upper neighbors to be omitted. The recursion therefore generates
        # every legal cut once, represented by its difference from actuality.
        if i == len(self.above):
            yield omitted
            return
        yield from self.cuts(i+1, omitted)
        if not self.above[i] & ~omitted:
            yield from self.cuts(i+1, omitted | (1 << i))

    def accept(self, omitted):
        return (any((term & omitted) == 0 for term in self.terms)
                and (omitted & self.parity).bit_count() % 2 == 0
                and all((pair & omitted) in (0, pair) for pair in self.equal))

    def measure(self):
        # A set of true confirmations excludes a cut iff it meets the
        # omissions of that cut. Retain differences minimal under inclusion.
        assert self.accept(0)
        badQ, badB, badD = [], [], []
        count = 0
        for omitted in self.cuts():
            count += 1
            q = self.accept(omitted)
            if not q:
                badQ.append(omitted)
            if omitted & self.required:
                badB.append(omitted)
                if q:
                    badD.append(omitted)
            else:
                assert q
        Q, B, D = map(reduce_edges, (badQ, badB, badD))
        a, gamma = solve(Q)
        b, _ = solve(B)
        d, _ = solve(D)
        result = Counter()
        for S in gamma:
            # Solve the supplement on residual cuts from scratch. No assumption
            # that a shortest audit certificate gives an optimal supplement.
            supplement, _ = solve(tuple(delta for delta in B if not delta & S))
            result[a + supplement - b] += 1
        return len(self.above), a, b, d, result, count


def reduce_edges(edges):
    out = []
    for e in sorted(edges, key=int.bit_count):
        if not any((e & w) == w for w in out):
            out.append(e)
    return tuple(out)


@cache
def solve(edges):
    # Branch on each way to exclude the first still feasible counterexample.
    # Repeated solutions are merged by set union.
    if not edges:
        return 0, frozenset([0])
    options = edges[0]
    solutions = set()
    best = float('inf')
    while options:
        v = options & -options
        options ^= v
        cost, sets = solve(tuple(e for e in edges if not e & v))
        if cost + 1 < best:
            best = cost + 1
            solutions.clear()
        if cost + 1 == best:
            solutions.update(S | v for S in sets)
    return best, frozenset(solutions)


def expected(kind, b, d, U, j):
    """Read predictions separately from Table 4 and the interval claim."""
    r, c = d-U, (d-U if d == b else 0)
    if j is None:
        counts = {i: comb(U, i) for i in range(U+1)}
        if kind == 'mon':
            counts[1] += r
            return b+d, counts
        return b+U+c, counts
    if U == 2:
        Nm, gm, Na, ga = b+d, d+2, b+2+c, 4
    elif j == 1:
        Nm, gm = b+d+2*U, (4 if d == U else r+2)
        Na, ga = b+3*U+c, (3 if U < d == b else 4)
    elif j == U-1:
        Nm, gm, Na, ga = b+2*d+U-1, 3, b+3*U-1+c, 3
    else:
        Nm, gm = (b+3*U+(2*j != U), 4 if 2*j == U else 3) if d == U else (b+2*d+U, 3)
        Na, ga = b+3*U+c+(2*j != U), (4 if 2*j == U else 3)
    N, g = (Nm, gm) if kind == 'mon' else (Na, ga)
    return N, {0: 1, j: g-2, U: 1}


def verify(limit=6):
    rows = []

    def check(label, kind, b, d, U, j, system, prediction):
        solve.cache_clear()
        N, a_obs, b_obs, d_obs, counts, cuts = system.measure()
        obs = N, a_obs, b_obs, d_obs, dict(counts)
        aim = prediction[0], b, b, d, prediction[1]
        row = [label, kind, b, d, U, j, N, a_obs, b_obs, d_obs, sum(counts.values()),
               ' '.join(str(counts[i]) for i in range(U+1)), cuts]
        if obs != aim:
            raise AssertionError((row, obs, aim))
        rows.append(row)

    for b in range(1, limit+1):
        for d in range(1, b+1):
            for U in range(1, d+1):
                for j in [None, *range(1, U)]:
                    label = 'interval' if j is None else 'table3A'
                    for kind in ('mon', 'any'):
                        args = (kind, b, d, U, j)
                        check(label, *args, System().build(*args), expected(*args))
    for i, counts in enumerate([(1, 2, 1), (1, 3, 1), (1, 3, 2), (1, 3, 3)]):
        check('six', 'rule'+str(i+1), 3, 3, 2, 1, System().six(i), (6, dict(enumerate(counts))))
    with Path(__file__).with_suffix('.csv').open('w', newline='', encoding='utf-8') as f:
        out = csv.writer(f)
        out.writerow(['case', 'class', 'b', 'd', 'U', 'j', 'N', 'observed_a', 'observed_b',
                      'observed_d', 'g', 'n_0_to_n_U', 'cuts'])
        out.writerows(rows)
    print('Matches:', len(rows), 'by case:', dict(Counter(r[0] for r in rows)))
    print('Table rows by class:', dict(Counter(r[1] for r in rows if r[0]=='table3A')))
    print('Cuts over all runs:', sum(r[-1] for r in rows))
    print('Largest event count:', max(r[6] for r in rows))
    print('Six-event count vectors:', [r[-2] for r in rows if r[0]=='six'])


if __name__ == '__main__':
    verify()
