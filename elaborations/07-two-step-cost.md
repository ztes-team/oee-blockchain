# Elaboration 7. Cost of two-step verification

*Sections 6.2 and 6.3 of the article state the sharp bounds of the total cost
K(S) and which least and greatest costs occur together. This page adds the smallest instances of every
construction and the ranges in which the statements were checked. [All elaborations](README.md).*

*Programs: `bounds.py`, `sharpness.py`, `joint_prices.py`, `cost_sets.py`. Data: `konstrukcije.csv`, `trojke.csv`,
`prihvaceni.csv`, `nove_provere/parovi_granica.csv`, `nove_provere/upravljanje.csv`, `skupovi/petorke.csv`,
`skupovi/jedan_znak.csv`.*

## Theorem 4: the bounds 2b and 2b − 1

**The bound 2b: independent chains.** On b streams x_i < y_i all events are before D and required; the verdict asks
for every x_i before D. Any one comparison from each stream certifies Q; B needs every y_i. Sending all x_i first
costs twice as much.

<!-- table: chains -->
| b | Realizable cuts | Minimum certificates for Q | Least total cost | Greatest total cost |
|---|---|---|---|---|
| 1 | 3 | 2 | 1 | 2 |
| 2 | 9 | 4 | 2 | 4 |
| 3 | 27 | 8 | 3 | 6 |
| 4 | 81 | 16 | 4 | 8 |
| 5 | 243 | 32 | 5 | 10 |

**The bound 2b − 1 without a choice: construction (A1).** With k = b − 1,

    x_i < z_i,  y_i < z_i,  x_i < a_i,  y_i < a_(i+1),  u_j < a_j.

The verdict asks for all x and y, or for all u. The z_i together are the only minimum certificate for Q; for B one
comparison is still needed for each of the k + 1 disjoint pairs {u_j, a_j}.

<!-- table: a1 -->
| k | Events | Realizable cuts | a | b | Supplement r | Total cost |
|---|---|---|---|---|---|---|
| 1 | 7 | 34 | 1 | 2 | 2 | 3 |
| 2 | 12 | 402 | 2 | 3 | 3 | 5 |
| 3 | 17 | 4,756 | 3 | 4 | 4 | 7 |
| 4 | 22 | 56,268 | 4 | 5 | 5 | 9 |
| 5 | 27 | 665,704 | 5 | 6 | 6 | 11 |

Up to k = 3 every one of the 2^n sets of comparisons was examined (128, 4,096 and 131,072).

**How often on three comparisons.** Of the 46,208 configurations of [Elaboration 6](06-least-proof-and-criteria.md)
with a finite b ≥ 1:

<!-- table: local -->
| b | Configurations | Best choice costs 2b − 1 | Some choice costs 2b | Best choice costs more than b |
|---|---|---|---|---|
| 1 | 20,864 | 20,864 | 3,000 | 0 |
| 2 | 23,296 | 72 | 0 | 72 |
| 3 | 2,048 | 0 | 0 | 0 |

For b = 1 the bound 2b − 1 equals b, so only the 72 cases with b = 2 are a real excess; in all 72 the shortest message is
unique. These are counts of configurations, not estimates of frequency.

## Proposition 7: the minimum certificates do not determine the supplement

In (A1) take k ≥ 2 and add u_j < z_(j−1) for each j in a set of indices from 2 to k. The costs a, b, d and every
minimum certificate stay the same; each added relation lowers the supplement by one.

<!-- table: added-relations -->
| k | Added for j | Realizable cuts | Supplement r | Total cost |
|---|---|---|---|---|
| 2 | – | 402 | 3 | 5 |
| 2 | 2 | 363 | 2 | 4 |
| 3 | – | 4,756 | 4 | 7 |
| 3 | 2 | 4,294 | 3 | 6 |
| 3 | 3 | 4,314 | 3 | 6 |
| 3 | 2, 3 | 3,891 | 2 | 5 |

For k = 2 the minimum certificates are {z₁, z₂} and {a₁, a₂, a₃} in both orders. With u₂ < z₁ the longer certificate
{z₁, z₂, a₁, a₃} for B becomes available, and two new comparisons suffice. Formula (6) of the article was compared
with the direct supplement in 56,952 checks of shortest initial messages.

