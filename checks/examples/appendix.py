"""Appendix A of the article: every construction, built from its wording and solved from scratch. Python 3.10+, no packages.

    python checks/examples/appendix.py            prints the table
    python checks/examples/appendix.py --check    compares it with appendix.txt

Each history is replaced by the set of events on which it differs from the actual one. A set of comparisons is a certificate for
a goal exactly when it meets every difference that changes the goal. The program finds the shortest certificates for Q, the
costs a, b and d, and the total cost of each shortest certificate, and compares them with the values that the proofs state.
It imports nothing from the other programs of this repository. It does not search for smaller realizations, so the lower bounds on
the numbers of events rest on the proofs.
"""
import sys
from collections import Counter
from itertools import chain, combinations, product
from math import comb
from pathlib import Path

size = int.bit_count


def subsets(items):
    items = list(items)
    return chain.from_iterable(combinations(items, k) for k in range(len(items) + 1))


def minimal(family):
    kept = []
    for f in sorted(set(family), key=size):
        if not any(k & ~f == 0 for k in kept):
            kept.append(f)
    return kept


def covers(family, k, chosen=0, banned=0):
    """Sets of at most k signs that meet every member of the family, among them all inclusion-minimal ones."""
    if not family:
        yield chosen
        return
    if k == 0:
        return
    left = min((f & ~banned for f in family), key=size)
    while left:
        e = left & -left
        left ^= e
        yield from covers([f for f in family if not f & e], k - 1, chosen | e, banned)
        banned |= e


def least(family):
    if 0 in family:
        return None
    return next(k for k in range(200) if next(covers(family, k), None) is not None)


class Result:
    def __init__(self, q, b, given):
        self.q, self.basis, given = minimal(q), minimal(b), minimal(given)
        self.a, self.b, self.d = least(self.q), least(self.basis), least(given)
        self.messages = list(covers(self.q, self.a))
        self.profile = dict(sorted(Counter(self.total(s) - self.b for s in self.messages).items()))
        self.costs, self.E = (self.a, self.b, self.d), set(self.profile)

    def total(self, s):
        return size(s) + least([f for f in self.basis if not f & s])


class Order:
    """Named events and the known relations among them."""
    def __init__(self, relations=(), isolated=()):
        self.events = list(dict.fromkeys([*chain.from_iterable(relations), *isolated]))
        self.bit = {e: 1 << i for i, e in enumerate(self.events)}
        self.all = (1 << len(self.events)) - 1
        self.up = dict(self.bit)
        for _ in self.events:
            for x, y in relations:
                self.up[x] |= self.up[y]
        self.below = {y: sum(self.bit[x] for x in self.events if x != y and self.up[x] & self.bit[y]) for y in self.events}

    def mask(self, names):
        return sum(self.bit[e] for e in set(names))

    def cuts(self):
        found = [0]
        for e in sorted(self.events, key=lambda e: size(self.below[e])):
            found += [c | self.bit[e] for c in found if self.below[e] & ~c == 0]
        return found


def histories(cuts, actual, q, basis, z=-1):
    """Costs from an explicit list of histories."""
    q0, b0 = q(actual), basis(actual)
    differences = [((c ^ actual) & z, q(c) == q0, basis(c) == b0) for c in cuts]
    return Result([x for x, same, _ in differences if not same], [x for x, _, same in differences if not same],
                  [x for x, same, kept in differences if same and not kept])


def standard(order, required, rule):
    """A standard instance: all data events precede D and every sign is available. The rule is a function of the cut."""
    r = order.mask(required)
    return histories(order.cuts(), order.all, rule, lambda c: c & r)


def demanding(order, required, asked):
    """The same when the rule asks for a set of events. The least differences are then the upward closures of single events."""
    a = order.mask(asked)
    down = a | sum(order.bit[x] for x in order.events if order.up[x] & ~order.bit[x] & a)
    return Result([order.up[x] for x in asked], [order.up[x] for x in required],
                  [order.up[x] for x in required if not order.bit[x] & down])


def one_of(order, alternatives):
    masks = [order.mask(m) for m in alternatives]
    return lambda c: any(m & ~c == 0 for m in masks)


def names(letter, *span):
    return [f'{letter}{i}' for i in range(*span)]


def triples(limit):
    for b in range(limit + 1):
        for a in range(b + 1):
            for d in range(b - a, b + 1):
                yield a, b, d


def prescribed(limit):
    for a, b, d in triples(limit):
        for e in map(set, subsets(range(a + d - b + 1))):
            if e and (a < b or 0 in e):
                yield a, b, d, e


def start(e):
    j = max(e)
    while j - 1 in e:
        j -= 1
    return j


# --------------------------------------------------------------------------------------------- A.4 and A.5
def a1(k, joined=()):
    """The construction (A1), with u_j < z_(j-1) for every j in joined."""
    relations = []
    for i in range(1, k + 1):
        relations += [(f'x{i}', f'z{i}'), (f'y{i}', f'z{i}'), (f'x{i}', f'a{i}'), (f'y{i}', f'a{i + 1}')]
    relations += [(f'u{j}', f'a{j}') for j in range(1, k + 2)] + [(f'u{j}', f'z{j - 1}') for j in joined]
    first, second = names('x', 1, k + 1) + names('y', 1, k + 1), names('u', 1, k + 2)
    return relations, first, second


