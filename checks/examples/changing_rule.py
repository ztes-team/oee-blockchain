"""Lemma 7 of the article: when a changing rule costs no more than a fixed one. Python 3.10+, standard library only.

    python checks/examples/changing_rule.py            prints the table
    python checks/examples/changing_rule.py --check    compares it with changing_rule.txt

An instance has a governance stream, a partial order on data events, one rule and one set of required data events for each
activation, some positions that are already known, and a set Z of available signs that contains every governance event.
All linear extensions are realizable (H2). The program computes the costs a, b, d and the excess of every shortest message
twice: in the full instance, and with the actual rule fixed and the governance stream removed. Lemma 7 states that a and b
differ by the number of governance events next to the decision whose positions are not known, and that d and the list of
excesses agree, provided that no known relation connects a governance event with a data event.
"""
import sys
from itertools import product
from pathlib import Path


def cuts_of(n, order):
    return [m for m in range(1 << n) if all(not m >> y & 1 or m >> x & 1 for x, y in order)]


def costs(cuts, actual, q, basis, z):
    """(a, b, d, sorted excesses of all shortest messages), or None if Z does not establish the basis."""
    size = int.bit_count
    sets = [s for s in range(z + 1) if s & ~z == 0]
    bad = lambda goal, family: {c ^ actual for c in family if goal[c] != goal[actual]}
    certificates = lambda differences: [s for s in sets if all(s & x for x in differences)]
    for_b = certificates(bad(basis, cuts))
    if not for_b:
        return None
    for_q = certificates(bad(q, cuts))
    given_q = certificates(bad(basis, [c for c in cuts if q[c] == q[actual]]))
    a, b, d = (min(map(size, x)) for x in (for_q, for_b, given_q))
    return a, b, d, sorted(min(size(s | t) for t in for_b) - b for s in for_q if size(s) == a)


def compare(n, s, order, cross, required, rules, known, z, actual):
    """The costs of the full instance and those predicted from the instance with the actual rule fixed."""
    data, governance = (1 << n) - 1, [(n + i, n + i + 1) for i in range(s - 1)]
    cuts = [c for c in cuts_of(n + s, order + governance + cross) if (c ^ actual) & known == 0]
    g = {c: (c >> n).bit_count() for c in cuts}
    basis = {c: (g[c], c & required[g[c]]) for c in cuts}
    q = {c: (g[c], rules[g[c]] >> (c & required[g[c]]) & 1) for c in cuts}
    full = costs(cuts, actual, q, basis, z | ((1 << s) - 1) << n)
    now, seen = g[actual], set(g.values())
    gamma = (min(seen) < now) + (max(seen) > now)
    left = [c for c in cuts_of(n, order) if (c ^ actual) & known & data == 0]
    fixed = costs(left, actual & data, {c: rules[now] >> (c & required[now]) & 1 for c in left},
                  {c: c & required[now] for c in left}, z & data)
    return full, fixed and (fixed[0] + gamma, fixed[1] + gamma, fixed[2], fixed[3])


class Draw:
    """A small generator, so that the sample is the same in every version of Python."""
    def __init__(self, seed):
        self.x = seed

    def __call__(self, n):
        self.x = (self.x * 6364136223846793005 + 1442695040888963407) % 2 ** 64
        return (self.x >> 33) % n


def sample(seed, number, related):
    """Counts (instances, with finite b, that agree) in a sample with up to four data and three governance events."""
    draw, finite, agree = Draw(seed), 0, 0
    for _ in range(number):
        n, s = 1 + draw(4), 1 + draw(3)
        order = [(x, y) for x in range(n) for y in range(x + 1, n) if draw(3) == 0]
        cross = [e if draw(2) else e[::-1] for e in product(range(n), range(n, n + s)) if draw(4) == 0] if related else []
        governance = [(n + i, n + i + 1) for i in range(s - 1)]
        cuts = cuts_of(n + s, order + governance + cross)
        actual = cuts[draw(len(cuts))]
        known = sum(1 << e for e in range(n + s) if draw(5) == 0)
        z = (1 << n) - 1 if draw(2) else draw(1 << n)
        required = [draw(1 << n) for _ in range(s + 1)]
        rules = [sum(draw(2) << c for c in range(1 << n)) for _ in range(s + 1)]
        full, predicted = compare(n, s, order, cross, required, rules, known, z, actual)
        if full is not None:
            finite += 1
            agree += full == predicted
    return number, finite, agree


def lines():
    yield 'One rule change and up to two data events: every order, rule, requirement, actual cut and set of data signs'
    total = finite = 0
    for n in (1, 2):
        for order in ([], [(0, 1)]) if n == 2 else ([],):
            cells = list(product(range(1 << n), range(1 << (1 << n))))
            for (r0, f0), (r1, f1) in product(cells, repeat=2):
                for actual in cuts_of(n + 1, order):
                    for z in range(1 << n):
                        full, predicted = compare(n, 1, order, [], [r0, r1], [f0, f1], 0, z, actual)
                        total += 1; finite += full is not None
                        assert full == predicted, (n, order, r0, f0, r1, f1, actual, z, full, predicted)
    yield f'  {total} instances, {finite} with finite b: all agree with Lemma 7'
    yield 'Sample with up to four data and three governance events, some positions known'
    for name, related in (('no relation between governance and data events', False), ('random relations between them', True)):
        number, finite, agree = sample(2026, 6000, related)
        assert related or finite == agree
        yield f'  {name}: {finite} of {number} instances with finite b, {agree} agree'
    full, predicted = compare(1, 1, [], [(1, 0)], [0, 1], [0, 2], 0, 1, 3)
    assert (full, predicted) == ((1, 1, 0, [0]), (2, 2, 0, [0]))
    yield 'The hypothesis is needed. For G < x < D the sign of x settles both events:'
    yield f'  (a, b, d) = {full[:3]}, whereas the lemma would give {predicted[:3]}'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    text = '\n'.join(lines()) + '\n'
    stored = Path(__file__).with_name('changing_rule.txt')
    if '--check' in sys.argv:
        if text != stored.read_text(encoding='utf8'):
            sys.exit('the table differs from changing_rule.txt')
        print('changing_rule.txt reproduced')
    else:
        sys.stdout.reconfigure(encoding='utf8')
        print(text, end='')
