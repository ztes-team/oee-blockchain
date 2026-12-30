"""Finite verification of the constructions in Lemma 8(c).

Run with Python 3.10 or later. No external packages are needed.
For 1 <= a < b <= 5, check every admissible (a, b, d, E) by enumerating
all down-closed cuts and searching for the minimum certificates. This tests
the proposed upper-bound witnesses, not the general lower-bound proof.

The target is a single open governance event, all comparisons available,
and an arbitrary Boolean verdict. Each data event uses a separate stream.
The actual cut contains all events. The initial rule can be chosen to reject
everything because its activation differs from the actual one.
"""

from collections import Counter
from itertools import combinations


def final_block(E):
    """Return the least element of the final consecutive block."""
    start = max(E)
    while start - 1 in E:
        start -= 1
    return start


def target_size(a, b, d, E):
    """Theorem 7' (arbitrary Boolean verdicts) and Lemma 8(c)."""
    U = max(E)
    m = a + d - b
    lam = final_block(E)
    extra = m - U if b - a == 1 and 0 not in E and d == b else 0
    constant_size = b + U + 2 * lam + extra
    return constant_size if E == {0} and d == b else constant_size - 1


def construct(a, b, d, E):
    """Build the A.7.3 witness with the changes proposed in Lemma 8(c)."""
    p, m = b - d, a + d - b
    U, lam = max(E), final_block(E)
    extra_chains = b - a == 1 and 0 not in E
    parity = set()
    if extra_chains and p >= 1:
        # Use the smaller (U, U+1, U+1) base plus a parity group and p-1
        # isolated mandatory events. No parity event is chosen as governor.
        parity = {f"t{i}" for i in range(m - U + 1)}
        p, m, d = p - 1, U, U + 1

    W = {f"w{i}" for i in range(p)}
    Y = {f"y{i}" for i in range(1, d + 1)}
    auxiliary = {f"x{i}" for i in range(1, lam + 1)}
    edges = set()
    for i in range(1, lam + 1):
        edges.update([
            (f"l{i}", f"x{i}"), (f"r{i}", f"x{i}"),
            (f"l{i}", f"y{i}"), (f"r{i}", f"y{i+1}"),
        ])
    end = m if extra_chains else U
    for i in range(lam + 1, end + 1):
        edges.add((f"x{i}", f"y{i+1}"))
    V = W | Y | parity | {item for pair in edges for item in pair}

    def pairs(j):
        return {f"{side}{i}" for side in ("l", "r") for i in range(1, j + 1)}

    def tail(j):
        return {f"y{i}" for i in range(j + 2, m + 2)}

    main = pairs(lam) | {f"x{i}" for i in range(lam + 1, U + 1)} | tail(U)
    alternatives = [main] + [pairs(j) | tail(j) for j in sorted(E) if j < lam]
    if extra_chains:
        for i in range(U + 1, m + 1):
            alternatives.append((Y - {f"y{i+1}"}) | {f"x{i}"})
    else:
        # Only a y demanded by the main alternative needs an omission clause.
        alternatives.extend(Y - {y} for y in sorted(main & Y))

    if W:
        governor, mode = min(W), "isolated W"
    elif U:
        governor = "r1" if lam else "x1"
        mode = "parity base r1" if parity else f"base {governor}"
    else:
        # In the exceptional case a new change precedes every data event.
        assert E == {0} and not parity and d == b
        governor, mode = "G", "extra G"
        edges.update((governor, z) for z in V)
        V.add(governor)

    assert governor in V - auxiliary
    assert all(A <= V - auxiliary for A in alternatives)
    return V, edges, auxiliary, governor, W, parity, alternatives, mode


def minima(differences, bits):
    """Return all smallest hitting sets of the differences from the actual cut."""
    # A subset difference makes every superset difference redundant.
    minimal = []
    for diff in sorted(differences, key=int.bit_count):
        if not any(diff & t == t for t in minimal):
            minimal.append(diff)
    for length in range(len(bits) + 1):
        hits = []
        for chosen in combinations(bits, length):
            message = sum(chosen)
            if all(message & t for t in minimal):
                hits.append(message)
        if hits:
            return length, hits
    raise AssertionError("The goal cannot be certified even with all signs.")


def verify(a, b, d, E):
    V, edges, auxiliary, governor, W, parity, alternatives, mode = construct(a, b, d, E)
    assert len(V) - 1 == target_size(a, b, d, E), (a, b, d, E, mode)
    ids = {v: 1 << i for i, v in enumerate(sorted(V))}
    bits = tuple(ids.values())

    def mask(names):
        return sum(ids[v] for v in names)

    full = mask(V)
    governance = ids[governor]
    required = mask(V - auxiliary)
    mandatory = mask(W)
    group = mask(parity)
    options = [mask(A) for A in alternatives]
    order = [(ids[u], ids[v]) for u, v in sorted(edges)]

    def original_rule(cut):
        return (cut & mandatory == mandatory
                and (group & ~cut).bit_count() % 2 == 0
                and any(cut & A == A for A in options))

    # A cut can stand in for all its linear extensions, since Q and B
    # depend only on the cut. Every comparison is positive at the full cut.
    assert original_rule(full)
    wrong_q, wrong_b, wrong_b_given_q = [], [], []
    ncuts = 0
    for cut in range(full + 1):
        if any(cut & v and not cut & u for u, v in order):
            continue
        ncuts += 1
        # The promoted event must already be forced by the original rule.
        if original_rule(cut):
            assert cut & governance, (a, b, d, E, cut)
        same_q = bool(cut & governance) and original_rule(cut)
        same_b = cut & required == required
        diff = full ^ cut
        if not same_q:
            wrong_q.append(diff)
        if not same_b:
            wrong_b.append(diff)
            if same_q:
                wrong_b_given_q.append(diff)

    observed_a, shortest = minima(wrong_q, bits)
    observed_b, _ = minima(wrong_b, bits)
    observed_d, _ = minima(wrong_b_given_q, bits)
    excesses = set()
    for message in shortest:
        residual = [diff for diff in wrong_b if not message & diff]
        extra, _ = minima(residual, bits)
        excesses.add(observed_a + extra - observed_b)
    observed = (observed_a, observed_b, observed_d, excesses)
    assert observed == (a, b, d, E), (a, b, d, E, mode, observed)
    return mode, ncuts, len(shortest)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable verification assertions.")
    by_mode = Counter()
    cuts = messages = 0
    for b in range(2, 6):
        for a in range(1, b):
            for d in range(b - a, b + 1):
                m = a + d - b
                for number in range(1, 1 << (m + 1)):
                    E = {j for j in range(m + 1) if number & (1 << j)}
                    mode, count, size = verify(a, b, d, E)
                    by_mode[mode] += 1
                    cuts += count
                    messages += size
    total = sum(by_mode.values())
    assert total == 158
    print(f"PASS: {total} cases, {cuts} cuts, {messages} shortest messages")
    for mode, count in sorted(by_mode.items()):
        print(f"  {mode}: {count}")


if __name__ == "__main__":
    main()