def section_a5():
    cuts = {'Dxy': 0, 'xDy': 1, 'yDx': 2, 'xyD': 3}
    r = histories(cuts.values(), 0, lambda c: c == 1, lambda c: c)
    assert r.a == 1 and r.messages == [1] and r.b == 2
    for b in range(1, 5):
        o = Order([(f'x{i}', f'y{i}') for i in range(b)])
        r = demanding(o, o.events, names('x', b))
        assert r.costs == (b, b, b) and r.profile == {j: comb(b, j) for j in range(b + 1)}
    count = 0
    for k in range(1, 4):
        for joined in subsets(range(2, k + 1)):
            relations, first, second = a1(k, joined)
            o = Order(relations)
            r = standard(o, first + second, one_of(o, [first, second]))
            assert r.costs == (k, k + 1, k + 1) and r.messages == [o.mask(names('z', 1, k + 1))]
            assert r.total(r.messages[0]) == k + (k + 1 - len(joined))
            count += 1
    yield f'A.5  (A1) with the added relations of Proposition 7: {count} instances'
    count = 0
    for a, b, d in triples(4):
        m = a + d - b
        for low, high in combinations(range(m + 2), 2):
            high -= 1
            if a == b and low:
                continue
            e, relations, single, asked, required = int(low > 0), [], [], [], []
            single += names('w', b - d) + names('t', b - a - e)
            asked += names('w', b - d)
            relations += [(f'c{i}', f'C{i}') for i in range(high - low)]
            asked += names('c', high - low)
            for i in range(m - high):
                relations += [(f'g{i}', f'G{i}'), (f'h{i}', f'G{i}')]
                asked += [f'g{i}', f'h{i}']
            required = single + list(dict.fromkeys(chain.from_iterable(relations)))
            alternatives = [asked]
            if e:
                more, first, second = a1(low)
                relations += more
                required += first + second
                alternatives = [asked + first, asked + second]
            o = Order(relations, single)
            r = standard(o, required, one_of(o, alternatives))
            assert r.costs == (a, b, d), (a, b, d, low, high, r.costs)
            assert r.profile == {low + j: comb(high - low, j) for j in range(high - low + 1)}
            count += 1
    yield f'     Theorem 5, every admissible (a, b, d, L, U) with b <= 4: {count} instances'


# --------------------------------------------------------------------------------------------- A.6
def confirmed(order, actual, activation, accepts, required, z=None):
    """Costs after confirmed admission. The basis is the activation and the cut on all required events."""
    r = order.mask(required)
    cuts = [c for c in order.cuts() if accepts(c)]
    return histories(cuts, actual, activation, lambda c: c & r, order.all if z is None else order.mask(z))


def section_a6():
    for b in range(1, 6):
        data = names('x', b)
        relations = [('G', 'H'), ('G', 'x0'), ('x1', 'H')] if b > 1 else [('G', 'x0')]
        o = Order(relations, data)
        r = confirmed(o, o.mask(['G', 'x0']), lambda c: c & o.mask(['G', 'H'][:1 + (b > 1)]), lambda c: True, o.events)
        assert r.b == b and b + max(r.E) == min(2 * b, b + 2)
        m = min(2, b - 1)
        g = ['G', 'H'][:m]
        o = Order([('G', 'H')] if m == 2 else [], g + data)
        now, some, both = o.mask(g[:1]), o.mask(data), o.mask(g)
        r = confirmed(o, now, lambda c: c & both, lambda c: c & both == now or bool(c & some), o.events)
        assert r.b == b and r.messages == [both] and r.profile == {m: 1} and b + m == min(2 * b - 1, b + 2)
        o = Order([(f'y{i}', f'x{i}') for i in range(b)], ['G'])
        G, some = o.bit['G'], o.mask(data)
        accepts = lambda c: bool(c & G) or bool(c & some)
        r = confirmed(o, G, lambda c: c & G, accepts, o.events, data + names('y', b))
        assert r.costs == (b, b, b) and r.profile == {j: comb(b, j) for j in range(b + 1)}
        r = confirmed(o, G, lambda c: c & G, accepts, o.events)
        assert r.profile == {1: 1} and r.a == 1 if b > 1 else r.profile == {0: 1, 1: 2}
    yield 'A.6  Theorem 6 and Proposition 8, both examples and the restored sign of G, for b <= 5'


# --------------------------------------------------------------------------------------------- A.7.1 and A.7.2
def shared(a, b, d, e):
    p, m = b - d, a + d - b
    w, y, x = names('w', p), names('y', d), names('x', m)
    return w, y, x, {j: y[:m - j] + x[:j] for j in e}


def with_g(a, b, d, e, keep=None, z_with_g=False):
    """Construction (ii) of Theorem 7; keep limits the number of events in X."""
    w, y, x, v = shared(a, b, d, e)
    x = x[:keep]
    o = Order([('G', s) for s in w + x], ['G'] + y)
    family, G = [o.mask(w + y)] + [o.mask(w + v[j]) for j in e], o.bit['G']
    accepts = lambda c: not c & G or all(c & s for s in family)
    z = o.events if z_with_g else [s for s in o.events if s != 'G']
    return confirmed(o, 0, lambda c: c & G, accepts, o.events, z), o


