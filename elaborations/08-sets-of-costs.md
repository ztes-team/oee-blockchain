# Elaboration 8. Sets of total costs

A shortest initial message establishes the activation and verdict Q. Its total cost
includes the fewest additional comparisons needed to establish the historical basis B.
This page counts the possible sets of total costs and describes the constructions of
Theorem 7. [All elaborations](README.md).

The original checks use `cost_sets.py` in the [supplement](../checks/supplement-v1.25/README.md)
and the independent programs `audit7.py` and `audit9.py` in the
[review](../checks/review-v1.25/README.md). See the [individual cases](../checks/supplement-v1.25/skupovi)
and the [EN 0.9 verification guide](../checks/en-0.9/README.md).

Figure 3 of the article shows three of these sets.

![Shortest initial messages by total cost for a = b = d = 5](figures/figure-3-sets-of-costs.svg)

## How many sets there are

For each b, over all admissible a and d (condition (7) of the article): the triples, the pairs (L, U) of extreme
excesses, the sets E of excesses allowed by (12), and how many of those sets have a gap. The last column adds the
numbers of shortest messages in one realization of each set; it is the same for both constructions of Theorem 7.

<!-- table: sets -->
| b | Triples | Pairs of bounds | Sets of excesses | With a gap | Messages in one regime |
|---|---|---|---|---|---|
| 0 | 1 | 1 | 1 | 0 | 1 |
| 1 | 3 | 4 | 4 | 0 | 5 |
| 2 | 6 | 11 | 12 | 1 | 18 |
| 3 | 10 | 25 | 31 | 6 | 55 |
| 4 | 15 | 50 | 73 | 23 | 152 |
| 5 | 21 | 91 | 162 | 71 | 393 |
| Total | 56 | 182 | 283 | 101 | 624 |

Each of the 182 pairs of extreme excesses determines one set without a gap; the other 101 have at least one.

## Theorem 7: two realizations of every set

For each triple with b ≤ 5 and each E, `cost_sets.py` builds both constructions.

* **Auxiliary sources (i).** The program computes the minimal transversals, forms the events below them and derives
  the least differences. Up to b = 3 all sets of at most a comparisons were also searched directly, 9,707
  candidates.
* **Confirmed admission, the sign of G unavailable (ii).** Every permitted cut is listed before and after conditioning, and the
  sufficiency of every subset of the data comparisons is checked.

For each triple and E the corresponding columns of `pomocni.csv` and `monotono_G.csv` agree in all costs and their
frequencies. `audit7.py` repeats both constructions, and the linear one below, for all 629 choices (a, b, d, E) up
to b = 6. For the second it examines 675,452 initial cuts, and it searches 212 small systems directly, with 51,731
ideals and 192,626 sets of comparisons.

