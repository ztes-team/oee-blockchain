# Elaboration 4. Renewal of consent

*The paper shows that a renewed consent changes the history without changing the outcome, and
counts what the shortest proofs of the outcome leave open. This page adds every order of the four small
variants, the full division of the 170 pairs and what a known rule of choice would change.
[All elaborations](README.md).*

*Programs: `criteria.py`, `evidence.py`, `extensions.py`, `bounds.py`. Data: `obnova.csv`, `obnova_011.csv`,
`dokazi_011.csv`, `dopune.csv`. Executed in every order on ZTES Minimal
([Elaboration 16](../experiments/consent-on-ztes/README.md)) and on Fabric in cases C2 and C3
([Elaboration 12](../fabric/README.md)); disclosure in [Elaboration 13](../experiments/purpose-limitation/README.md).*

## Four variants with a known activation

Rule d2 is in force throughout. The payee's register holds signed acts for the same order w, and the
contract asks for the last valid consent; the order does not name the act. Acts are admitted regardless of
the outcome of D. In all variants every source is allowed.

* **Renewal.** a gives consent, c renews it without a break. Known: a < c and a < D.
* **Revocation.** b revokes consent between a and c. Known: a < b < c and a < D.
* **Revocation, admission confirmed.** The same, with independent knowledge of correct admission.
* **Equal costs.** After the renewal c, an act e revokes consent. Known: only a < c < e.

<!-- table: variants -->
| Variant | Actual order | Outcome | Least for Q | Least for B | Shortest proofs of B |
|---|---|---|---|---|---|
| Renewal | a D c | admitted | 0 | 1 | c |
| Renewal | a c D | admitted | 0 | 1 | c |
| Revocation | a D b c | admitted | 1 | 1 | b |
| Revocation | a b D c | refused | 2 | 2 | b c |
| Revocation | a b c D | admitted | 1 | 1 | c |
| Revocation, admission confirmed | a D b c | admitted | 0 | 1 | b; c |
| Revocation, admission confirmed | a b c D | admitted | 0 | 1 | b; c |
| Equal costs | D a c e | refused | 1 | 1 | a |
| Equal costs | a D c e | admitted | 2 | 2 | a c |
| Equal costs | a c D e | admitted | 2 | 2 | c e |
| Equal costs | a c e D | refused | 1 | 1 | e |

**Renewal.** In both orders the amount, the balance after the debit and the activation are the same. The
swap of D and c changes the history and keeps Q. The empty set already determines Q; only the comparison of c
with D singles out the cut. H2 holds.

**Revocation.** While D is between b and c, consent is withdrawn, and the three orders give admission,
refusal, admission. By Proposition 1 the proofs of Q and B coincide.

**Admission confirmed.** Only the middle order drops out. All common pairwise relations stay the same, so P⁺ = P.
The two cuts left differ in b and in c, so the position of either act fixes the history: an early admission
is proved by D < b or D < c, a late one by b < D or c < D. The boundary computed from P asks for b in the first
case and for c in the second. The only alternative changes both events, so no witness of (2) changes just the
one required. H2′(V) fails, while the least cost for B stays one. This is why Lemma 3 is stated for every set
of confirmations and not for the least number alone.

**Equal costs.** For the four possible prefixes the outcomes are 0, 1, 1, 0, and the costs for both goals are
1, 2, 2, 1. Yet a < D and D < e prove Q and leave the position of c open. Equal costs for every actual order
are strictly weaker than statement (i) of Proposition 1.

## Renewal with an unknown activation

Now the governing chain G < H of [Elaboration 1](01-payment-model.md) returns, and in the consent chain A < C
the second act renews consent without a break. Under d2 the order may be admitted on A or on C, and the last
act in force is required:

    F(p, s) = (p = 0) or (p = 1 and s ≥ 1).

This is rule 011 of [Elaboration 5](05-change-of-rule.md). Both changes of the register stay possible whatever
the outcome, so the 355 orders and 997 pairs are the same.

Under d2 and a positive outcome, s = 1 and s = 2 are possible. In 85 orders both cuts {G, A} and {G, A, C}
occur; no other histories share a value of Q. In each of the two cuts the known Q leaves only the position of C
open, so d = 1 in 170 pairs and d = 0 in the other 827. In 132 of the 170 the extract also leaves the activation
open.

<!-- table: supplement -->
| Last act in force | r(S) = 1 for every S | r(S) depends on S | r(S) = 0 for every S | Total |
|---|---|---|---|---|
| A, before the renewal | 68 | 17 | 0 | 85 |
| C, after the renewal | 36 | 43 | 6 | 85 |
| Total | 104 | 60 | 6 | 170 |

In each of the 170 pairs the two remaining cuts differ only in C, so a proof of Q determines B exactly when it
contains the comparison of C with D. If it does not, adding that comparison is necessary and sufficient.

* In 104 pairs every shortest proof of Q needs a supplement, and δ = 1.
* In the other 66, δ = 0: in 60 the supplement depends on the proof chosen, in 6 it is zero for every
  shortest proof.
* The 60 pairs belong to 52 orders. In 8 of them the choice matters for both cuts, in 44 for one.

[`dopune.csv`](../checks/supplement-v1.25/dopune.csv) lists for each pair every shortest proof of Q and of B and
the supplement of each.

### Two shortest proofs of the same debit

Let only G < H and A < C be known, and let the actual order be G A C D H. Two shortest proofs of Q are

    S1 = {G < D, D < H, A < D},      S2 = {G < D, D < H, C < D}.

S1 also allows G A D C H, so the verifier must later obtain C < D. S2, through A < C, fixes the whole prefix.
Both least numbers are three and δ = 0, but r(S1) = 1 and r(S2) = 0. If the verifier receives only the answer
"d2, admitted", d = 1. Had the actual order been G A D C H, Q would need three comparisons and B four.

### If the rule of choice were known

Suppose that, in this order, for d2 and a successful debit the issuer must send S2 whenever C < D and S1
otherwise. If the verifier can rely on that duty, receiving S1 already reveals D < C. Such a policy
transmits a further datum and changes the family of possible histories. The table above follows H5 and counts
only what the confirmed comparisons imply.

### When every shortest proof discloses the act

Let G < C < H, A < C and D < H. In the actual order G A C D H, C < D suffices, because G < D and A < D follow
from it; no other single comparison proves both. Still, the longer proof {G < D, A < D} leaves both positions
of C open. The six pairs of the last column therefore do not satisfy the equality of all sufficient sets
in Proposition 1. What it costs to keep the act undisclosed is the subject of
[Elaboration 13](../experiments/purpose-limitation/README.md).

## Check it

```bash
python checks/run.py --only criteria evidence extensions bounds
```