def section_a7_sets():
    for u in range(1, 5):
        o = Order([('x0', 'y0'), ('y0', 'z0')] + [(f'x{i}', f'z{i}') for i in range(1, u)])
        r = demanding(o, o.events, names('x', u))
        expected = {j: 2 * comb(u, j) - comb(u - 1, j) for j in range(u + 1)}
        assert r.costs == (u, u, u) and r.profile == expected and sum(expected.values()) == 3 * 2 ** (u - 1)
    yield 'A.7.1  Proposition 9′ for U <= 4'
    first = second = 0
    for a, b, d, e in prescribed(4):
        w, y, x, v = shared(a, b, d, e)
        family = [set(y)] + [set(v[j]) for j in e]
        blocking = [set(s) for s in subsets(y + x) if all(f & set(s) for f in family)]
        blocking = [s for s in blocking if not any(t < s for t in blocking)]
        lower = [f'{side}{i}' for i in range(len(blocking)) for side in 'lr']
        o = Order([(f'{side}{i}', s) for i, block in enumerate(blocking) for s in sorted(block) for side in 'lr'], w + y + x)
        r = demanding(o, w + lower + y, w + lower)
        assert r.costs == (a, b, d) and r.profile == {j: 1 for j in sorted(e)}, (a, b, d, e)
        first += 1
        r, _ = with_g(a, b, d, e)
        assert r.costs == (a, b, d) and r.profile == {j: 1 for j in sorted(e)}, (a, b, d, e)
        second += 1
    yield f'A.7.2  Theorem 7 (i) and (ii), every (a, b, d, E) with b <= 4: {first} and {second} instances'


# --------------------------------------------------------------------------------------------- A.7.3 and A.7.4
def path(p, d, m, e):
    """The construction for a < b in the proof of Theorem 7′(i)."""
    u, l = max(e), start(e)
    special = d - m == 1 and 0 not in e
    w, y = names('w', p), names('y', 1, d + 1)
    relations, required = [], w + y
    for i in range(1, l + 1):
        relations += [(f'l{i}', f'x{i}'), (f'r{i}', f'x{i}'), (f'l{i}', f'y{i}'), (f'r{i}', f'y{i + 1}')]
        required += [f'l{i}', f'r{i}']
    for i in range(l + 1, (m if special else u) + 1):
        relations.append((f'x{i}', f'y{i + 1}'))
        required.append(f'x{i}')
    pairs = lambda j: names('l', 1, j + 1) + names('r', 1, j + 1)
    rest = lambda j: names('y', j + 2, m + 2)
    sets = [pairs(l) + names('x', l + 1, u + 1) + rest(u)] + [pairs(j) + rest(j) for j in e if j < l]
    if special:
        sets += [[s for s in y if s != f'y{i + 1}'] + [f'x{i}'] for i in range(u + 1, m + 1)]
    else:
        sets += [[s for s in y if s != t] for t in y]
    return relations, required, [w + s for s in sets]


def section_a7_events():
    count = saved = 0
    for a, b, d, e in prescribed(4):
        m, u, l = a + d - b, max(e), start(e)
        r, o = with_g(a, b, d, e, keep=u)
        assert r.costs == (a, b, d) and r.profile == {j: 1 for j in sorted(e)} and len(o.events) - 1 == b + u
        if a == b:
            continue
        relations, required, sets = path(b - d, d, m, e)
        o = Order(relations, required)
        r = standard(o, required, one_of(o, sets))
        special = b - a == 1 and 0 not in e
        assert r.costs == (a, b, d) and r.E == e and len(o.events) == b + (m if special else u) + 2 * l, (a, b, d, e)
        assert len(o.events) - len(set(required)) == l
        count += 1
        if special and b > d:
            p, more = b - d, m - u
            relations, required, sets = path(0, u + 1, u, e)
            bits = names('v', p - 1) + names('q', more + 1)
            o = Order(relations, required + bits)
            main, forced, parity = one_of(o, sets), o.mask(names('v', p - 1)), o.mask(names('q', more + 1))
            r = standard(o, required + bits, lambda c: main(c) and forced & ~c == 0 and size(parity & ~c) % 2 == 0)
            assert r.costs == (a, b, d) and r.E == e and len(o.events) == b + u + 2 * l
            saved += 1
    yield f'A.7.3  Theorem 7′, every (a, b, d, E) with a < b <= 4: {count} instances, {saved} with the parity rule; (ii) for b <= 4'


def cycle(u, tag='', aux='x'):
    """A cycle with u auxiliary events, u required events y and one required edge event for each side of each y."""
    relations, lower = [], []
    for i in range(u):
        l, r = f'l{tag}{i + 1}', f'r{tag}{i + 1}'
        relations += [(l, f'y{tag}{i + 1}'), (r, f'y{tag}{i + 1}'), (l, f'{aux}{tag}{i + 1}'), (r, f'{aux}{tag}{(i + 1) % u + 1}')]
        lower += [l, r]
    return relations, lower


