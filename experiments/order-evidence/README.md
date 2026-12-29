# Order evidence for one admission: the verdict and its historical basis (X4)

*The registered study behind companion §§S3.2–S3.5; the controls and other tables are in
[Elaboration 9](../../elaborations/09-executed-on-ztes.md).*

A verifier that holds the complete local streams of a record, but not their order, may know the
verdict of a decision and the rule in force, and still not know its historical basis.
This study counts how many confirmations of order ("x before D" or "D before x", for one decision D)
such a verifier needs for two goals: **Q**, the activation in force and the verdict, and **B**, the
historical basis (the activation and the exact prefixes of the streams the contract requires). It
repeats, on the unchanged examples `payment` and `passage/snapshot`, the measurements reported in the
[companion](../../supplement/README.md) of *Event Order and the Cost of Auditing Decisions under Evolving
Rules*. The numbers of the manuscript at the time of registration are its registered predictions.

This page uses the letters of the companion: z, p and t are the requests, the checks and the first transfer,
which the design and the results call R, F and T. The cut of an order is the set of events before D; the design
and the results call it the intersection.

- [`DESIGN.md`](DESIGN.md): the definitions and the predictions, registered before the first run.
- [`run.py`](run.py): executes every order on a new record (a phase-3 step that invokes the
  abstractions in that order), verifies every record by R2, reads the cut of each order
  from its record, and finds every cost by exhaustive search over sets of confirmations.
- [`../../examples`](../../examples/README.md): the two systems it executes, copies of ZTES Minimal
  0.1.5. The study was registered and first run in ZTES Minimal, as its study X4, and moved here
  with its history (DESIGN.md, Changes).

```bash
python experiments/order-evidence/run.py            # a few seconds; writes results/
python experiments/order-evidence/run.py --check    # computes everything again and compares
```

## The two systems

- **Part P, the second transfer** (`examples/payment`). Three requests z₁ < z₂ < z₃ of 50 from one account to another,
  their checks p₁ < p₂ < p₃ (only the first passes), the first transfer t, the override O for the
  second request, and D, the check of the second transfer. The orders are the 168 linear
  extensions of these relations with zᵢ < pᵢ, p₁ < t < D, p₂ < O and p₂ < D. The contract for B requires
  every stream that `transfer` reads.
- **Part S, a rule of the scheduler.** The verifier also knows that D is invoked between z₃ and p₃
  only after O. It holds in 136 of the 168 orders.
- **Part F, every subfamily.** All orders with the same cut agree on every comparison,
  so the six cuts of Part P give 63 nonempty subfamilies and 192 pairs of a subfamily and
  its actual cut.
- **Part N, the circle of the passage** (`examples/passage/snapshot`). Four members report and a
  merge records twelve rounds, in the order of the agenda; D, the one invocation of `passage`, is
  placed after each of the rounds M₃ … M₁₂, and, as a control, after each member report between M₃
  and M₁₂ (46 orders). The contract for B names the merge stream.

## Results

`results/summary.json`; one row per order in `results/payment.json`, `results/scheduling-rule.json`
and `results/snapshot.json`, one per pair in `results/subfamilies.json`. Every prediction holds.

| | Prediction | Result |
|---|---|---|
| P1 | 168 linear extensions, built stepwise and by filtering permutations | 168 both ways, the same |
| P2 | the surrounding events are admitted with the same payloads; R2 verifies every record; 18 events when D is accepted, 17 when rejected | true in all 168 executions; the cut read from each record equals that of its order |
| P3 | D is accepted exactly when O precedes it | 100 accepted, 68 rejected |
| P4 | executions per cut (D < z₃, z₃ < D < p₃, p₃ < D; O before / after D) | 7 / 15, 30 / 32, 63 / 21 |
| P5 | {O} is the only minimum certificate for Q; the minimum certificates for B | a = 1; {O, z₃}, {O, z₃, p₃}, {O, p₃}: b = 2, 3, 2; d = r({O}) = b − 1, K = b |
| P6 | the size of the record revealed; also the number of events before D | a = 0 and b = 1, 2, 1; then b = 0 |
| S1 | the rule removes the 32 rejected orders between z₃ and p₃ | 136 orders generated with the rule, the same as by filtering; 100 accepted, 36 rejected; streams, candidates and verdicts as in Part P |
| S2 | the same 23 relations hold in all 168 and in all 136 orders | 23 and 23, the same; they have 168 linear extensions, so the 136 are not the extensions of any order |
| S3 | the 30 accepted orders between z₃ and p₃ | (a, b, d) = (1, 2, 2); Q needs {O}, B needs {z₃, p₃}; K_min = K_max = 3 = 2b − 1; the other 106 cost b |
| F1 | every shortest message costs more than b in total only with all four end cuts and the actual middle one | 2 of 192 pairs, each (a, b, d) = (1, 2, 2) and K = 3 |
| F2 | pairs by the number of cuts: no excess / excess by choice / excess always | 6/0/0, 30/0/0, 40/20/0, 40/20/0, 24/4/2, 6/0/0; K_max > b in 46 |
| F3 | restoring any one of the 32 excluded orders | b = 3 and K = 3 in all 32 |
| N1 | the same member streams, rounds, activation, candidate and positive verdict; R2 | true in all 46 executions |
| N2 | the first complete round | the third |
| N3 | the verdict needs no confirmation | a = 0 |
| N4 | ten distinct merge prefixes; b = d = r(∅) = K = 1 after M₃ or M₁₂, 2 after M₄ … M₁₁ | the same in the family of 10 and of 46 |

## What it shows

- **One verdict, ten bases.** The merge of the snapshot system makes the passage the same under
  every placement of D: the verdict needs no evidence of order. Its historical basis, the prefix
  of rounds the passage read, is different in each of the ten placements; one confirmation fixes it
  at the two ends and two in between.
- **The initial message matters.** A minimum certificate for Q is not always part of a minimum
  audit certificate. A rule of the scheduler that the verifier knows lowers the cost of a direct audit
  from three comparisons to two, but an auditor that first receives the certificate for Q still needs
  three in all (Part S); the classification of Part F shows that only two of the 192 pairs
  force this.
- **Complete streams are assumed.** Every surrounding event is present, as Lemma 8 of the base paper
  requires of a witness set. With the coordinates of every event (the skeleton) the order is known
  and no confirmation is needed; the study measures what a verifier needs when the contents travel
  without their positions.
