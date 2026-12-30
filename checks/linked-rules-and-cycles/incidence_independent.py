"""Check the 17-position incidence case for E = {0, 2, 4, 5, 8}.

Python 3.10+, standard library, no arguments. No experimental input files.
This program checks a finite implication, conditional on the reduction
in the accompanying proof. It does not enumerate arbitrary posets.

There are eight X signs and eight Y signs. Each of the 17 positions is
covered by a nonempty subset of X and a nonempty subset of Y. Each sign
has at least two private positions on its own side. A shortest message
at internal excess j chooses A in X and omits B in Y, |A| = |B| = j.

Two necessary tests for uniqueness at each of the five excesses:
 (i) Every 8-sign vertex cover of the 17 positions supplies a shortest
     message. Even restricting to whole-side choices on the normal
     components must not yield an extra level or a duplicate level.
 (ii) Retain the positions touched by A but not by Y minus B. Each sign
     of A needs at least two private positions among these relative to A.
     Each sign of B needs at least two private positions relative to B.
     In particular each of the latter has a singleton Y support, since
     a retained position has no neighbour outside B.

Only necessary tests are used. A survivor would not prove existence.
Zero survivors rule out all incidence systems satisfying the hypotheses.
"""
from collections import defaultdict
from itertools import product

N = 8
FULL = (1 << N) - 1
BITS = tuple(1 << i for i in range(N))
LEVELS = (2, 4, 5)


def partitions(n, lower=1):
    # A half-length of one is allowed (two parallel edges).
    if n == 0:
        yield ()
    for h in range(lower, n + 1):
        for tail in partitions(n - h, h):
            yield (h,) + tail


def templates():
    """Mark two private positions at every sign, separately on X and Y.

    On each side exactly one position is unmarked. Positions marked on
    both sides have singleton supports and are the normal edges. If the
    unmarked positions coincide, the normal graph is a union of cycles.
    Otherwise it has one X and one Y of degree one, and every other
    degree is two. Hence it is one odd path and a union of cycles.
    Labels can be permuted independently on the two sides.
    """
    for k in range(N + 1):  # k = number of X (also Y) vertices on path
        for sizes in partitions(N - k):
            edges, components = [], []
            if k:
                # y0, x1, y1, ..., x(k-1), y(k-1), x0
                components.append((1 << k) - 1)
                for i in range(k):
                    edges.append((BITS[(i + 1) % k], BITS[i]))
                    if i:
                        edges.append((BITS[i], BITS[i]))
            start = k
            for h in sizes:
                components.append(((1 << h) - 1) << start)
                for i in range(h):
                    edges.append((BITS[start+i], BITS[start+i]))
                    edges.append((BITS[start+(i+1) % h], BITS[start+i]))
                start += h
            assert len(edges) == 2*N - bool(k)
            assert sum(components) == FULL
            yield k, sizes, edges, components


def exceptional(k, sx, sy):
    # The two degree-one endpoints, when present, are x0 and y0.
    if k:
        return ((sx, BITS[0]), (BITS[0], sy))
    return ((sx, sy),)


def orientation_test(k, components):
    """Group exceptional supports only for the whole-component test.

    Whether an exceptional position is covered by a component orientation
    depends only on which components its support meets. After this test,
    all individual supports in the surviving groups are examined.
    """
    groups = defaultdict(list)
    for mask in range(1, FULL + 1):
        groups[tuple(c for c in components if mask & c)].append(mask)
    mixed = [0]
    for c in components:
        mixed += [mask | c for mask in mixed]
    mixed = mixed[1:-1]  # omit the two full-side covers
    for xs, ys in product(groups.values(), repeat=2):
        extra = exceptional(k, xs[0], ys[0])
        seen = set()
        for q in mixed:
            # X side in components q, Y side in all other components.
            if all((u & q) or (v & (FULL ^ q)) for u, v in extra):
                j = q.bit_count()
                if j not in LEVELS or j in seen:
                    break
                seen.add(j)
        else:
            yield from product(xs, ys)


def normal_candidates(edges, k, level):
    """List deficits in private positions after normal edges alone."""
    masks = [s for s in range(1, FULL) if s.bit_count() == level]
    for a, b in product(masks, repeat=2):
        inside = [(x, y) for x, y in edges if (x & a) and (y & b)]
        # At most one private position per exceptional row on each side.
        if len(inside) + 1 + bool(k) < 2 * level:
            continue
        left = [x for x, _ in inside]
        right = [y for _, y in inside]
        dx = tuple(x for x in BITS if a & x for _ in range(2 - left.count(x)))
        dy = tuple(y for y in BITS if b & y for _ in range(2 - right.count(y)))
        # If k>0, at most one deficit away from x0 or y0 can be repaired
        # on the corresponding side. At k=0 at most one total.
        if len(dx) > 1 + bool(k and BITS[0] in dx):
            continue
        if len(dy) > 1 + bool(k and BITS[0] in dy):
            continue
        yield a, b, dx, dy


def fills(candidate, extra):
    """Can the exceptional rows supply all missing private positions?"""
    a, b, dx, dy = candidate
    if not dx and not dy:
        return True
    for u, v in extra:
        chosen = u & a
        if not chosen or v & (FULL ^ b):
            continue
        if chosen in dx:  # dx contains singleton masks only
            i = dx.index(chosen)
            dx = dx[:i] + dx[i+1:]
        if v in dy:
            i = dy.index(v)
            dy = dy[:i] + dy[i+1:]
    return not dx and not dy


def main():
    if not __debug__:
        raise RuntimeError('Run without -O to enable assertions.')
    counts = [0] * (len(LEVELS) + 1)
    nt = 0
    for k, sizes, edges, components in templates():
        nt += 1
        candidates = None
        for sx, sy in orientation_test(k, components):
            counts[0] += 1
            if candidates is None:
                candidates = [list(normal_candidates(edges, k, j)) for j in LEVELS]
            extra = exceptional(k, sx, sy)
            for i, opts in enumerate(candidates, 1):
                if not any(fills(option, extra) for option in opts):
                    break
                counts[i] += 1
            else:
                raise AssertionError(('surviving system', k, sizes, sx, sy))
    print('Normal templates:', nt)
    print('Templates with all supports, before quotienting orientations:', nt * FULL**2)
    print('After whole-component test:', counts[0])
    for j, count in zip(LEVELS, counts[1:]):
        print('After additionally requiring excess', j, ':', count)
    assert nt == 67 and counts[-1] == 0
    print('PASS: no surviving incidence system for {0,2,4,5,8}.')


if __name__ == '__main__':
    main()