def three_costs(b, d, u, j):
    """The constructions for nondecreasing verdicts in A.7.5: events, required events and alternatives."""
    r, single = d - u, names('i', b - d)
    if u == 2:
        relations = [(f'x{i}', f'y{i}') for i in range(1, d + 1)]
        first = names('x', 1, 3) + names('y', 3, d + 1)
        return relations, single, [], [first] + [[s for s in names('y', 1, d + 1) if s != f'y{i}'] + [f'x{i}'] for i in range(3, d + 1)]
    if j == 1:
        relations, h = cycle(u)
        y, w, p = names('y', 1, u + 1), names('w', r), names('p', r)
        relations += list(zip(p, w))
        alternatives = [h + w]
        alternatives += [y + [s for s in w if s != f'w{i}'] + [f'p{i}'] for i in range(r)] if r else [y[1:] + ['l1']]
        return relations, single, names('x', 1, u + 1), alternatives
    if j == u - 1:
        l = u - 1
        relations, h = cycle(l)
        for i in range(l + 1, d + 1):
            relations += [(f'l{i}', f'y{i}'), (f'r{i}', f'y{i}')]
            h += [f'l{i}', f'r{i}']
        relations += [(f'l{i}', 'x1') for i in range(l + 1, u + 1)]
        return relations, single, names('x', 1, l + 1), [h]
    if d == u:
        first, h = cycle(j, 'a')
        second, k = cycle(u - j, 'b')
        extra = [] if 2 * j == u else [('e', 'xa1'), ('e', 'yb1')]
        return first + second + extra, single, names('xa', 1, j + 1) + names('xb', 1, u - j + 1), [h + k + ['e'][:len(extra)]]
    relations, h = cycle(u)
    relations += [('p', 'w'), ('p', 'x1'), ('t', 'w'), ('t', f'x{j}')]
    more = []
    for i in range(r - 1):
        relations += [(f'f{i}', f'z{i}'), (f'g{i}', f'z{i}')]
        more += [f'f{i}', f'g{i}']
    return relations, single, names('x', 1, u + 1), [h + more + ['w'], h + more + ['p', 't'] + names('y', j, u + 1)]


def table4(b, d, u, j):
    """(events, messages) of Table 5 for nondecreasing and for arbitrary verdicts."""
    r = d - u
    c = r if d == b else 0
    if u == 2:
        return (b + d, d + 2), (b + 2 + c, 4)
    if j == 1:
        return (b + d + 2 * u, 4 if d == u else r + 2), (b + 3 * u + c, 3 if u < d == b else 4)
    if j == u - 1:
        return (b + 2 * d + u - 1, 3), (b + 3 * u - 1 + c, 3)
    even = 2 * j == u
    if d == u:
        return ((b + 3 * u, 4),) * 2 if even else ((b + 3 * u + 1, 3),) * 2
    return (b + 2 * d + u, 3), (b + 3 * u + (0 if even else 1) + c, 4 if even else 3)


def section_a7_table():
    count = 0
    for b in range(1, 5):
        for d in range(b + 1):
            single = names('i', b - d)
            o = Order([(f'{s}{i}', f'y{i}') for i in range(d) for s in 'lr'], single)
            r = demanding(o, o.events, single + [f'{s}{i}' for i in range(d) for s in 'lr'])
            assert r.costs == (b, b, d) and r.profile == {0: 1} and len(o.events) == b + 2 * d
            count += 1
            for u in range(1, d + 1):
                relations = [(f'x{i}', f'y{i}') for i in range(1, d + 1)]
                o = Order(relations, single)
                y = names('y', 1, d + 1)
                sets = [names('x', 1, u + 1) + y[u:]] + [[s for s in y if s != f'y{i}'] + [f'x{i}'] for i in range(u + 1, d + 1)]
                r = standard(o, o.events, one_of(o, [single + s for s in sets]))
                expected = {i: comb(u, i) for i in range(u + 1)}
                expected[1] = d
                assert r.costs == (b, b, d) and r.profile == expected and len(o.events) == b + d
                count += 1
                for l in range(2, u + 1):
                    relations, h = cycle(l)
                    for i in range(l + 1, d + 1):
                        relations += [(f'l{i}', f'y{i}'), (f'r{i}', f'y{i}')] + ([(f'l{i}', 'x1')] if i <= u else [])
                        h += [f'l{i}', f'r{i}']
                    o = Order(relations, single)
                    r = demanding(o, single + h + names('y', 1, d + 1), single + h)
                    assert r.costs == (b, b, d) and r.E == {0, *range(l, u + 1)} and len(o.events) == b + 2 * d + l
                    count += 1
    yield f'A.7.4  Theorem 7″(a), the three families for b <= 4: {count} instances'
    count = 0
    for b in range(2, 7):
        for u in range(2, b + 1):
            for d in range(u, b + 1):
                for j in range(1, u):
                    monotone, arbitrary = table4(b, d, u, j)
                    relations, single, auxiliary, sets = three_costs(b, d, u, j)
                    o = Order(relations, single)
                    required = [s for s in o.events if s not in auxiliary]
                    r = standard(o, required, one_of(o, [single + s for s in sets]))
                    assert r.costs == (b, b, d) and r.E == {0, j, u}, (b, d, u, j, r.costs, r.profile)
                    assert (len(o.events), len(r.messages)) == monotone and r.profile[0] == r.profile[u] == 1
                    # arbitrary verdicts: a core at a = b = d and a part that adds only events
                    core = u + 1 if j == 1 and 3 <= u < d == b else u
                    relations, _, auxiliary, sets = three_costs(core, core, u, j)
                    o, parity, chains = Order(relations), [], []
                    if d < b:
                        parity, forced = names('q', d - core + 1), names('v', b - d - 1)
                    else:
                        forced, chains = [], [(f'e{i}', f'E{i}') for i in range(d - core)]
                    o = Order(relations + chains, parity + forced)
                    main, q, v = one_of(o, sets), o.mask(parity), o.mask(forced)
                    ends = [(o.bit[x], o.bit[y]) for x, y in chains]
                    rule = lambda c: (main(c) and v & ~c == 0 and size(q & ~c) % 2 == 0
                                      and all(bool(c & x) == bool(c & y) for x, y in ends))
                    r = standard(o, [s for s in o.events if s not in auxiliary], rule)
                    assert r.costs == (b, b, d) and r.E == {0, j, u}, (b, d, u, j, r.costs, r.profile)
                    assert (len(o.events), len(r.messages)) == arbitrary, (b, d, u, j, len(o.events), r.profile, arbitrary)
                    count += 2
    yield f'A.7.5  Theorems 7″(c), 7A and 7B, every row of Table 5 in both classes for b <= 6: {count} instances'
    first, h = cycle(2, 'a')
    second, k = cycle(2, 'b')
    for extra in ([], [('e', 'xa1')]):
        o = Order(first + second + [('e', 'w')] + extra)
        main, e, w = o.mask(h + k), o.bit['e'], o.bit['w']
        r = standard(o, [s for s in o.events if s[0] != 'x'], lambda c: main & ~c == 0 and bool(c & e) == bool(c & w))
        assert r.costs == (5, 5, 5) and len(o.events) == 18 and r.profile == {0: 1, 2: 2, 4: 1}
    yield '       two four-cycles and an equality chain, with and without e < x₁'


