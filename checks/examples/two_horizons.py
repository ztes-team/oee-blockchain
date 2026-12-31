"""Two horizons (§6.4 of the article, Proposition 8″): separate permissions for the partner and the auditor, partial audits.

    python checks/examples/two_horizons.py            prints the table
    python checks/examples/two_horizons.py --check    compares it with two_horizons.txt

Python 3.10+, standard library only. The partner may receive the comparisons in Z1 and the auditor those in Z2, which
contains Z1. The audit asks for the verdict with the cut on the streams W, a part of the required streams R; W = R is the
full audit. The program computes every certificate from the definition. It tests all parts of the proposition for every partial
order, actual cut, set R, verdict, part W and pair of permissions on up to three data events, and on two fixed samples with four
events. In the second sample one event changes the rule, and the two rules may require different streams. In these cases every
order that extends the partial order is possible (H2). Parts (i) to (iii) do not need H2, and a third sample tests them on
arbitrary sets of possible cuts. One example shows that part (iv) needs it. Another shows that part (iii)
needs the same permitted comparisons: a narrower audit costs more once an auxiliary event is no longer permitted.
"""
import random
import sys
from itertools import product
from pathlib import Path

size = [bin(s).count('1') for s in range(1 << 10)]


def orders(n):
    """all strict partial orders on range(n), as sets of pairs"""
    pairs = [(x, y) for x in range(n) for y in range(n) if x != y]
    for keep in product((0, 1), repeat=len(pairs)):
        r = {p for p, k in zip(pairs, keep) if k}
        if all((y, x) not in r for x, y in r) and all((x, z) in r for x, y in r for w, z in r if w == y):
            yield r


def cuts(n, order):
    """the possible sets of events before the decision, as bit sets: with y also every x < y"""
    return [c for c in range(1 << n) if all(c >> x & 1 or not c >> y & 1 for x, y in order)]


def certificates(n, family, value, actual):
    """for each set of comparisons, whether it settles the value at the actual cut"""
    other = [c ^ actual for c in family if value[c] != value[actual]]
    return [all(x & s for x in other) for s in range(1 << n)]


def permissions(n):
    """all pairs of a set Z1 and a set Z2 that contains it"""
    return [(z1, z2) for z2 in range(1 << n) for z1 in range(1 << n) if z1 & ~z2 == 0]


def totals(for_q, for_t, z1, z2):
    """a, b and the total cost of each shortest certificate for Q within Z1; None where a certificate does not exist"""
    q = [s for s, ok in enumerate(for_q) if ok and s & ~z1 == 0]
    t = [s for s, ok in enumerate(for_t) if ok and s & ~z2 == 0]
    a, b = (min((size[s] for s in x), default=None) for x in (q, t))
    if a is None or b is None:
        return a, b, {}
    return a, b, {s: min(size[u] for u in t if s & ~u == 0) for s in q if size[s] == a}


NAMES = ('cases', 'both decide', 'a above b', 'total above 2b', 'partial audit cheaper', 'messages limited to the decision')


def test(n, family, q, basis, required, actual, pairs, count, every_order=True):
    for_q = certificates(n, family, q, actual)
    given_q = [c for c in family if q[c] == q[actual]]
    parts = [w for w in range(1 << n) if w & ~required == 0]
    goals = {w: {c: (q[c], basis[c] & w) for c in family} for w in parts}
    for_t = {w: certificates(n, family, goals[w], actual) for w in parts}
    known_q = {w: certificates(n, given_q, goals[w], actual) for w in parts}
    for z1, z2 in pairs:
        full = totals(for_q, for_t[required], z1, z2)[2]
        for w in parts:
            count['cases'] += 1
            a, b, K = totals(for_q, for_t[w], z1, z2)
            assert (a is not None) == for_q[z1] and (b is not None) == for_t[w][z2]          # (i)
            if not K:
                continue
            count['both decide'] += 1
            d = min(size[s] for s, ok in enumerate(known_q[w]) if ok and s & ~z2 == 0)
            assert d <= b and all(max(a, b) <= k <= a + d for k in K.values())                # (ii)
            if z1 == z2:
                assert a <= b and max(K.values()) <= 2 * b
            for s, k in K.items():
                after_s = {goals[w][c] for c in family if (c ^ actual) & s == 0}
                if after_s == {goals[w][c] for c in given_q}:                                 # s reveals nothing beyond Q
                    count['messages limited to the decision'] += 1
                    assert k == a + d or not every_order                                      # (iv)
            count['a above b'] += a > b
            count['total above 2b'] += max(K.values()) > 2 * b
            if full:
                assert all(K[s] <= full[s] for s in K)                                         # (iii)
                count['partial audit cheaper'] += any(K[s] < full[s] for s in K)


