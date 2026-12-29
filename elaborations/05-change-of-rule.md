# Elaboration 5. Rule change

*Companion §S2.5 states in how many pairs of an order and a rule the certificates for Q and B coincide.
This page gives the distribution over the eight rules, derives the count from the parity condition and checks
the boundary for monotone rules. [All elaborations](README.md).*

*Programs: `criteria.py`, `evidence.py`, `extensions.py`. Data: `criteria-results.json`, `zamene.csv`,
`politike.csv`.*

## What changes and what stays

For each of the 355 orders of [Elaboration 1](01-payment-model.md) the activations and the required streams
stay the same. Only the three values of F under d2 change: a triple such as 010 gives the verdict for a
consent prefix of length 0, 1 and 2. There are eight triples and 2,840 pairs of an order and a rule. Every
change of the registry is allowed after the decision too, so the argument that every order is realizable
still holds. Even when the function is constant, the contract still requires the prefix as part of the basis. This tests the
limits of the statement.

<!-- table: rules -->
| Values under d2 | Pairs | Same sufficient sets | Only the same costs | Different costs |
|---|---|---|---|---|
| 010, 101 | 710 | 710 | 0 | 0 |
| 001, 011, 100, 110 | 1,420 | 1,080 | 36 | 304 |
| 000, 111 | 710 | 442 | 14 | 254 |
| Total | 2,840 | 2,232 | 50 | 558 |

"Only the same costs" counts pairs in which the costs agree for every cut although the sets differ for at
least one. For every pair the adjacent swaps, the parity at each activation and the sufficiency of all sets
for every actual cut were examined independently, and the three tests agree on all 2,840. In 608 pairs some
adjacent swap changes the basis and keeps Q; for each, `zamene.csv` stores both orders and the set of
comparisons from the proof of Proposition 1. In 50 of the 608 the costs alone would not show the
difference; in the other 558 they differ for at least one cut.

## The count 2,232 from the parity condition

Let m be the number of realizable lengths of the consent prefix under d2 for a given P. These lengths form an
interval: a path between the orders with the least and the greatest length under d2 exists by the proof of
Proposition 2, and one step changes the length by at most one. On realizable lengths the verdicts must
alternate; on the others they may be chosen freely. Under d1 and d3 the basis is constant within the
activation.

<!-- table: lengths -->
| Realizable lengths m | Orders | Rules that pass, of eight | Pairs that pass |
|---|---|---|---|
| 0 | 100 | 8 | 800 |
| 1 | 121 | 8 | 968 |
| 2 | 98 | 4 | 392 |
| 3 | 36 | 2 | 72 |
| Total | 355 | | 2,232 |

If d2 cannot be in force at D, or only one prefix is possible, all eight functions pass. For two consecutive
prefixes four pass, for three only 010 and 101. In 1,768 pairs no transition between different lengths under
d2 exists; of the other 1,072, 464 pass the test and in 608 some change of the required prefix stays invisible
in Q.

## Monotone rules

The nondecreasing triples 000, 001, 011 and 111 give 1,420 pairs.

<!-- table: monotone -->
| Realizable lengths m | Pairs | Pairs that pass |
|---|---|---|
| 0 | 400 | 400 |
| 1 | 484 | 484 |
| 2 | 392 | 98 |
| 3 | 144 | 0 |
| Total | 1,420 | 982 |

For m = 2 the position of one event can vary under d2, and only one of the four triples rises between those
two lengths. For m = 3 both positions vary, and by Corollary 2 no pair passes. Where more than one basis is
possible under d2, 98 of 536 pass. The rule of the basic experiment, 010 with a revocation, is not monotone.

## Check it

```bash
python checks/run.py --only criteria evidence extensions
```