# --------------------------------------------------------------------------------------------- A.7.6 and A.7.7
def lemma6(b, d, delta, u, k, families):
    """The converse of Lemma 6. The members of T are 0..b-1, I is 0..k-1 and φ pairs x_i with i for i < u."""
    o = Order([(f'x{i}', f't{i}') for i in range(u)], names('t', b))
    sets = [[f'x{i}' for i in h] + [f't{i}' for i in range(k) if i not in h and i not in out] for out, h in families]
    if delta >= 2:
        sets += [[f't{i}' for i in range(k) if i != j] for j in range(k)]
    main = one_of(o, sets)
    left = names('t', k, b)
    parity, forced = (o.mask(left[:d - k + 1]), o.mask(left[d - k + 1:])) if k < d else (0, o.mask(left))
    r = standard(o, o.events, lambda c: main(c) and forced & ~c == 0 and size(parity & ~c) % 2 == 0)
    messages = {o.mask([f'x{i}' for i in h] + [f't{i}' for i in range(b) if i not in h and i not in out]) for out, h in families}
    return r, messages


def section_a7_counts():
    count = 0
    for a, b, d in triples(5):
        delta = b - a
        for u in range(d - delta + 1) if delta else ():
            top = sum(comb(u, j) * comb(d - j, delta) for j in range(u + 1))
            for monotone in (True, False):
                free = not monotone and delta == 1 and d < b
                k = u + 1 if free else d
                correction = 0 if delta >= 2 or free else d - u - 1
                full = tuple(range(u, u + delta))
                pairs = [(full, h) for h in subsets(range(u))]
                if delta == 1:
                    pairs += [((i,), ()) for i in range(u + 1, k)]
                expected = 2 ** u + correction
                steps = [(k, list(pairs))]
                while k < d:
                    k += 1
                    pairs.append(((k - 1,), ()))
                    steps.append((k, list(pairs)))
                every = [(out, h) for h in subsets(range(u)) for out in combinations([i for i in range(d) if i not in h], delta)]
                for pair in every:
                    if pair not in pairs:
                        pairs.append(pair)
                        steps.append((d, list(pairs)))
                assert len(steps) == top - expected + 1
                chosen = steps if b <= 4 else steps[::max(1, len(steps) - 1)]
                before = set()
                for at, families in chosen:
                    r, messages = lemma6(b, d, delta, u, at, families)
                    assert r.costs == (a, b, d) and set(r.messages) == messages and before <= messages
                    assert r.profile == dict(sorted(Counter(len(h) for _, h in families).items())) and r.E == set(range(u + 1))
                    before = messages
                    count += 1
                r, _ = lemma6(b, d, delta, u, *steps[0])
                assert len(r.messages) == expected and r.profile[0] == 1 + correction
    yield f'A.7.6  Lemma 6 and Theorem 7C: each step from the least to the greatest count for b <= 4, both ends for b = 5: {count} instances'
    count = 0
    for a, b, d, e in prescribed(4):
        r, _ = with_g(a, b, d, e, z_with_g=True)
        assert r.costs == (min(1, a), min(b, d + 1), d)
        low, high = r.b + min(r.E), r.b + max(r.E)
        assert (low, high) == ((d, d) if a == 0 else (d, d + 1) if a == 1 and b == d and 0 in e else (d + 1, d + 1))
        count += 1
    yield f'A.7.7  Proposition 8′ for b <= 4: {count} instances'
    count = 0
    for a, b, d in triples(4):
        m = a + d - b
        if a == b or m == 0:
            continue
        w, y, x = names('w', b - d), names('y', d), names('x', m)
        lower = [(f'{side}{s}{t}', s, t) for s in x for t in y for side in 'lr']
        o = Order([pair for n, s, t in lower for pair in ((n, s), (n, t))], w)
        small = [n for n, _, _ in lower]
        r = demanding(o, w + small + y, w + small)
        for t in range(b - a + 1):
            best = min(r.total(s) for s in covers(r.q, a + t))
            assert best == (a + d if t < b - a else b), (a, b, d, t, best)
            count += 1
    yield f'       Proposition 7′, every (a, b, d) with a < b <= 4 and every t: {count} cases'