**Size.** The original construction (i) can require quadratically many events in b.
For m = a + d − b ≥ 1 the [linear variant](proof-notes.md#1-a-construction-of-linear-size-for-theorem-7) uses at most b + 7m − 2
data events. For (a, b, d) = (5, 6, 6) and E = {5}, this gives 39 events in place
of 71. The path construction in Theorem 7′(i) attains the exact minimum of **21**
data events in this example.

**An unavoidable excess even for the best choice.** With a = b − 1, d = b and E = {b − 1} in construction (ii), the only
shortest initial message leads to the total 2b − 1:

<!-- table: unavoidable -->
| b | Cuts before | Cuts after confirmed admission | Total cost, G unavailable | Total cost, G available |
|---|---|---|---|---|
| 2 | 12 | 7 | 3 | 3 |
| 3 | 40 | 29 | 5 | 4 |
| 4 | 144 | 121 | 7 | 5 |
| 5 | 544 | 497 | 9 | 6 |
| 6 | 2,112 | 2,017 | 11 | 7 |
| 7 | 8,320 | 8,129 | 13 | 8 |
| 8 | 33,024 | 32,641 | 15 | 9 |

**Proposition 8′.** When G becomes available, b may change as well. For a = 3, b = 4, d = 2 and E = {1} the only first
choice without G costs five in all; with G both the direct and the total cost are three. The formulas were checked
for all 629 choices.

## Proposition 9: direct sources

On independent chains x < y the numbers of shortest initial messages are the binomial coefficients, so the bounds of
(11) are attained at once:

<!-- table: chains -->
| U | Shortest initial messages, by excess 0, 1, …, U | Together |
|---|---|---|
| 0 | 1 | 1 |
| 1 | 1, 1 | 2 |
| 2 | 1, 2, 1 | 4 |
| 3 | 1, 3, 3, 1 | 8 |
| 4 | 1, 4, 6, 4, 1 | 16 |
| 5 | 1, 5, 10, 10, 5, 1 | 32 |
| 6 | 1, 6, 15, 20, 15, 6, 1 | 64 |
| 7 | 1, 7, 21, 35, 35, 21, 7, 1 | 128 |
| 8 | 1, 8, 28, 56, 70, 56, 28, 8, 1 | 256 |

The bound itself was checked on every naturally numbered order of at most three events with a free D: for each
actual cut all single boundary witnesses are kept, and every other cut is excluded, given the same Q or given a
different Q. That is 7,413 cases; 20,736 more come from two independent chains of two events, 216 of them with
U = 2. `audit9.py` extends this to every naturally labeled order of up to four events, 739,073 groups and
49,374,969 weighted equivalents, and reproduces the 28,149 cases above.

**Proposition 9′.** One chain of three events and U − 1 chains of two attain the bounds for two messages of maximum cost.
For U = 3 the numbers by excess are 1, 4, 5 and 2, twelve in all, where Proposition 9 guarantees eight. The chains
were checked up to U = 9.

## The example with a gap

Four required events are the cells of a 2 × 2 matrix; each cell precedes the comparison of its row and that of its
column. All eight events are before D. The verdict asks for the four cells, the contract requires the cells and both
columns, and the comparisons of the rows are permitted too. Of the 256 sets of comparisons over 47 ideals,
the two minimum certificates for Q are the two columns and the two rows. The columns also certify B; the rows need two more.
The total is two or four and never three. In §7.2 of the article the cells are the readings and consents of two metering devices,
the columns are the closings of the two kinds and the rows the receipts of the two devices.
[Elaboration 17](../experiments/settlement-on-ztes/README.md) executes this settlement on ZTES Minimal with a change of the rule.

## Shortest messages at the minimum event count

Theorem 7 minimizes the number of shortest messages for a prescribed set E of
excesses. Theorems 7A–7C ask a different question. Once the number of data events
has been minimized, how many shortest messages can the instance have?

* **Three excesses at a = b.** Table 4 gives the two successive minima for
  E = {0, j, U}. Appendix A.7 gives the cycle argument, which
  [Figure 4](figures/figure-4-cycles.svg) illustrates for E = {0, 2, 5}.
* **A full interval at a < b.** At the minimum of b + U data events, Table 5
  gives the sharp bounds for E = {0, …, U}. The [companion note](full-interval.md)
  explains the construction of nested message families on one fixed event order
  and the role of Lemma 6.

**Reading Lemma 6.** Let T be the boundary signs, X the other signs and I the signs
in T whose individual reversal leaves Q unchanged. Write k = |I| and δ = b − a.
Fix the injection φ from X into T once for the whole family. In a shortest message
S, the set H = S ∩ X determines the omitted signs φ(H). The remaining omissions are
O = (T ∖ S) ∖ φ(H), a δ-element subset of I. For fixed O, replacing any x in H
by φ(x) preserves O. This explains why the allowed sets H form a down-set.

## Check it

Run the original constructions, then the full-interval checks, from the repository root.

```bash
python checks/run.py --only cost_sets audit7 audit9
python checks/en-0.9/verify.py --interval
```
