# Elaboration 2. Verdict and basis

*Companion §S2.2 gives the distribution of costs for the four goals of Table 1 and explains why, in the
payment model, the certificates for Q and B coincide. This page adds the division by verdict, the difference
between a value and a certificate for it, and every cut of the example of §5.2 with a control stream.
[All elaborations](README.md).*

*Programs: `verify.py`, `audit.py`, `criteria.py`. Data: `criteria-results.json`, `ciljevi.csv`,
`kontrolni_tok.csv`. The data write B for Ā.*

## Costs of the four goals

Companion Table S6. All sources are allowed (Z = V), and nothing about the verdict is disclosed in
advance. The model is that of [Elaboration 1](01-payment-model.md).

<!-- table: costs -->
| Number of comparisons | Verdict F | Activation g | Pair Q | Basis B |
|---|---|---|---|---|
| 0 | 255 | 246 | 179 | 179 |
| 1 | 600 | 636 | 574 | 574 |
| 2 | 130 | 115 | 188 | 188 |
| 3 | 12 | 0 | 52 | 52 |
| 4 | 0 | 0 | 4 | 4 |

## When the basis costs more

For single pairs of an order and a cut, divided by the verdict only after the costs were computed:

<!-- table: by-verdict -->
| Verdict of the attempt | Pairs | B costlier than F | B costlier than g | B costlier than Q | F free, B not |
|---|---|---|---|---|---|
| Accepted | 475 | 105 | 111 | 0 | 35 |
| Rejected | 522 | 121 | 120 | 0 | 41 |
| Total | 997 | 226 | 231 | 0 | 76 |

In 226 pairs the basis needs more comparisons than the verdict, and in 231 more than the activation. In 76
the verdict is already known and the basis still needs evidence.

## Why Q and B have the same certificates here

Moving D across G or H changes the activation. Under d2, moving it across A or Ā changes the length of the
consent prefix by one, and the verdicts for s = 0, 1, 2 are 0, 1, 0, so every such move changes the
verdict. Under d1 and d3 consent does not enter the basis. Every adjacent swap that changes B therefore
changes Q, and by Proposition 1 the sufficient sets for the two goals coincide for every actual order. The
direct check agrees on all 15,952 choices.

This is a statement about certificates made of comparisons. Suppose the verifier learned only that d2 rejected
the instruction: s = 0 and s = 2 would both remain. Let P consist of the chains G < D < H and A < Ā. Then two
different bases give the same Q. Yet every set of true comparisons with D that leaves both extreme cuts
also leaves s = 1, and with it a positive verdict. The value of Q and a certificate for Q carry different
information.

## The example with a control stream

In the model with two streams, auxiliary sources never lower the minimum for B: under d2 the contract
names both streams, and under d1 and d3 each boundary has at most one event. A third stream changes that.
X acknowledges receipt of notices of G and A, and Y precedes both H and Ā:

    G < X,  A < X,  X < Y,  Y < H,  Y < Ā.

There are 28 complete orders, 9 cuts and 576 choices of confirmations. "Direct" lists the comparisons with
G, H, A and Ā that fix the basis, and "all sources" the minimum number when X and Y may be used as well,
with the sets that attain it.

<!-- table: control-stream -->
| Actual cut | Rule | Verdict | Minimum for F | Direct certificate for B | Minimum for B, all sources | Minimum certificates for B |
|---|---|---|---|---|---|---|
| AĀGHXY | d3 | rejected | 1 | H | 1 | H |
| AGHXY | d3 | rejected | 1 | H | 1 | H |
| AĀGXY | d2 | rejected | 1 | ĀH | 2 | ĀH |
| AGXY | d2 | accepted | 3 | AĀGH | 3 | ĀHX, ĀHY |
| AGX | d2 | accepted | 2 | AĀGH | 2 | XY |
| AG | d2 | accepted | 2 | AĀGH | 3 | AGX, AGY |
| G | d2 | rejected | 2 | AG | 2 | AG |
| A | d1 | accepted | 1 | G | 1 | G |
| ∅ | d1 | accepted | 1 | G | 1 | G |

For the cut {G, A, X} the direct certificate takes four comparisons and the control stream reduces it to two:
X before D and D before Y. This is Figure 2 of the article.

![Minimum certificates for B with and without the control stream](figures/figure-2-boundaries.svg)

The two comparisons are extra confirmations only. The control events and their relations to the others are
part of the extract in both variants; if they had to be introduced for the audit, forming,
transferring and checking them would have a cost of its own.

## Check it

```bash
python checks/run.py --only verify audit criteria
```