## Theorem 5: least and greatest costs together

For every admissible triple (a, b, d) and every admissible pair (L, U) of excesses there is one order that attains
both. Up to b = 5 there are 56 triples, the zero one included, and 182 quintuples: 1, 4, 11, 25, 50 and 91 for b
from 0 to 5. `joint_prices.py` builds all cuts from the relations, separates those with the actual Q and B, and
searches the sets of confirmations, without assuming that local costs add up. `cost_sets.py` extends the check
to the 336 quintuples up to b = 6.

All six pairs for (a, b, d) = (3, 5, 4); each row is an order of its own:

<!-- table: six-pairs -->
| L | U | Minimum certificates for Q | Least K | Greatest K | Messages by supplement r |
|---|---|---|---|---|---|
| 0 | 0 | 1 | 5 | 5 | 2: 1 |
| 0 | 1 | 2 | 5 | 6 | 2: 1, 3: 1 |
| 0 | 2 | 4 | 5 | 7 | 2: 1, 3: 2, 4: 1 |
| 1 | 1 | 1 | 6 | 6 | 3: 1 |
| 1 | 2 | 2 | 6 | 7 | 3: 1, 4: 1 |
| 2 | 2 | 1 | 7 | 7 | 4: 1 |

Each of the U − L chains x < y gives two shortest messages. Choosing x on j of them costs b + L + j in all.

**A fixed triple.** For all 55 triples with 1 ≤ b ≤ 5 one construction attains both upper bounds at once. Four of
them, for b = 4:

<!-- table: four-orders -->
| (a, b, d) | Realizable cuts | Minimum certificates for Q | Least K | Greatest K |
|---|---|---|---|---|
| (2, 4, 2) | 36 | 1 | 4 | 4 |
| (2, 4, 3) | 204 | 1 | 5 | 5 |
| (2, 4, 4) | 1,206 | 1 | 6 | 6 |
| (4, 4, 4) | 81 | 16 | 4 | 8 |

For a = 2 and b = 4 each step in d raises the least total cost by one. In the last row a = b: the message that fixes B
at once costs four, the worst choice eight.

The orders are built as follows. For a = b, b − d single events that Q and B share, and d chains x < y. For a < b,
b − d single events and a variant of (A1) with m = a + d − b pairs x, y and d pairs u, a, where for j > m + 1 only
u_j < a_j holds.

## Theorem 6 and Proposition 8: after a confirmed admission

With every comparison of the governance stream available, the excess is at most two. Both families of the proof,
for b from 1 to 8:

<!-- table: admitted -->
| b | a, arbitrary choice | Greatest K | a, best choice | Least K |
|---|---|---|---|---|
| 1 | 1 | 2 | 0 | 1 |
| 2 | 2 | 4 | 1 | 3 |
| 3 | 2 | 5 | 2 | 5 |
| 4 | 2 | 6 | 2 | 6 |
| 5 | 2 | 7 | 2 | 7 |
| 6 | 2 | 8 | 2 | 8 |
| 7 | 2 | 9 | 2 | 9 |
| 8 | 2 | 10 | 2 | 10 |

If the only governance comparison, G with D, is unavailable, the greatest cost is 2b; if it is available, both
extremes are b + 1 for b ≥ 2:

<!-- table: governing-comparison -->
| b | Without G: minimum certificates for Q | Least K | Greatest K | With G: minimum certificates for Q | Least K | Greatest K |
|---|---|---|---|---|---|---|
| 1 | 2 | 1 | 2 | 3 | 1 | 2 |
| 2 | 4 | 2 | 4 | 1 | 3 | 3 |
| 3 | 8 | 3 | 6 | 1 | 4 | 4 |
| 4 | 16 | 4 | 8 | 1 | 5 | 5 |
| 5 | 32 | 5 | 10 | 1 | 6 | 6 |
| 6 | 64 | 6 | 12 | 1 | 7 | 7 |

`jedan_znak.csv` repeats this up to b = 8.

## Check it

```bash
python checks/run.py --only bounds sharpness joint_prices cost_sets
```
