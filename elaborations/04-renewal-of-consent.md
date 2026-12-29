# Elaboration 4. Renewal of consent

*Companion §S2.4 shows that a renewed consent changes the basis without changing the verdict, and
counts what the shortest messages for Q leave open. This page adds every order of the four small
variants, the full division of the 170 pairs and what a known selection rule would change.
[All elaborations](README.md).*

*Programs: `criteria.py`, `evidence.py`, `extensions.py`, `bounds.py`. Data: `obnova.csv`, `obnova_011.csv`,
`dokazi_011.csv`, `dopune.csv`. Executed in every order on ZTES Minimal
([Elaboration 16](../experiments/consent-on-ztes/README.md)) and on Fabric in cases C2 and C3
([Elaboration 12](../fabric/README.md)); disclosure in [Elaboration 13](../experiments/purpose-limitation/README.md).
The data write a, c and b or e for A, A′ and Ā in the four variants, and C for A′ in the 170 pairs.*

## Four variants with a known activation

Rule d2 is in force throughout. The payee's registry holds signed records for the same instruction w, and the
contract asks for the latest valid consent. The instruction does not name the record. Records are admitted
regardless of the verdict at D. In all variants every source is allowed.

* **Renewal.** A grants consent and A′ renews it without interruption. Known: A < A′ and A < D.
* **Revocation.** Ā revokes consent between A and A′. Known: A < Ā < A′ and A < D.
* **Revocation, admission confirmed.** The same, with independent confirmation of correct admission.
* **Equal costs.** Ā revokes consent after the renewal A′. Known: only A < A′ < Ā.

<!-- table: variants -->
| Variant | Actual order | Verdict | Minimum for Q | Minimum for B | Minimum certificates for B |
|---|---|---|---|---|---|
| Renewal | A D A′ | accepted | 0 | 1 | A′ |
| Renewal | A A′ D | accepted | 0 | 1 | A′ |
| Revocation | A D Ā A′ | accepted | 1 | 1 | Ā |
| Revocation | A Ā D A′ | rejected | 2 | 2 | Ā A′ |
| Revocation | A Ā A′ D | accepted | 1 | 1 | A′ |
| Revocation, admission confirmed | A D Ā A′ | accepted | 0 | 1 | Ā; A′ |
| Revocation, admission confirmed | A Ā A′ D | accepted | 0 | 1 | Ā; A′ |
| Equal costs | D A A′ Ā | rejected | 1 | 1 | A |
| Equal costs | A D A′ Ā | accepted | 2 | 2 | A A′ |
| Equal costs | A A′ D Ā | accepted | 2 | 2 | A′ Ā |
| Equal costs | A A′ Ā D | rejected | 1 | 1 | Ā |

**Renewal.** In both orders the amount, the balance after the debit and the activation are the same. The
swap of D and A′ changes the basis and keeps Q. The empty set already determines Q, and only the comparison of A′
with D singles out the cut. H2 holds.

**Revocation.** While D is between Ā and A′, consent is withdrawn, and the three orders give acceptance,
rejection and acceptance. By Proposition 1 the certificates for Q and B coincide.

**Admission confirmed.** Only the middle order drops out. All common pairwise relations stay the same, so P⁺ = P.
The two cuts left differ in Ā and in A′, so the position of either record fixes the basis: an early admission
is certified by D < Ā or D < A′, a late one by Ā < D or A′ < D. The boundary computed from P asks for Ā in the first
case and for A′ in the second. The only alternative changes both events, so no witness of (2) changes just the
one required. H2′(V) fails, while the minimum cost for B stays one. This is why Lemma 3 is stated for every set
of confirmations and not for the minimum alone.

**Equal costs.** For the four possible prefixes the verdicts are 0, 1, 1, 0, and the costs for both goals are
1, 2, 2, 1. Yet A < D and D < Ā certify Q and leave the position of A′ open. Equal costs for every actual order
are strictly weaker than condition (i) of Proposition 1.

## Renewal with an unknown activation

Now the governance chain G < H of [Elaboration 1](01-payment-model.md) returns, and in the consent chain A < A′
the second record renews consent without interruption. Under d2 either record can support acceptance, and the
contract requires the latest one in force:

    F(p, s) = (p = 0) or (p = 1 and s ≥ 1).

This is rule 011 of [Elaboration 5](05-change-of-rule.md). Both changes of the registry stay possible whatever
the verdict, so the 355 partial orders and 997 pairs are the same.

Under d2 and a positive verdict, s = 1 and s = 2 are possible. In 85 orders both cuts {G, A} and {G, A, A′}
occur, and no other bases share a value of Q. In each of the two cuts the known Q leaves only the position of A′
open, so d = 1 in 170 pairs and d = 0 in the other 827. In 132 of the 170 the extract also leaves the activation
open.

This is companion Table S7.

<!-- table: supplement -->
| Latest consent record | r(S) = 1 for every S | r(S) depends on S | r(S) = 0 for every S | Total |
|---|---|---|---|---|
| A, before the renewal | 68 | 17 | 0 | 85 |
| A′, after the renewal | 36 | 43 | 6 | 85 |
| Total | 104 | 60 | 6 | 170 |

In each of the 170 pairs the two remaining cuts differ only in A′, so a certificate for Q determines B exactly when it
contains the comparison of A′ with D. If it does not, adding that comparison is necessary and sufficient.

* In 104 pairs every shortest message for Q needs a supplement, and δ = 1.
* In the other 66, δ = 0: in 60 the supplement depends on the message chosen, and in 6 it is zero for every
  shortest message.
* The 60 pairs belong to 52 orders. In 8 of them the choice matters for both cuts, in 44 for one.

[`dopune.csv`](../checks/supplement-v1.25/dopune.csv) lists for each pair every minimum certificate for Q and of B and
the supplement of each.

### Two shortest messages for one debit

Let only G < H and A < A′ be known, and let the actual order be G A A′ D H. The two shortest messages are

    S₁ = {G < D, D < H, A < D},      S₂ = {G < D, D < H, A′ < D}.

S₁ also allows G A D A′ H, so the auditor must later obtain A′ < D. S₂, through A < A′, fixes the whole prefix.
Here a = b = 3 and δ = 0, but r(S₁) = 1 and r(S₂) = 0. If the auditor receives only the answer
"d2, accepted", d = 1. Had the actual order been G A D A′ H, Q would need three comparisons and B four.

### If the selection rule were known

Suppose that, in this order, for d2 and an accepted debit the issuer must send S₂ whenever A′ < D and S₁
otherwise. If the verifier can rely on that duty, receiving S₁ already reveals D < A′. Such a policy
conveys further information and changes the family of possible histories. The table above follows H5 and counts
only what the confirmed comparisons imply.

### When every shortest message identifies the consent record

Let G < A′ < H, A < A′ and D < H. In the actual order G A A′ D H, A′ < D suffices, because G < D and A < D follow
from it. No other single comparison certifies both. Still, the longer certificate {G < D, A < D} leaves both positions
of A′ open. The six pairs of the last column therefore do not satisfy the equality of all sufficient sets
in Proposition 1. What it costs to keep the record undisclosed is the subject of
[Elaboration 13](../experiments/purpose-limitation/README.md).

## Check it

```bash
python checks/run.py --only criteria evidence extensions bounds
```
