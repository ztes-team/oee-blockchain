# X24. Purpose limitation and readiness for audit: design and predictions

*Registered study X24 in the team's shared numbering. This design and its predictions are written
before any code of the study and before the first run. Later changes are listed under
[Changes](#changes); failed predictions will be reported as they fail. Paper: §§4.7.9, 1.4 and 5.5 and
Table 13 of manuscript 1.29 ([`LEGACY-NUMBERS.md`](../../LEGACY-NUMBERS.md)).*

## 1. Question

A verifier first asks for Q (the activation in force and the outcome) and may later ask for B (the
activation and the exact prefixes the contract names). The paper counts the comparisons each proof
needs. The data minimisation principle (GDPR, Art. 5(1)(b) and (c)) asks a different question: does a
proof of Q disclose more than Q? In the payment model with renewal of consent (rule 011 of the
supplement, Table 13 of the paper), a proof of Q that also settles the position of the renewal C
discloses which consent act was in force, which the purpose Q does not require.

1. For every shortest proof S of Q, is its later cost r(S) exactly the complement of what it discloses
   about B beyond Q?
2. Where every shortest proof of Q discloses B, does a proof of Q that leaves B open exist, and how much
   longer is it?
3. What does it cost to keep the first proof within its purpose, if B is asked for later?

## 2. The model

The model is the one of `checks/supplement-v1.25/bounds.py` (function `table_13`), written again in a
new program without importing it:

* the events A (consent given), C (consent renewed), G and H (two changes of the rule) and the decision
  D; the strict partial orders on these five events that contain A < C and G < H (355 orders);
* for each order P, the cuts: the sets of events before D that P allows (H2: every linear extension is
  realisable);
* on a cut J, g is the number of G and H in J and s the number of A and C in J; B(J) = (g, s) when
  g = 1 and (g, —) otherwise; Q(J) = (g, F) with F true when g = 0, or g = 1 and s ≥ 1;
* a set S of events is a proof of a goal T on the actual cut J when every cut K with K ∩ S = J ∩ S has
  T(K) = T(J) (confirmations "x before D" or "D before x", unit cost, H5).

The pairs (P, J) with d = 1 (B is not fixed once the value of Q is known) are those of Table 13.

## 3. Definitions

For a pair (P, J): a = c_Q and b = c_B, the least sizes of proofs of Q and of B. A proof S of Q
*discloses B* when it is also a proof of B. A *purpose-limited* proof of Q is a proof of Q that is not a
proof of B; a⁰ is the least size of such a proof (∞ if none exists). For a shortest proof S of Q,
r(S) is the least number of further comparisons that make it a proof of B (the supplement of the
paper). The *cost of purpose limitation* is K⁰ − K*, where K* = a + min r(S) over the shortest proofs
of Q, and K⁰ is the least total cost a⁰ + r(S⁰) over purpose-limited proofs S⁰ of Q of size a⁰.

## 4. Predictions

* **P1. The pairs.** Of 997 pairs (P, J) in 355 orders, 170 have d = 1. Classified by the shortest proofs
  of Q: in 104 none discloses B, in 60 some do and some do not, in 6 every one does. By the actual cut:
  68, 17 and 0 for J = {A, G}; 36, 43 and 6 for J = {A, C, G}. (Table 13 and the supplement's README.)
* **P2. Complement.** For every shortest proof S of Q in the 170 pairs, r(S) = 1 − [S discloses B],
  and S discloses B exactly when C ∈ S.
* **P3. Purpose-limited proofs.** a⁰ = a in the 104 and in the 60 pairs; in each of the 6 pairs a
  purpose-limited proof of Q exists and a⁰ = a + 1.
* **P4. Cost of purpose limitation.** K⁰ − K* is 0 in the 104 pairs, 1 in the 60 and 2 in the 6.
* **P5. No room elsewhere.** In the other 827 pairs (d = 0) every proof of Q is a proof of B, so no
  purpose-limited proof exists and nothing beyond Q can be disclosed about B.

A prediction fails if a single pair departs from it.

## 5. Procedure

`run.py` enumerates the orders and cuts, computes a, b, d, a⁰, r(S) for every shortest proof of Q and
the costs K* and K⁰ by exhaustive search over the 16 sets of events, and writes `results.json` and
`pairs.csv` (one row for each of the 170 pairs). It compares its shortest proofs and categories with
`checks/supplement-v1.25/dopune.csv` row by row. `run.py --check` computes everything again and
compares it with the stored results. `tests/test_purpose_limitation.py` runs the check.

## 6. What the study does not show

The disclosure is measured on the possible values of B, not as information in bits, and only in one
model with d ≤ 1. Whether the complement of P2 holds when d > 1 is open; there a proof may disclose part
of B. The study does not assess legal compliance.

## Changes

None yet.