# --------------------------------------------------------------------------------------------- A.1 and A.2
class Draw:
    """A small generator, so that the sample is the same in every version of Python."""
    def __init__(self, seed):
        self.x = seed

    def __call__(self, n):
        self.x = (self.x * 6364136223846793005 + 1442695040888963407) % 2 ** 64
        return (self.x >> 33) % n


def section_a1():
    draw, decided = Draw(1), 0
    for _ in range(3000):
        streams = [[f's{i}_{j}' for j in range(1 + draw(3))] for i in range(1 + draw(3))]
        events = [e for s in streams for e in s]
        place = {e: draw(100) for e in events}
        for s in streams:
            for e, v in zip(s, sorted(place[e] for e in s)):
                place[e] = v
        ranked = sorted(events, key=lambda e: (place[e], e))
        local = [pair for s in streams for pair in zip(s, s[1:])]
        cross = [(x, y) for i, x in enumerate(ranked) for y in ranked[i + 1:] if x[:2] != y[:2] and draw(4) == 0]
        o = Order(local + cross, events)
        cuts = o.cuts()
        actual, confirmed_signs = cuts[draw(len(cuts))], draw(1 << len(events))
        left = [c for c in cuts if (c ^ actual) & confirmed_signs == 0]
        before = [e for e in events if any(o.up[e] & o.bit[f] for f in events if o.bit[f] & confirmed_signs & actual)]
        after = [e for e in events if any(o.up[f] & o.bit[e] for f in events if o.bit[f] & confirmed_signs & ~actual)]
        bounds = [(sum(e in before for e in s), len(s) - sum(e in after for e in s)) for s in streams]
        lengths = [[size(c & o.mask(s)) for s in streams] for c in left]
        assert bounds == [(min(x), max(x)) for x in zip(*lengths)]
        assert all([f(b) for b in bounds] in lengths for f in (min, max))
        decided += all(low == high for low, high in bounds)
        family = [draw(1 << 5) for _ in range(1 + draw(4))]
        nu = {0: 0}
        for t in range(1, 1 << 5):
            nu[t] = 1 + min((nu[t & ~f] for f in family if f & t), default=99)
        blocks = [sum(1 << i for i, f in enumerate(family) if f >> x & 1) for x in range(5)]
        for t in range(1 << 5):
            assert (None if nu[t] > 50 else nu[t]) == least(minimal(blocks[x] for x in range(5) if t >> x & 1))
    yield f'A.1–A.2  bounds on prefixes against all histories, and the covering recursion: 3000 samples, {decided} of them decided'


