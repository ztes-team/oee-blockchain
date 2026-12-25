# Elaboration 2. Outcome, activation and history

*The paper gives the distribution of costs for four goals and explains why, in the
payment model, the proofs of Q and of B coincide. This page adds the division by outcome, the difference
between a value and its proof, and every cut of the model with a control stream.
[All elaborations](README.md).*

*Programs: `verify.py`, `audit.py`, `criteria.py`. Data: `criteria-results.json`, `ciljevi.csv`,
`kontrolni_tok.csv`.*

## Costs of the four goals

The paper's Table 6. All sources are allowed (Z = V), and nothing about the outcome is published in
advance. The model is that of [Elaboration 1](01-payment-model.md).

<!-- table: costs -->
| Confirmations needed | Outcome F | Activation g | Pair Q | History B |
|---|---|---|---|---|
| 0 | 255 | 246 | 179 | 179 |
| 1 | 600 | 636 | 574 | 574 |
| 2 | 130 | 115 | 188 | 188 |
| 3 | 12 | 0 | 52 | 52 |
| 4 | 0 | 0 | 4 | 4 |

## When the history costs more

For single pairs of an order and a cut, divided by the outcome only after the costs were computed:

<!-- table: by-outcome -->
| Outcome of the attempt | Pairs | B dearer than F | B dearer than g | B dearer than Q | F free, B not |
|---|---|---|---|---|---|
| Admitted | 475 | 105 | 111 | 0 | 35 |
| Refused | 522 | 121 | 120 | 0 | 41 |
| Total | 997 | 226 | 231 | 0 | 76 |

In 226 pairs the history needs more confirmations than the outcome, in 231 more than the activation. In 76
the outcome is already known and the history still needs a proof.

## Why Q and B have the same proofs here

Moving D across G or H changes the activation. Under d2, moving it across A or B changes the length of the
consent prefix by one, and the outcomes for s = 0, 1, 2 are 0, 1, 0, so every such move changes the
outcome. Under d1 and d3 consent does not enter the history. Every adjacent swap that changes B therefore
changes Q, and by Proposition 1 the sufficient sets for the two goals coincide for every actual order. The
direct check agrees on all 15,952 choices.

This is a statement about proofs made of comparisons. Suppose the verifier learned only that d2 refused
the order: s = 0 and s = 2 would both remain. Let P consist of the chains G < D < H and A < B. Then two
different histories give the same Q. Yet every set of true comparisons with D that leaves both extreme cuts
also leaves s = 1, and with it a positive outcome. The value of Q and a proof of Q carry different
information.

## The example with a control stream

In the model with two streams, auxiliary sources never lower the least number for B: under d2 the contract
names both streams, and under d1 and d3 each boundary has at most one event. A third stream changes that. X confirms that the notices of G and A were received, Y
precedes both H and B:

    G < X,  A < X,  X < Y,  Y < H,  Y < B.

There are 28 complete orders, 9 cuts and 576 choices of confirmations. "Direct" lists the comparisons with
G, H, A and B that fix the history; "all sources" the least number when X and Y may be used as well, with
the sets that attain it.

<!-- table: control-stream -->
| Actual cut | Rule | Outcome | Least for F | Direct proof of B | Least for B, all sources | Shortest proofs of B |
|---|---|---|---|---|---|---|
| ABGHXY | d3 | refused | 1 | H | 1 | H |
| AGHXY | d3 | refused | 1 | H | 1 | H |
| ABGXY | d2 | refused | 1 | BH | 2 | BH |
| AGXY | d2 | admitted | 3 | ABGH | 3 | BHX, BHY |
| AGX | d2 | admitted | 2 | ABGH | 2 | XY |
| AG | d2 | admitted | 2 | ABGH | 3 | AGX, AGY |
| G | d2 | refused | 2 | AG | 2 | AG |
| A | d1 | admitted | 1 | G | 1 | G |
| ∅ | d1 | admitted | 1 | G | 1 | G |

For the cut {G, A, X} the direct proof takes four comparisons and the control stream reduces it to two:
X before D and D before Y. This is the example of Figure 2 of the paper.

![The boundaries M and N in the example with a control stream](figures/figure-3-boundaries.svg)

In the figure, as in the paper, the revocation of consent is Ā; on this page and in the data it is B.

The two comparisons are extra confirmations only. The control events and their relations to the others are
part of the extract in both variants; if they had to be introduced for the sake of audit, forming,
transferring and checking them would have a cost of its own.

## Check it

```bash
python checks/run.py --only verify audit criteria
```
