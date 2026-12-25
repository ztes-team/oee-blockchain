# Checks of the statements added in manuscript 1.35

*Part of Elaboration 10 of the paper. [All elaborations](../../elaborations/README.md).*

**`audit_first_proof.py` tests what manuscript 1.35 added or strengthened after an independent review:
Proposition 7′, Theorem 9 under H2, and Theorem 8(a) with every source allowed. It found no violation; the
proofs are in the manuscript.** Nothing is imported from the other checks.

```bash
python checks/review-v1.35/audit_first_proof.py --check     # everything again, compared with results.json (about 2 s)
```

It needs only Python 3.10 or later.

| Part | Statement | Cases |
|---|---|---|
| Proposition 7′ | when the first proof may be t confirmations longer than the shortest, the least total cost does not grow with t, and it is b once t = b − a | 20,000 random families of cuts of up to five events |
| | in construction (ii) of Theorem 7 it stays at b plus the least excess for every t < b − a | all 120 choices of (a, b, d, E) up to b = 4 |
| | in construction (i) with E = {m}, so under H2, it stays at a + d for every t < b − a | all 84 triples with a < b and m > 0 up to b = 8, 33 of them also by search over every set of confirmations |
| Theorem 9 | the reduction from τ(E₁) ≤ τ(E₂) with H2 and a rule that asks for a set of events before D | 20 pairs of graphs with two or three vertices, 14 of them true |
| Theorem 8(a) | the least proof of B is a least cover also when the covered events themselves may be confirmed | 80 families over three events |
| Proposition 12 | an example in which a proof that discloses less about B has an equally long supplement | one chain of four events |

**Why Proposition 7′.** The excess of Theorems 4–7 is defined for a first message that is a *shortest* proof of
Q. The reviewer asked what is left when a longer first message is allowed. The answer is that a partial
allowance can change nothing: the excess can stay whole until the first message may be as long as a
shortest proof of B.
