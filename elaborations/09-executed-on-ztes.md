# Elaboration 9. Executed on ZTES Minimal

*Companion §§S3.2–S3.6 give the costs for the second transfer, for the ten
prefixes of the passage and for a rule of the scheduler. This page adds the controls of what the verifier sees, all
63 subfamilies of cuts and the return of single orders. [All elaborations](README.md).*

*Programs: `ztes_m2m.py`, `ztes_order.py`, `cut_families.py`; `audit10.py` in
[`checks/review-v1.25`](../checks/review-v1.25/README.md). Data: `ztes_podaci/`, `nove_provere/`, `porodice/`. The
registered study [X4](../experiments/order-evidence/README.md) reaches the same orders, placements and costs on
its own; Fabric case C4 executes the six cuts ([Elaboration 12](../fabric/README.md)). The data write
R1–R3, F1–F3 and T for z₁–z₃, p₁–p₃ and t.*

## What the verifier receives

The unchanged examples `payment` and `passage/snapshot` of ZTES Minimal 0.1.5 (revision `f322459a`) are executed, and
the whole record is checked every time. A separate observer notes the call D, the candidate and the verdict,
also when the attempt is rejected. The verifier receives the complete local streams of the other events, the
candidate and the constraints of the schedule. Global addresses, relations that disclose the position of D,
the length of the record and the result of the call are kept back and serve only as controls. For a rejected
proposal independent testimony of the call itself is necessary: a missing entry does not show whether the call was
made.

In the original experiment `inheritance` of the same release a set W(t) holds a goal and the events needed for its
direct and indirect reads. For 47 records and 114 goals there are 1,612 omissions of one event. If the coordinates
of all events are kept, every incomplete example is rejected; a check of the retained events alone accepted five.
For the goal at position 17 of `payment` two of the 16 omissions pass the simpler check: without the transfer at
position 11 the number of the request changes, without the check at position 15 the sequence read changes.
If the first transfer is missing, for instance, the check of the second can rest on request 1 instead of request 2
for the same amount. Omitting an event of a local stream breaks H1, so the experiments here keep all of them and
count only the comparisons with D.

## The second transfer

168 linear extensions, six cuts. Each opens a new record; the program checks the candidate, the verdict, that the earlier
part of the record is kept, the contents of the surrounding streams and the result of a repeated check. O is the
override for the second request, and the transfer is accepted exactly when O precedes D. z₃ is the third request
and p₃ its check. Companion Table S9 gives the same rows.

<!-- table: six-cuts -->
| Position of D | O before D | O after D | Confirmations for B | b | d = r(S) | K(S) |
|---|---|---|---|---|---|---|
| D < z₃ | 7 | 15 | O, z₃ | 2 | 1 | 2 |
| z₃ < D < p₃ | 30 | 32 | O, z₃, p₃ | 3 | 2 | 3 |
| p₃ < D | 63 | 21 | O, p₃ | 2 | 1 | 2 |

100 proposals are accepted and 68 rejected. The comparison of O with D is the only minimum certificate for Q in every row.

### If the verifier sees more

The complete record has 18 entries when the transfer is accepted and 17 when it is rejected. The number of surrounding
events before D is a second datum that could leak. For each cut with an accepted transfer, the costs (a, b) when one or both are
disclosed:

<!-- table: views -->
| Position of D | Basic extract | With the length of the record | With the number of events before D | With both |
|---|---|---|---|---|
| D < z₃ | (1, 2) | (0, 1) | (1, 1) | (0, 0) |
| z₃ < D < p₃ | (1, 3) | (0, 2) | (1, 1) | (0, 0) |
| p₃ < D | (1, 2) | (0, 1) | (0, 0) | (0, 0) |

The length alone reveals Q, so a = 0. Together the two data fix the exact cut and no comparison is needed.

## Ten prefixes with the same first complete round

In `passage/snapshot` four participants report their presence and the merge publishes twelve reports M₁ to M₁₂. The
criterion of the passage checks that the proposal names the first round in which all participants are recorded. The
call D is made once, right after one of the reports M₃ to M₁₂. Activation, proposal and the positive verdict are the
same in all ten executions, so the empty set certifies Q. The contract for B asks for the whole prefix read, and ten
bases are possible. One comparison suffices at the two ends, two in between.

The call was also placed after each single report of a participant between M₃ and M₁₂: 36 further positions, 46 in
all. There are still ten prefixes, with the same costs. A verifier that also knows the exact position of D in that
fixed order needs no comparison at all.

In both the original and the repeated series of 31 runs, every run gives a different sequence of the merge, so
grouping by that sequence would give groups of one. That is why the sequence is repeated under control here.

## A rule of the scheduler

Suppose the verifier reliably knows that a call between z₃ and p₃ is made only after O:

    z₃ < D < p₃  implies  O < D.

The rule excludes the 32 rejected schedules of the middle row. The remaining 136 were generated and executed
separately: 100 accepted, 36 rejected, five cuts. The same 23 relations between pairs of calls hold in all schedules
before and after, so no partial order describes the restricted family, and H2 fails. For the 30 accepted transfers
in the middle, b falls from three to two while the total stays three.

## Which families of cuts force an excess

Let the verifier know that only some of the six cuts are possible. The six cuts have 63 nonempty subfamilies and 192
pairs of a subfamily and its actual cut. For each, all 256 sets of the eight comparisons were searched.

<!-- table: subfamilies -->
| Cuts in the family | Subfamilies | Pairs | No excess | Excess depends on the choice | Excess for every choice |
|---|---|---|---|---|---|
| 1 | 6 | 6 | 6 | 0 | 0 |
| 2 | 15 | 30 | 30 | 0 | 0 |
| 3 | 20 | 60 | 40 | 20 | 0 |
| 4 | 15 | 60 | 40 | 20 | 0 |
| 5 | 6 | 30 | 24 | 4 | 2 |
| 6 | 1 | 6 | 6 | 0 | 0 |
| Total | 63 | 192 | 146 | 44 | 2 |

The two pairs of the last column are those of Proposition 10: all four outer cuts and exactly one middle cut, which is
the actual one. One is executed above (the rejected middle cut is missing); the other lacks the accepted one and
has 138 orders.

**Returning one order.** If any one of the 32 excluded orders is returned to the family, a witness for O exists again,
b goes back to three and every choice costs b. The result is the same in all 32 tests (`vracanje.csv`). What matters
is not that one more order is possible, but that the excluded cut is.

**More positions.** Proposition 10′ gives the criterion for n positions of the decision. The formulas and the criterion
were checked by enumeration for n from 1 to 7:

<!-- table: positions -->
| Positions n | Pairs | Excess possible | Excess unavoidable |
|---|---|---|---|
| 1 | 4 | 0 | 0 |
| 2 | 32 | 4 | 0 |
| 3 | 192 | 46 | 2 |
| 4 | 1,024 | 320 | 36 |
| 5 | 5,120 | 1,826 | 358 |
| 6 | 24,576 | 9,444 | 2,664 |
| 7 | 114,688 | 46,182 | 16,746 |

These numbers give every pair the same weight; they do not estimate how likely a case is in use.

## Check it

```bash
git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python checks/run.py --ztes .ztes-minimal --only ztes_m2m ztes_order cut_families
python checks/run.py --only audit10
```
