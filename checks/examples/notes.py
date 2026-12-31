"""The examples of elaborations/proof-notes.md, recomputed. Python 3.10+, standard library only.

    python checks/examples/notes.py            prints the table
    python checks/examples/notes.py --check    compares it with notes.txt

An instance is a list of realizable cuts with the verdict (and activation) of each. A set of available signs
establishes a goal when it separates the actual cut from every cut with another value of the goal, so certificates
are hitting sets of these differences. Minimum hitting sets are enumerated by branching.
"""
import sys
from itertools import combinations, product
from pathlib import Path

size = int.bit_count


def ideals(events, order):
    """All down-closed sets, as bit masks in the order of `events`."""
    bit = {e: 1 << i for i, e in enumerate(events)}
    below = [0] * len(events)
    for x, y in order:
        below[events.index(y)] |= bit[x]
    changed = True
    while changed:                                            # transitive closure
        changed = False
        for i in range(len(events)):
            new = below[i]
            for j in range(len(events)):
                if below[i] >> j & 1:
                    new |= below[j]
            changed |= new != below[i]
            below[i] = new
    cuts = {0}
    todo = [0]
    while todo:
        c = todo.pop()
        for i in range(len(events)):
            if not c >> i & 1 and below[i] & ~c == 0 and c | 1 << i not in cuts:
                cuts.add(c | 1 << i)
                todo.append(c | 1 << i)
    return sorted(cuts)


def minimal(sets):
    out = []
    for s in sorted(set(sets), key=size):
        if not any(m & s == m for m in out):
            out.append(s)
    return out


def hitting(sets, given=0):
    """Least number of further elements that hit every set not hit by `given`, and all ways to do it."""
    sets = minimal(s for s in sets if not s & given)
    if any(s == 0 for s in sets):
        return None, set()

    def search(open_, k, chosen, banned):
        if not open_:
            yield chosen
            return
        if k == 0:
            return
        s = min(open_, key=lambda t: size(t & ~banned))
        free = s & ~banned
        while free:
            e = free & -free
            free ^= e
            yield from search([t for t in open_ if not t & e], k - 1, chosen | e, banned)
            banned |= e
    for k in range(len(sets) + 1):
        found = set(search(sets, k, 0, 0))
        if found:
            return k, found
    raise AssertionError


def costs(events, cuts, required, actual, verdict, sources=None, given=None):
    """(a, b, d), {total cost: number of shortest messages}, the shortest messages."""
    mask = lambda names: sum(1 << events.index(e) for e in names)
    h, need, z = mask(actual), mask(required), mask(events if sources is None else sources)
    assert h in cuts
    q = {c: verdict(frozenset(e for i, e in enumerate(events) if c >> i & 1)) for c in cuts}
    if given is not None:                                     # an independent confirmation keeps only these cuts
        cuts = [c for c in cuts if given(q[c])]
    basis = lambda c: (q[c], c & need)
    not_q = [(c ^ h) & z for c in cuts if q[c] != q[h]]
    not_b = [(c ^ h) & z for c in cuts if basis(c) != basis(h)]
    a, messages = hitting(not_q)
    b, _ = hitting(not_b)
    d, _ = hitting([(c ^ h) & z for c in cuts if q[c] == q[h] and basis(c) != basis(h)])
    totals = {s: a + hitting(not_b, s)[0] for s in messages}
    names = lambda s: ' '.join(e for i, e in enumerate(events) if s >> i & 1) or '-'
    return (a, b, d), dict(sorted((k, list(totals.values()).count(k)) for k in set(totals.values()))), \
        {names(s): k for s, k in totals.items()}


def linear(a, b, d, E):
    """The construction of linear size for Theorem 7(i): two lower events per condition."""
    m, p = a + d - b, b - d
    X, Y, W = [f'x{i}' for i in range(1, m + 1)], [f'y{i}' for i in range(1, d + 1)], [f'w{i}' for i in range(p)]
    x, y = (lambda i: f'x{i}'), (lambda i: f'y{i}')
    conditions = [{x(i), y(i)} for i in range(1, m + 1)] + [{x(i), y(i + 1)} for i in range(1, m)]
    conditions += [{x(i + 1), y(i)} for i in range(1, m) if i not in E]
    conditions += ([] if m in E else [{y(m)}]) + ([] if 0 in E else [{x(1), y(m + 1)}])
    low = [(f'{s}{k}', c) for k, c in enumerate(conditions) for s in 'lr']
    events = W + Y + X + [e for e, _ in low]
    order = [(e, t) for e, c in low for t in c]
    must = frozenset(W + [e for e, _ in low])
    return events, order, W + Y + [e for e, _ in low], lambda c: must <= c


