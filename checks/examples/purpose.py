"""What a cheaper audit reveals (§6.2 of the article, companion Proposition 12): purpose-limited shortest messages.

    python checks/examples/purpose.py            prints the table
    python checks/examples/purpose.py --check    compares it with purpose.txt

Python 3.10+, standard library only. Costs and bases follow the definitions of the article. A shortest message S is purpose-
limited if every basis compatible with the value of Q stays possible once S is known. Under H2 its total is a + d, no total is
larger, and a message that leaves fewer bases possible never costs the audit more. The program tests this for every partial
order, actual cut, set of required events and verdict on up to three data events, and on a fixed sample with four events.
"""
import random
import sys
from itertools import combinations, product
from pathlib import Path


def orders(n):
    """all strict partial orders on range(n), as sets of pairs"""
    pairs = [(x, y) for x in range(n) for y in range(n) if x != y]
    for keep in product((0, 1), repeat=len(pairs)):
        r = {p for p, k in zip(pairs, keep) if k}
        if all((y, x) not in r for x, y in r) and all((x, z) in r for x, y in r for w, z in r if w == y):
            yield r


def cuts(n, order):
    """the possible sets of events before the decision: with y also every x < y"""
    return [c for k in range(n + 1) for c in map(frozenset, combinations(range(n), k)) if all(x in c for x, y in order if y in c)]


def costs(n, family, actual, required, verdict):
    """a, b, d and, for each shortest message, its total and the bases it leaves possible"""
    basis = {c: c & required for c in family}
    left = lambda s, among: [c for c in among if (c ^ actual).isdisjoint(s)]
    sets = [frozenset(s) for k in range(n + 1) for s in combinations(range(n), k)]
    same_q = [c for c in family if verdict[basis[c]] == verdict[basis[actual]]]
    fixes_b = lambda s, among: all(basis[c] == basis[actual] for c in left(s, among))
    for_q = [s for s in sets if all(c in same_q for c in left(s, family))]
    for_b = [s for s in sets if fixes_b(s, family)]
    a, b = len(for_q[0]), len(for_b[0])
    d = next(len(s) for s in sets if fixes_b(s, same_q))
    open_q = {basis[c] for c in same_q}
    messages = [(s, min(len(s | t) for t in for_b), {basis[c] for c in left(s, family)}) for s in for_q if len(s) == a]
    return a, b, d, open_q, messages


def test(n, order, actual, required, verdict, family, count):
    a, b, d, open_q, messages = costs(n, family, actual, required, verdict)
    totals = [k for _, k, _ in messages]
    count['cases'] += 1
    count['totals differ'] += len(set(totals)) > 1
    assert max(totals) <= a + d
    for _, k, bases in messages:
        if bases == open_q:
            count['purpose-limited messages'] += 1
            assert k == a + d
            assert len(set(totals)) == 1 or k > min(totals)
    for _, k, bases in messages:
        for _, k2, bases2 in messages:
            assert not bases <= bases2 or k <= k2


def run():
    out = ['The renewed consent: grant x < renewal y, both before the decision, the rule asks for the grant']
    family = cuts(2, {(0, 1)})
    verdict = {c: 0 in c for c in family}
    a, b, d, open_q, messages = costs(2, family, frozenset({0, 1}), frozenset({0, 1}), verdict)
    out.append(f'a = {a}, b = {b}, d = {d}, bases compatible with the decision: {len(open_q)}')
    for s, k, bases in messages:
        out.append(f'  confirm the {"grant" if 0 in s else "renewal"}: total {k}, bases left {len(bases)}'
                   + (', purpose-limited' if bases == open_q else ''))
    for n in (1, 2, 3):
        count = dict.fromkeys(('cases', 'totals differ', 'purpose-limited messages'), 0)
        for order in orders(n):
            family = cuts(n, order)
            for r in product((0, 1), repeat=n):
                required = frozenset(i for i in range(n) if r[i])
                bases = sorted({c & required for c in family}, key=sorted)
                for values in product((False, True), repeat=len(bases)):
                    for actual in family:
                        test(n, order, actual, required, dict(zip(bases, values)), family, count)
        out.append(f'{n} data events, every case: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    draw = random.Random(2026)
    count = dict.fromkeys(('cases', 'totals differ', 'purpose-limited messages'), 0)
    four = [(o, cuts(4, o)) for o in orders(4)]
    for _ in range(20000):
        order, family = draw.choice(four)
        required = frozenset(i for i in range(4) if draw.random() < 0.8)
        verdict = {b: draw.random() < 0.5 for b in sorted({c & required for c in family}, key=sorted)}
        test(4, order, draw.choice(family), required, verdict, family, count)
    out.append('4 data events, sample: ' + ', '.join(f'{k} {v}' for k, v in count.items()))
    out.append('Every purpose-limited shortest message has the total a + d, and no total exceeds it.')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    text = run()
    stored = Path(__file__).with_suffix('.txt')
    if '--check' in sys.argv:
        if stored.read_text(encoding='utf-8') != text:
            sys.exit('purpose.txt differs')
        print('purpose.txt: PASS')
    else:
        print(text, end='')
