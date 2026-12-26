# Checks of the statements added in manuscript 1.31

*Elaboration 10 of the paper (computational complexity, purpose and audit, generalisations).
[All elaborations](../../elaborations/README.md).*

**`audit_formal.py` tests Theorems 8 and 9 and Propositions 12–15 on every small case, straight from the
definitions of §3.8. It found no violation; the proofs are in the manuscript.**

The program was written during the revision of all proofs that preceded manuscript version 1.31. A
history is reduced to its cut, the set of events before the decision. A set of confirmations proves a
goal when every possible cut that agrees with the actual one on that set gives the goal the same value,
and every cost is a minimum over all sets. Nothing is imported from the other checks.

## Run it

```bash
python checks/review-v1.31/audit_formal.py --check            # everything again, compared with results.json (about 10 s)
python checks/review-v1.31/audit_formal.py --only "Theorem 9" # one part, printed
```

It needs only Python 3.10 or later. Without `--check` it writes [`results.json`](results.json).

## What it checks

| Part | Statement | Cases |
|---|---|---|
| Theorem 8(a) | with auxiliary sources, the least direct proof of B is a least set cover | 119 families of sets over three events |
| Theorem 8(b) | for a nondecreasing rule, the least proof of Q is a least hitting set; the test by the least and greatest agreeing cut | 3,134 rules on up to four events |
| Theorem 8(c) | the reduction from ∃x∀y Ψ(x, y), for Q and, after an independent confirmation of admission, for B | 828 formulas, 415 of them true; for B with 3CNF verdicts the lower bound was known ([Hatami and Maserrat, 2005](../review-v1.38/README.md)) |
| Theorem 8(d) | the dynamic program for additive rules on streams without cross-stream relations equals the exhaustive minimum | 4,000 random instances, 866 of them without a proof |
| Theorem 9 | the reduction from τ(E₁) ≤ τ(E₂): a, b, δ and the least total cost | 68 pairs of labelled graphs with two or three vertices, 54 of them true |
| Proposition 12 | bounds, monotonicity and the value d for a proof that reveals nothing about B beyond Q | every family of cuts of three events, 417,401 proofs of Q |
| Proposition 13 | weighted costs: the direct proof, the bounds and the condition for the least total cost to equal b | 3,384 cases with random weights |
| Proposition 14 | partially ordered histories have exactly the cuts of the linear extensions | 241 orders, 3,305 histories |
| Proposition 15 | the least joint proof for two decisions | 18,150 cases |

Two of the numbers show that a condition is needed rather than that a statement holds. Without the
condition of Proposition 12(b) monotonicity fails in 512 cases, and `results.json` keeps the first
counterexample, the one given after the proof. Without the condition of Proposition 13(c) the least total cost
exceeds b in 55 cases.

Random instances use fixed seeds. The checks test statements and reductions on small cases; they do not
replace the proofs, and they say nothing about membership in a complexity class.
