"""Small examples of the article, recomputed by complete enumeration. Python 3.10+, standard library only.

    python checks/examples/article.py            prints the table
    python checks/examples/article.py --check    compares it with article.txt

Every linear extension is realizable and every comparison is available (H2, Z = V). A cut is a down-closed set of
events. The sign of an event is its actual side of D. A set of signs establishes a goal when every cut that agrees
with these signs gives the goal its actual value.
"""
import sys
from pathlib import Path


def example(events, order, required, actual, rule):
    """(a, b, d), {excess: number of shortest messages}, the shortest messages for Q with their total costs."""
    bit = {e: 1 << i for i, e in enumerate(events)}
    below = {e: sum(bit[x] for x, y in order if y == e) for e in events}
    cuts = [c for c in range(1 << len(events)) if all(not c & bit[e] or below[e] & ~c == 0 for e in events)]
    h, need = sum(bit[e] for e in actual), sum(bit[e] for e in required)
    assert h in cuts
    q = {c: rule({e for e in events if c & bit[e]}) for c in cuts}

    def certificates(goal, family):
        bad = {c ^ h for c in family if goal(c) != goal(h)}
        bad = [x for x in bad if not any(y != x and y & x == y for y in bad)]
        return [s for s in range(1 << len(events)) if all(s & x for x in bad)]
    size = int.bit_count
    basis = lambda c: (q[c], c & need)
    for_q, for_b = certificates(q.get, cuts), certificates(basis, cuts)
    a, b = min(map(size, for_q)), min(map(size, for_b))
    d = min(map(size, certificates(basis, [c for c in cuts if q[c] == q[h]])))
    messages = {}
    for s in for_q:
        if size(s) == a:
            messages[' '.join(e for e in events if bit[e] & s) or '-'] = min(size(s | t) for t in for_b)
    counts = {}
    for k in messages.values():
        counts[k - b] = counts.get(k - b, 0) + 1
    return (a, b, d), dict(sorted(counts.items())), messages


def payment(cut):
    """Rule d1 before G, d2 between G and H, d3 after H; under d2 the consent must be in force."""
    g = 'd3' if 'H' in cut else 'd2' if 'G' in cut else 'd1'
    return g, {'d1': True, 'd2': 'A' in cut and 'Ā' not in cut, 'd3': False}[g]


def chain(*names):
    return list(zip(names, names[1:]))


def lines():
    def show(title, result):
        costs, counts, messages = result
        yield f'{title}\n  (a, b, d) = {costs}; excess: messages = {counts}'
        if len(messages) <= 8:
            yield '  ' + '; '.join(f'{{{m}}} total {k}' for m, k in sorted(messages.items()))
    yield from show('§§5.1 and 6.1, consent and rule change, G A D H Ā',
                    example('GHAĀ', chain('G', 'H') + chain('A', 'Ā'), 'GHAĀ', 'GA', payment))
    ev = ['G', 'H', 'A', 'A′', 'Ā']
    yield from show('§6.1, renewed consent, G A A′ D H Ā',
                    example(ev, chain('G', 'H') + chain('A', 'A′', 'Ā'), ev, ['G', 'A', 'A′'], payment))
    for k in range(4):
        yield from show(f'§4.3, chain x < y < z with verdicts 0, 1, 1, 0, prefix of length {k}',
                        example('xyz', chain('x', 'y', 'z'), 'xyz', 'xyz'[:k], lambda c: len(c) in (1, 2)))
    ev = ['x', 'y', 'u', 'v', 'z', 'e₁', 'e₂']
    order = [('x', 'z'), ('y', 'z'), ('x', 'e₁'), ('u', 'e₁'), ('y', 'e₂'), ('v', 'e₂')]
    yield from show('§6.1, auxiliary sources', example(ev, order, 'xyuv', ev, lambda c: {'x', 'y'} <= c))
    ev = ['g1', 'r1', 'g2', 'r2', 'g3', 'r3', 'n']
    yield from show('§7.3, three grants g, their renewals r and a notice n',
                    example(ev, [(f'g{i}', f'r{i}') for i in (1, 2, 3)], ev, ev, lambda c: {'g1', 'g2', 'g3'} <= c))
    ev = ['l', 'r', 'y1', 'y2', 'x']
    yield from show('A.7.3, five events with E = {1}',
                    example(ev, [('l', 'x'), ('r', 'x'), ('l', 'y1'), ('r', 'y2')], ev[:4], ev, lambda c: {'l', 'r'} <= c))
    yield '§7.5, E = {0} at a = b: events and messages of the constructions'
    for b in range(1, 5):
        for d in range(b + 1):
            w = [f'w{i}' for i in range(b - d)]
            # nondecreasing verdict: two required events below each of d required events
            if b + 2 * d <= 9:
                low, top = [f'{s}{i}' for i in range(d) for s in 'lr'], [f'y{i}' for i in range(d)]
                r = example(w + low + top, [(f'{s}{i}', f'y{i}') for i in range(d) for s in 'lr'], w + low + top,
                            w + low + top, lambda c: set(w + low) <= c)
                assert r[:2] == ((b, b, d), {0: 1}), (b, d, r)
                yield f'  b = {b}, d = {d}: nondecreasing N = {len(w + low + top)}, one message'
            # arbitrary verdict: a parity condition for d < b, equality on d chains for d = b
            if d < b:
                p, w1 = [f'p{i}' for i in range(d + 1)], w[1:]
                r = example(w1 + p, [], w1 + p, w1 + p, lambda c: set(w1) <= c and (len(p) - len(c & set(p))) % 2 == 0)
                n = len(w1 + p)
            else:
                e, t = [f'e{i}' for i in range(d)], [f't{i}' for i in range(d)]
                r = example(e + t, list(zip(e, t)), e + t, e + t, lambda c: all((x in c) == (y in c) for x, y in zip(e, t)))
                n = len(e + t)
            assert r[:2] == ((b, b, d), {0: 1}), (b, d, r)
            yield f'  b = {b}, d = {d}: arbitrary     N = {n}, one message'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    text = '\n'.join(lines()) + '\n'
    stored = Path(__file__).with_name('article.txt')
    if '--check' in sys.argv:
        if text != stored.read_text(encoding='utf8'):
            sys.exit('the table differs from article.txt')
        print('article.txt reproduced')
    else:
        sys.stdout.reconfigure(encoding='utf8')
        print(text, end='')