def section_a8():
    # Theorem 8(c): F accepts if every pair has an event before D and some pair has both or the formula holds
    def rule_8c(n, m, table):
        def rule(c):
            p, q, y = c & (1 << n) - 1, c >> n & (1 << n) - 1, c >> 2 * n
            return (p | q) == (1 << n) - 1 and (p & q > 0 or bool(table >> (p | y << n) & 1))
        return rule
    count = 0
    for n, m in ((1, 1), (1, 2), (2, 1)):
        everything = range(1 << 2 * n + m)
        for table in range(1 << (1 << n + m)):
            holds = any(all(table >> (u | v << n) & 1 for v in range(1 << m)) for u in range(1 << n))
            rule = rule_8c(n, m, table)
            r = histories(everything, everything[-1], rule, lambda c: c)
            assert r.a == (n if holds else n + 1)
            accepted = [c for c in everything if c == everything[-1] or not rule(c)]
            assert least(minimal([c ^ everything[-1] for c in accepted if c != everything[-1]])) == r.a
            count += 1
    yield f'A.8.1  Theorem 8(c), every formula with up to three variables, one of each kind at least: {count} formulas'
    draw, count = Draw(8), 0
    for _ in range(3000):
        lengths = [1 + draw(3) for _ in range(1 + draw(3))]
        at = [draw(n + 1) for n in lengths]
        value = [[draw(9) - 4 for _ in range(n + 1)] for n in lengths]
        theta, offsets = draw(9) - 4, [sum(lengths[:i]) for i in range(len(lengths))]
        z = draw(1 << sum(lengths)) if draw(2) else (1 << sum(lengths)) - 1
        code = lambda cut: sum(((1 << n) - 1) << o for n, o in zip(cut, offsets))
        cuts = {code(cut): cut for cut in product(*(range(n + 1) for n in lengths))}
        accepts = lambda c: sum(v[n] for v, n in zip(value, cuts[c])) >= theta
        actual = code(at)
        exact = least(minimal([(c ^ actual) & z for c in cuts if accepts(c) != accepts(actual)]))
        # the dynamic program of the proof
        sign, state = (1 if accepts(actual) else -1), {0: 0}
        for n, o, k, v in zip(lengths, offsets, at, value):
            low = max((i + 1 for i in range(k) if z >> o + i & 1), default=None)
            high = min((i for i in range(k, n) if z >> o + i & 1), default=None)
            choices = {}
            for l, h in product({None, low}, {None, high}):
                worst = min(sign * v[i] for i in range(l or 0, (n if h is None else h) + 1))
                cost = (l is not None) + (h is not None)
                choices[cost] = max(choices.get(cost, worst), worst)
            state = {c: max(state[p] + w for p in state for q, w in choices.items() if p + q == c)
                     for c in {p + q for p in state for q in choices}}
        found = min((c for c, s in state.items() if (s >= theta if sign == 1 else -s < theta)), default=None)
        assert found == exact, (lengths, at, value, theta, z, found, exact)
        count += 1
    yield f'       Theorem 8(d), the dynamic program against all certificates on a sample: {count} instances'
    # Theorem 9(A) and (B)
    edges, count = list(combinations(range(3), 2)), 0
    graphs = [[e for i, e in enumerate(edges) if g >> i & 1] for g in range(8)]
    cover = lambda graph: next(k for k in range(4) if any(all(set(e) & set(s) for e in graph) for s in combinations(range(3), k)))
    for e1, e2 in product(graphs, repeat=2):
        n = 4
        x, y = names('x', n), names('y', n)
        family = [{s, t} for s in x for t in y] + [{f'u{i}' for i in e} | {t} for e in e1 for t in y]
        family += [{f'v{i}' for i in e} | {t} for e in e2 for t in x]
        t1, t2 = cover(e1), cover(e2)
        lower = [f'{side}{i}' for i in range(len(family)) for side in 'lr']
        o = Order([(f'{side}{i}', s) for i, f in enumerate(family) for s in sorted(f) for side in 'lr'], x + y)
        r = demanding(o, lower + x, lower)
        p = Order([], x + y + names('u', 3) + names('v', 3))
        cuts = [0] + [p.mask(f) for f in family] + [p.bit[s] for s in x]
        single = set(cuts[len(family) + 1:]) | {0}
        for r in (r, histories(cuts, 0, lambda c: c in single, lambda c: c)):
            best = r.b + min(r.E)
            assert r.a == n + min(t1, t2) and r.b == n + t1
            assert (r.a == r.b) == (best == r.b) == (best <= 2 * n - 1) == (t1 <= t2)
            assert t1 <= t2 or best == 2 * n + t2
            count += 1
    yield f'A.8.2  Theorem 9(A) and (B), every pair of graphs on three vertices: {count} instances'
    # Theorem 9(C)(i): the array
    count = 0
    for m in (0, 1, 2):
        rows, columns = 2 + m, 2
        cell = lambda i, j: f'c{i}_{j}'
        o = Order([(cell(i, j), t) for i in range(rows) for j in range(columns) for t in (f'R{i}', f'C{j}')])
        cells = [cell(i, j) for i in range(rows) for j in range(columns)]
        row, required = [o.mask([cell(i, j) for j in range(columns)]) for i in range(rows)], o.mask(cells)
        values = {}
        for c in o.cuts():
            values.setdefault((c & required, sum(1 << i for i, x in enumerate(row) if x & ~c == 0)), []).append(o.all ^ c)
        family = {key: minimal(v) for key, v in values.items()}
        basis = minimal(x for (at, _), v in family.items() if at != required for x in v)
        assert least(basis) == 2
        for table in range(1 << (1 << 1 + m)):
            rule = rule_8c(1, m, table)
            holds = any(all(table >> (u | v << 1) & 1 for v in range(1 << m)) for u in range(2))
            assert least(minimal(x for (_, bits), v in family.items() if not rule(bits) for x in v)) == (1 if holds else 2)
            count += 1
    yield f'A.8.3  Theorem 9(C)(i), the array for one existential and up to two universal variables: {count} formulas'
    count = 0
    circuits = [t for t in range(16) if t >> 3 & 1]
    single = lambda t: histories(range(4), 3, lambda c: t >> c & 1, lambda c: c).a
    for f1, f2 in product(circuits, repeat=2):
        c1, c2, inputs = single(f1), single(f2), ['i0', 'i1', 'j0', 'j1']
        for relations, extra, required, branches in (
                ([('x', 'u'), ('y', 'v'), ('x', 'z'), ('y', 'z')], ['t'], 'txyuv', ('t', 'xy')), ([('x', 'u')], ['t'], 'xut', ('x', 't'))):
            o = Order(relations, inputs + extra)
            read = lambda c, s: bool(c & o.bit[s + '0']) + 2 * bool(c & o.bit[s + '1'])
            first, second = (o.mask(s) for s in branches)
            rule = lambda c: (first & ~c == 0 and f1 >> read(c, 'i') & 1 == 1) or (second & ~c == 0 and f2 >> read(c, 'j') & 1 == 1)
            r = standard(o, inputs + list(required), rule)
            assert r.a == 1 + min(c1, c2)
            if len(relations) == 4:
                assert r.b == 7 and (0 in r.E) == (c1 <= c2) and r.E == ({0} if c1 < c2 else {0, 1} if c1 == c2 else {1})
            else:
                assert r.b == r.d == 6 and r.E == ({0, 1} if c1 <= c2 else {0})
            count += 1
    yield f'       Theorems 9(C)(ii)–(iii) and 9′, every pair of circuits with two inputs true at all ones: {count} instances'
    count = 0
    for table in range(16):
        for q in range(3):
            o = Order([('x0', 'y'), ('x1', 'y')], names('z', q))
            value = lambda c: table >> (bool(c & o.bit['x0']) + 2 * bool(c & o.bit['x1'])) & 1
            r = standard(o, ['x0', 'x1', 'y'], lambda c: bool(c & o.bit['y']) or not value(c))
            assert r.b == 1 and r.a == int(table > 0)
            count += 1
    yield f'       equality with a fixed number of auxiliary signs: {count} instances'
    # Proposition 9″ and the bounds of A.1 and A.2 on a sample
    draw, count = Draw(9), 0
    for _ in range(4000):
        n = 2 + draw(5)
        o = Order([(f'e{x}', f'e{y}') for x in range(n) for y in range(x + 1, n) if draw(3) == 0], names('e', n))
        cuts = o.cuts()
        actual, required = cuts[draw(len(cuts))], draw(1 << n)
        z = draw(1 << n) if draw(2) else o.all
        verdict = {c: draw(2) for c in {c & required for c in cuts}}
        basis = minimal([(c ^ actual) & z for c in cuts if (c ^ actual) & required])
        if 0 in basis:
            continue
        r = histories(cuts, actual, lambda c: verdict[c & required], lambda c: c & required, z)
        before = [e for e in o.events if o.bit[e] & required & actual]
        after = [e for e in o.events if o.bit[e] & required & ~actual]
        low = [e for e in before if not any(o.up[e] & o.bit[f] for f in before if f != e)]
        high = [e for e in after if not any(o.up[f] & o.bit[e] for f in after if f != e)]
        sources = [e for e in o.events if o.bit[e] & z]
        covering = [sum(o.bit[s] for s in sources if o.bit[s] & actual and o.up[e] & o.bit[s]) for e in low]
        covering += [sum(o.bit[s] for s in sources if o.bit[s] & ~actual and o.up[s] & o.bit[e]) for e in high]
        assert r.b == least(minimal(covering))
        auxiliary = [o.bit[s] for s in sources if not o.bit[s] & required]
        options = []
        for chosen in subsets(auxiliary):
            c = sum(chosen)
            direct = [e for e, f in zip(low + high, covering) if not f & c]
            if all(o.bit[e] & z for e in direct):
                options.append((c, size(c) + len(direct)))
        assert r.b == min(k for _, k in options)
        inside = sum(auxiliary)
        assert r.b + min(r.E) == min(k for c, k in options if any(s & inside & ~c == 0 for s in r.messages))
        for t in covers(r.basis, r.b):
            assert start(r.E) <= size(inside & ~t) <= len(auxiliary) and min(r.E) <= size(inside & ~t)
        count += 1
    yield f'       Theorem 3(c) and Proposition 9″ on a sample with arbitrary rules, cuts and sources: {count} instances with finite b'
    count = 0
    for table in range(1 << 7):
        table |= 1 << 7
        o = Order([('x0', 'u')], names('x', 1, 3))
        value = lambda c: table >> sum(1 << i for i in range(3) if c & o.bit[f'x{i}']) & 1
        r = standard(o, o.events, value)
        old = histories(range(8), 7, lambda c: table >> c & 1, lambda c: c)
        inside = sum(s & 1 for s in old.messages)
        assert r.b == 3 and r.a == old.a and len(r.messages) == len(old.messages) + inside
        assert r.E == ({0, 1} if inside else {0})
        count += 1
    yield f'A.8.4  membership in a shortest certificate, every circuit with three inputs true at all ones: {count} circuits'


def lines():
    yield 'Constructions of Appendix A, solved from their wording. Each line states what agrees with the proofs.'
    for section in (section_a1, section_a5, section_a6, section_a7_sets, section_a7_events, section_a7_table, section_a7_counts, section_a8):
        yield from section()


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    sys.stdout.reconfigure(encoding='utf8')
    stored = Path(__file__).with_name('appendix.txt')
    if '--check' in sys.argv:
        if '\n'.join(lines()) + '\n' != stored.read_text(encoding='utf8'):
            sys.exit('the table differs from appendix.txt')
        print('appendix.txt reproduced')
    else:
        for line in lines():
            print(line, flush=True)
