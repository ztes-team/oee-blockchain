"""Check sharpness for full intervals with a < b by minimal transversals.

Run with Python 3.10+ and the standard library
    python verify_interval_transversals.py
    python verify_interval_transversals.py --max-b 10 --csv interval_cases.csv

The two verdict classes count separately, even when witnesses coincide.
This verifies constructions, not universal lower bounds.
"""

import argparse
import csv
import json
from collections import Counter
from math import comb
from pathlib import Path


def minimal(sets):
    """Retain inclusion-minimal sets. A set is an integer mask."""
    result = []
    for candidate in sorted(set(sets), key=lambda s: (s.bit_count(), s)):
        if not any((t & candidate) == t for t in result):
            result.append(candidate)
    return result


def transversals(edges):
    """All inclusion-minimal hitting sets by adding one edge at a time."""
    family = [0]
    for edge in minimal(edges):
        if not edge:
            raise ValueError("An empty edge cannot be hit")
        extended = []
        for t in family:
            if t & edge:
                extended.append(t)
                continue
            remaining = edge
            while remaining:
                bit = remaining & -remaining
                extended.append(t | bit)
                remaining ^= bit
        family = minimal(extended)
    return family


def verify(a, b, d, u, model):
    delta, m, p = b - a, a + d - b, b - d
    parity = model == "any" and delta == 1 and d < b
    k = d - u if parity else 0
    ny = u + 1 if parity else d
    nw = p - 1 if parity else p
    n = u + ny + k + nw
    if n != b + u or nw < 0 or (parity and k < 1):
        raise ValueError("Invalid component sizes")

    # The first u bits are x, followed by y, parity bits and fixed ones W.
    x = (1 << u) - 1
    y = [1 << (u + i) for i in range(ny)]
    even = ((1 << k) - 1) << (u + ny)
    w = ((1 << nw) - 1) << (u + ny + k)
    main = x | sum(bit for i, bit in enumerate(y, 1) if u + 2 <= i <= m + 1)
    alternatives = [main]
    if not parity:
        for i, bit in enumerate(y, 1):
            if delta >= 2 or i > u + 1:
                alternatives.append(sum(y) ^ bit)

    # Actual cut has no omissions. A change of any bit changes B.
    # If x_i is omitted, y_i must be omitted since x_i < y_i.
    accepted, rejected = [], []
    for omitted in range(1, 1 << n):
        if (omitted & x) & ~(omitted >> u):
            continue
        ok = (not (omitted & w)
              and (omitted & even).bit_count() % 2 == 0
              and any(not (omitted & alt) for alt in alternatives))
        (accepted if ok else rejected).append(omitted)

    # A certificate must hit the omissions of every counterexample.
    initial = transversals(rejected)
    audit = transversals(accepted + rejected)
    conditional = transversals(accepted)
    measured = tuple(family[0].bit_count() for family in (initial, audit, conditional))
    gamma = [s for s in initial if s.bit_count() == measured[0]]
    hist = Counter(min((s | t).bit_count() for t in audit) - measured[1]
                   for s in gamma)
    target = Counter({i: comb(u, i) for i in range(u + 1)})
    if delta == 1 and not parity:
        target[0] = d - u
    if measured != (a, b, d) or hist != target:
        raise AssertionError((a, b, d, u, model, measured, hist, target))
    for j in range(u+1):
        assert hist[u]*comb(u,j)<=hist[j]<=comb(u,j)*comb(d-j,delta)
        if j:assert j*hist[j]<=(u-j+1)*hist[j-1]
    return dict(a=a, b=b, d=d, U=u, model=model, N=n,
                parity_bits=k, legal_cuts=len(accepted) + len(rejected) + 1,
                shortest_messages=len(gamma),
                multiplicities=" ".join(str(hist[i]) for i in range(u + 1)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-b", type=int, default=10)
    parser.add_argument("--csv", type=Path)
    args = parser.parse_args()
    if args.max_b < 1:
        parser.error("--max-b must be positive")
    rows = [verify(a, b, d, u, model)
            for b in range(1, args.max_b + 1)
            for a in range(b)
            for d in range(b - a, b + 1)
            for u in range(a + d - b + 1)
            for model in ("mon", "any")]
    if args.csv:
        with args.csv.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    result = dict(max_b=args.max_b, constructions=len(rows),
                  legal_cuts=sum(r["legal_cuts"] for r in rows),
                  shortest_messages=sum(r["shortest_messages"] for r in rows),
                  zero_U=sum(r["U"] == 0 for r in rows),
                  parity_cases=sum(r["parity_bits"] > 0 for r in rows))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
