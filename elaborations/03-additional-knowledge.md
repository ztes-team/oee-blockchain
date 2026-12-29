# Elaboration 3. Additional knowledge

*Companion §S2.3 states how a confirmed admission lowers the cost of the basis, when the
weaker condition H2′ still holds, and why no comparison repairs a coarse time stamp (§3.7 of the article). This page adds the
counts behind each statement and the example in full. [All elaborations](README.md).*

*Programs: `verify.py`, `audit.py`, `criteria.py`. Data: `results.json`, `lema3.csv`, `vreme.csv`.
The data write B for Ā.*

## Admission confirmed independently

For the 475 pairs with a positive verdict the enumeration is repeated with the independent knowledge that
the attempt was correctly admitted under the rule in force. Only completions that satisfy it are kept.

<!-- table: admission -->
| Minimum number of comparisons for B | Without the knowledge | With it |
|---|---|---|
| 0 | 88 | 207 |
| 1 | 267 | 268 |
| 2 | 84 | 0 |
| 3 | 32 | 0 |
| 4 | 4 | 0 |

The minimum falls in 201 pairs. Given admission only two bases are possible, (0, ⊥) and (1, 1),
and the position of G tells them apart. On the reduced family every set that fixes the activation
therefore fixes B, and conversely; the check agrees on all 475 pairs and 7,600 choices. If both bases
remain, one comparison separates them; if one remains, the cost is zero.

Only the positive verdict is known here, so the cost is the b of Theorem 6, computed on the
accepted completions. To compute d, the activation would have to be known as well.

This calculation settles a dispute about which rule applied when correct admission is confirmed
independently. A verifier that is still examining whether admission was justified must not assume it: a row
in a database does not prove that the criterion was met.

## An example with the same pairwise relations

Let P be exactly G < H, A < Ā and D < H, and let the actual order be G A D H Ā with Z = R = {G, H, A, Ā}.
Then M = {G, A} and N = {Ā}.

| Initial knowledge | Orders left | Minimum certificate for the basis | Comparisons |
|---|---|---|---|
| A confirmed attempt and P | 20 | G < D, A < D, D < Ā | 3 |
| P and independently confirmed admission | 14 | G < D | 1 |

The pairwise relations common to the 14 remaining orders are still exactly P. Among them G < D gives p = 1,
so F = true gives s = 1. Without that comparison the order A D G H Ā keeps the other basis open.

A local witness is missing already for A: given G < D and D < Ā, correct admission excludes the alternative
D < A. After filtering, H2′(Z) no longer holds. Knowledge of correct admission replaces two confirmations
of order.

## When the weaker condition applies

For each of the 475 pairs, Z = V and the realizable family consists of all correct admissions compatible with
the initial order. P⁺ is P with every pairwise relation common to that family. All sets S are examined, the
condition (2) is tested, and the minimum is computed separately from (1). The cases exclude each other.

<!-- table: weaker-condition -->
| Case | Initial P | Completed P⁺ |
|---|---|---|
| H2 holds, hence also H2′(V) | 123 | 308 |
| H2 fails, H2′(V) holds | 82 | 45 |
| H2′(V) fails, the cost by covering is still right | 69 | 81 |
| Covering overestimates the cost | 201 | 41 |
| Total | 475 | 475 |

The cost by covering is therefore right in 274 of the 475 cases (123 + 82 + 69) for P, and in 434 for P⁺.

For P⁺, H2 holds in 308 cases and Lemma 3 extends the procedure to 45 more, 353 in all. In 81 cases the minima
agree although some sufficient sets miss a boundary event, so checking the minimum alone would
hide part of the difference. In the remaining 41 not even all common pairwise relations explain how little
is needed.

## The resolution of time

In a separate experiment d2 also requires that the authorization is valid up to and including recording
time 100. The reported time of the event is 90; the recording time t is one of the six integers from 98 to
103. All other conditions hold. In the four orders considered, G and A precede D, and H and Ā follow it. That
gives 24 histories; with 16 sets of confirmations, 384 combinations.

<!-- table: time -->
| What the interface shows | Combinations in which both answers remain possible |
|---|---|
| the exact time t | 0 |
| the pair {98, 99}, {100, 101} or {102, 103} | 128 |
| no time at all | 384 |
| only whether t ≤ 100 | 0 |

The 128 combinations all belong to the middle pair, where t = 100 and t = 101 lead to different decisions
for the same order and the same display. There not even S = V helps. What is hidden is the content of a
relevant input, so H1 and H4 do not hold together: this is the limit of Theorem 3, not a counterexample. A
display that credibly confirms only the predicate t ≤ 100 suffices in every case, although t cannot be
recovered from it.

## Check it

```bash
python checks/run.py --only verify audit
```
