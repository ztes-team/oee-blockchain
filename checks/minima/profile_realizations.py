"""Realize complete families of shortest messages on eight small orders.

The construction uses the converse of the omitted-boundary representation.
Verification uses only legal cuts and truth tables. For every set of signs
we examine all supersets that certify the audit, without using its formula
in terms of the boundary. Requires Python >= 3.10 and enabled assertions.
"""
from collections import Counter
from itertools import combinations, product
import json

from criterion import test_profile


def subsets(mask):
    s = mask
    while True:
        yield s
        if not s:
            return
        s = (s - 1) & mask


def ideals(mask):
    """Include the empty family and keep exactly the downward-closed ones."""
    sets = list(subsets(mask))
    for chosen in range(1 << len(sets)):
        family = {s for i, s in enumerate(sets) if (chosen >> i) & 1}
        if all(t in family for s in family for t in subsets(s)):
            yield family


def check_domain(b, d, u, k, delta):
    """The upper signs come first. The low u of them have lower partners."""
    n = b + u
    a = b - delta
    boundary = (1 << b) - 1
    full = (1 << n) - 1
    core = (1 << k) - 1
    paired = (1 << u) - 1
    lower = paired << b
    all_sets = range(1 << n)
    cuts = [s for s in all_sets if (s & paired) & ~(s >> b) == 0]
    assert cuts[-1] == full
    actual = 1 << (len(cuts) - 1)
    # Bit i is on if legal cut i agrees with the full cut on S.
    agree = [sum(1 << i for i, c in enumerate(cuts) if c & s == s)
             for s in all_sets]
    audit = [s for s in all_sets if agree[s] == actual]
    assert min(s.bit_count() for s in audit) == b
    extension = [min(t.bit_count() for t in audit if t & s == s)
                 for s in all_sets]

    # Build the rule with bitwise operations on whole truth tables.
    fixed = 0
    if delta > 1:
        for i in range(k):
            fixed |= agree[core ^ (1 << i)]
    if k < d:
        assert d < b
        parity = (1 << (d + 1)) - (1 << k)
        mandatory = boundary ^ ((1 << (d + 1)) - 1)
        other = sum(1 << i for i, c in enumerate(cuts)
                    if c & mandatory == mandatory and
                    ((full ^ c) & parity).bit_count() % 2 == 0)
    else:
        other = agree[boundary ^ core]

    options = []
    for indices in combinations(range(k), delta):
        omitted = sum(1 << i for i in indices)
        available = paired & ~omitted
        block = []
        for family in ideals(available):
            if not family and available == paired and delta == 1:
                continue
            terms = [(h << b) | (core & ~(h | omitted)) for h in family]
            table = 0
            for s in terms:
                table |= agree[s]
            block.append((table, [s | (boundary ^ core) for s in terms]))
        options.append(block)

    profiles = Counter()
    for selection in product(*options):
        expected = {s for table, messages in selection for s in messages}
        if not any(s & lower == lower for s in expected):
            continue
        accepted = fixed
        for table, messages in selection:
            accepted |= table
        accepted &= other
        assert accepted & actual
        # Direct verification. The rule is evaluated at every legal cut.
        assert sum((accepted & agree[full ^ (1 << i)]).bit_count() == 2
                   for i in range(b)) == k
        good = [s for s in all_sets if not agree[s] & ~accepted]
        assert min(s.bit_count() for s in good) == a
        assert min(s.bit_count() for s in all_sets
                   if agree[s] & accepted == actual) == d
        shortest = {s for s in good if s.bit_count() == a}
        assert shortest == expected
        counts = Counter(extension[s] - b for s in shortest)
        assert set(counts) == set(range(u + 1))
        p = tuple(counts[j] for j in range(u + 1))
        assert test_profile(a, b, d, u, p, 'mon' if k == d else 'any')
        profiles[p] += 1
    return dict(a=a, b=b, d=d, U=u, k=k, families=sum(profiles.values()),
                profiles=len(profiles))


def main():
    domains = [(4, 4, 2, 4, 1), (3, 3, 2, 3, 1), (6, 5, 3, 4, 1),
               (5, 5, 3, 5, 1), (6, 5, 2, 4, 2), (6, 5, 1, 3, 2),
               (5, 4, 0, 1, 1), (5, 4, 0, 4, 2)]
    rows = [check_domain(*case) for case in domains]
    print(json.dumps(dict(total_families=sum(r['families'] for r in rows),
                          domains=rows), indent=2))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Run with assertions enabled")
    main()