def run():
    out = ['n events x precede z, all before the decision; the rule asks for every x, and only the auditor may see z']
    for n in range(1, 7):
        family = cuts(n + 1, {(i, n) for i in range(n)})
        xs, everything = (1 << n) - 1, (1 << n + 1) - 1
        q = {c: c & xs == xs for c in family}
        t = {c: (q[c], c & xs) for c in family}
        a, b, K = totals(certificates(n + 1, family, q, everything), certificates(n + 1, family, t, everything), xs, everything)
        out.append(f'  n = {n}: a = {a}, b = {b}, total {sorted(K.values())}')
        assert (a, b, list(K.values())) == (n, 1, [n])
    out.append('Proposition 8, confirmed admission, b streams y < x after the decision, one change G of the rule')
    for b0 in (1, 2, 3):
        n = 2 * b0 + 1                                                    # bits: y_i = 2i, x_i = 2i + 1, G = 2 b0
        g, ys = 1 << 2 * b0, sum(1 << 2 * i for i in range(b0))
        family = [c for c in cuts(n, {(2 * i, 2 * i + 1) for i in range(b0)}) if c & g or c & ~g & ~ys]      # admitted
        q = {c: bool(c & g) for c in family}
        t = {c: (q[c], c & ~g) for c in family}                           # both rules read every data stream
        fq, ft = certificates(n, family, q, g), certificates(n, family, t, g)
        every = (1 << n) - 1
        for name, z1 in (('without the comparison of G', every & ~g), ('with it', every)):
            a, b, K = totals(fq, ft, z1, every)
            out.append(f'  b = {b0}, partner {name}: a = {a}, b = {b}, totals from {min(K.values())} to {max(K.values())}')
    for n in (1, 2, 3):
        count = dict.fromkeys(NAMES, 0)
        pairs = permissions(n)
        for order in orders(n):
            family = cuts(n, order)
            for required in range(1 << n):
                bases = sorted({c & required for c in family})
                for values in product((False, True), repeat=len(bases)):
                    verdict = dict(zip(bases, values))
                    q = {c: verdict[c & required] for c in family}
                    for actual in family:
                        test(n, family, q, {c: c for c in family}, required, actual, pairs, count)
        out.append(f'{n} data events, every case: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    draw = random.Random(2026)
    count = dict.fromkeys(NAMES, 0)
    four = [cuts(4, o) for o in orders(4)]
    pairs = permissions(4)
    for _ in range(2000):
        family = draw.choice(four)
        required = sum(1 << i for i in range(4) if draw.random() < 0.8)
        verdict = {b: draw.random() < 0.5 for b in sorted({c & required for c in family})}
        test(4, family, {c: verdict[c & required] for c in family}, {c: c for c in family}, required, draw.choice(family), pairs, count)
    out.append('4 data events, sample: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    count = dict.fromkeys(NAMES, 0)
    for _ in range(2000):                                                 # event 3 changes the rule
        family = draw.choice(four)
        reads = [sum(1 << i for i in range(3) if draw.random() < 0.7) for _ in range(2)]
        basis = {c: c & reads[c >> 3] for c in family}
        verdict = {x: draw.random() < 0.5 for x in sorted({(c >> 3, basis[c]) for c in family})}
        q = {c: (c >> 3, verdict[c >> 3, basis[c]]) for c in family}
        test(4, family, q, basis, reads[0] | reads[1], draw.choice(family), pairs, count)
    out.append('3 data events and a change of the rule, sample: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    count = dict.fromkeys(NAMES, 0)
    for _ in range(2000):                                                 # arbitrary possible cuts: parts (i) to (iii)
        family = draw.sample(range(16), draw.randint(2, 8))
        reads = [sum(1 << i for i in range(3) if draw.random() < 0.7) for _ in range(2)]
        basis = {c: c & reads[c >> 3] for c in family}
        verdict = {x: draw.random() < 0.5 for x in sorted({(c >> 3, basis[c]) for c in family})}
        q = {c: (c >> 3, verdict[c >> 3, basis[c]]) for c in family}
        test(4, family, q, basis, reads[0] | reads[1], family[0], pairs, count, every_order=False)
    out.append('the same without H2, sample: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    p, q, r, s = 1, 2, 4, 8                                               # companion §S5.3, after Proposition 12
    family = [p, r, p | q | r, p | q | s, q | r | s]
    verdict = {c: bool(c & p or not c & q) for c in family}
    basis = {c: (verdict[c], c & (p | q)) for c in family}
    a, b, K = totals(certificates(4, family, verdict, p), certificates(4, family, basis, p), 15, 15)
    given_q = [c for c in family if verdict[c]]
    d = min(size[x] for x, ok in enumerate(certificates(4, given_q, basis, p)) if ok)
    assert {basis[c] for c in family if not (c ^ p) & s} == {basis[c] for c in given_q}
    out.append(f'part (iv) needs H2: a = {a}, b = {b}, d = {d}, and a message that reveals nothing beyond the decision has the total {K[s]}')
    assert (a, b, d, K[s]) == (1, 2, 2, 2)
    x, y, t, z = 1, 2, 4, 8                                               # x, y and t are required, z is auxiliary; all precede D
    family = cuts(4, {(0, 3), (1, 3), (2, 3)})
    verdict = {c: bool(c & (x | y | t)) for c in family}
    audit = {w: certificates(4, family, {c: (verdict[c], c & w) for c in family}, 15) for w in (x | y | t, x | y)}
    cost = [totals(certificates(4, family, verdict, 15), audit[w], t, z2)[2][t] for w, z2 in ((x | y | t, 15), (x | y, 15), (x | y, x | y | t))]
    out.append('part (iii) needs the same permitted comparisons: the full audit costs {}, a narrower one {}, and {} without the auxiliary event'.format(*cost))
    assert len(family) == 9 and cost == [2, 2, 3]
    out.append('Every part of the proposition holds in every case to which it applies.')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    text = run()
    stored = Path(__file__).with_suffix('.txt')
    if '--check' in sys.argv:
        if stored.read_text(encoding='utf-8') != text:
            sys.exit('two_horizons.txt differs')
        print('two_horizons.txt: PASS')
    else:
        print(text, end='')