def lines():
    n = 0
    for b in range(1, 6):
        for d in range(1, b + 1):
            for a in range(b - d, b + 1):
                m = a + d - b
                if m < 1:
                    continue
                for k in range(1, m + 2):
                    for E in combinations(range(m + 1), k):
                        if a == b and 0 not in E or b + m + 2 * (3 * m - len(E)) > 17:
                            continue
                        events, order, required, rule = linear(a, b, d, E)
                        r = costs(events, ideals(events, order), required, events, rule)
                        assert len(events) == b + m + 2 * (3 * m - len(E)), (a, b, d, E)
                        assert r[:2] == ((a, b, d), {b + j: 1 for j in E}), (a, b, d, E, r)
                        n += 1
    yield f'1. Linear construction for Theorem 7(i): {n} choices of (a, b, d, E) with at most 17 events, one message per cost'

    ev = ['x', 'u', 'y']
    cuts, no = [0, 0b101, 0b110], lambda c: 0                 # {}, {x, y}, {u, y}
    yield f'2. An added source: b = {costs(ev, cuts, "xu", "", no, "xu")[0][1]} with x and u, b = {costs(ev, cuts, "xu", "", no)[0][1]} when y is available'

    count = 0
    for r in range(8):
        for rel in combinations([(i, j) for i in range(3) for j in range(3) if i != j], r):
            closed = set(rel)
            if any((j, i) in closed for i, j in closed) or any((i, l) not in closed for i, j in closed for k, l in closed if j == k):
                continue
            all_ = ideals([0, 1, 2], rel)
            near = {c: [c ^ 1 << i for i in range(3) if c ^ 1 << i in all_] for c in all_}
            for bits in range(1, 1 << len(all_)):
                fam = {c for i, c in enumerate(all_) if bits >> i & 1}
                assert (all(set(near[c]) <= fam for c in fam)) == (len(fam) == len(all_))
                count += 1
    yield f'3. Local witnesses for every order: {count} families of cuts on 3 events, the condition holds only for the full family'

    k = 2
    ev = [f'{s}{i}' for s in 'xyz' for i in (1, 2)] + [f'{s}{j}' for s in 'ua' for j in (1, 2, 3)]
    base = [(f'x{i}', f'z{i}') for i in (1, 2)] + [(f'y{i}', f'z{i}') for i in (1, 2)] + [(f'x{i}', f'a{i}') for i in (1, 2)] \
        + [(f'y{i}', f'a{i + 1}') for i in (1, 2)] + [(f'u{j}', f'a{j}') for j in (1, 2, 3)]
    rule = lambda c: {'x1', 'x2', 'y1', 'y2'} <= c or {'u1', 'u2', 'u3'} <= c
    req = [e for e in ev if e[0] in 'xyu']
    for more, text in (([], 'without'), ([('u2', 'z1')], 'with')):
        r = costs(ev, ideals(ev, base + more), req, ev, rule)
        yield f'4. Proposition 7, k = 2, {text} u2 < z1: (a, b, d) = {r[0]}, total {r[2]}'

    # one group each of types 1, 2, 4 and 5 (L = 1) of Theorem 5
    ev = ['w', 'x', 'y', 't', 'p', 'q', 'u1', 'u2', 'z', 'a1', 'a2']
    order = [('x', 'y'), ('p', 'z'), ('q', 'z'), ('p', 'a1'), ('q', 'a2'), ('u1', 'a1'), ('u2', 'a2')]
    r = costs(ev, ideals(ev, order), ['w', 'x', 'y', 't', 'p', 'q', 'u1', 'u2'], ev,
              lambda c: {'w', 'x'} <= c and ({'p', 'q'} <= c or {'u1', 'u2'} <= c))
    yield f'5. Theorem 5, (3, 5, 4) with (L, U) = (1, 2): (a, b, d) = {r[0]}, totals {r[1]}'

    X, Y = [f'x{i}' for i in range(1, 6)], [f'y{i}' for i in range(1, 7)]
    ev = X + Y
    r = costs(ev, ideals(ev, list(zip(X, Y))), ev, ev, lambda c: set(X) <= c)
    yield f'6. Five chains and one event: (a, b, d) = {r[0]}, totals {r[1]}'
    full = (1 << 11) - 1
    cuts = [full] + [full ^ 1 << 5 + j for j in range(6)] + [full ^ 1 << i ^ 1 << 5 + j for i in range(5) for j in range(6)]
    r = costs(ev, cuts, ev, ev, lambda c: set(X) <= c)
    yield f'   the same events without H2: (a, b, d) = {r[0]}, totals {r[1]}'

    ev, order = ['e', 'w'], [('e', 'w')]
    for s in 'pq':
        ev += [f'{s}{v}' for v in ('x1', 'x2', 'y1', 'y2')] + [f'{s}{i}{j}' for i in (1, 2) for j in (1, 2)]
        order += [(f'{s}{i}{j}', f'{s}x{i}') for i in (1, 2) for j in (1, 2)] + [(f'{s}{i}{j}', f'{s}y{j}') for i in (1, 2) for j in (1, 2)]
    edges = {f'{s}{i}{j}' for s in 'pq' for i in (1, 2) for j in (1, 2)}
    req = [e for e in ev if e[1:] not in ('x1', 'x2')]
    for more, text in (([], 'separate components'), ([('e', 'px1')], 'with e < x1')):
        r = costs(ev, ideals(ev, order + more), req, ev, lambda c: edges <= c and ('e' in c) == ('w' in c))
        yield f'7. Two four-cycles and an equality chain, {text}: {len(ev)} events, (a, b, d) = {r[0]}, totals {r[1]}'

    # construction (ii): W = {w1, w2}, Y = {y1, y2}, X = {x}, E = {1}; the actual order puts D first
    data = ['w1', 'w2', 'y1', 'y2', 'x']
    ev = ['G'] + data
    order = [('G', e) for e in ('w1', 'w2', 'x')]
    def after(c):
        g = 'G' in c
        return g, not g or all(set(c) & s for s in ({'w1', 'w2', 'y1', 'y2'}, {'w1', 'w2', 'x'}))
    for src, text in ((data, 'without G'), (ev, 'with G')):
        r = costs(ev, ideals(ev, order), ['G'] + data, [], after, src, given=lambda q: q[1])
        yield f'8. Construction (ii) for (3, 4, 2) and E = {{1}}, {text}: (a, b, d) = {r[0]}, total {r[2]}'

    for name, phi in (('satisfiable', lambda c: 'x1' in c and 'x2' not in c), ('unsatisfiable', lambda c: False)):
        for q0 in (0, 1, 2):
            aux = [f'z{i}' for i in range(q0)]
            ev = ['x1', 'x2', 'y'] + aux
            order = [('x1', 'y'), ('x2', 'y')] + [('y', s) for s in aux]
            r = costs(ev, ideals(ev, order), ['x1', 'x2', 'y'], ev, lambda c: 'y' in c or not phi(c))
            assert r[0][:2] == ((1, 1) if name == 'satisfiable' else (0, 1))
    yield '9. Theorem 9(C)(i) with 0, 1 and 2 auxiliary events above y: a = b = 1 exactly for the satisfiable formula'

    count = varied = 0
    for free in (1, 2):
        ev = ['x', 'u'] + [f'v{i}' for i in range(free)]
        legal, every = ideals(ev, [('x', 'u')]), list(range(1 << len(ev)))
        names = lambda c: frozenset(e for i, e in enumerate(ev) if c >> i & 1)
        for values in product((0, 1), repeat=len(legal) - 1):
            F = dict(zip(map(names, legal), values + (1,)))
            G = lambda c: int('u' in c and 'x' not in c) or F[c]
            r, g = costs(ev, legal, ev, ev, F.get), costs(ev, every, ev, ev, G)
            assert set(r[2]) == set(g[2]) and (len(r[1]) == 2) == any('x' in s.split() for s in g[2])
            count, varied = count + 1, varied + (len(r[1]) == 2)
    yield f'10. Converse encoding for Theorem 9′: {count} verdicts on x < u and one or two further events, cost variation in {varied}'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    text = '\n'.join(lines()) + '\n'
    stored = Path(__file__).with_name('notes.txt')
    if '--check' in sys.argv:
        if text != stored.read_text(encoding='utf8'):
            sys.exit('the table differs from notes.txt')
        print('notes.txt reproduced')
    else:
        sys.stdout.reconfigure(encoding='utf8')
        print(text, end='')
