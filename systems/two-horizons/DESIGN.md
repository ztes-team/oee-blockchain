# A payment, its partner and its auditors: design (step 0)

*Part of study [X34](../../experiments/two-horizons/DESIGN.md) of the paper. [All elaborations](../../elaborations/README.md).
Tags: [C] epistemic, [ω] ontological, [τ] eschatological.*

**What this system adds.** In the earlier systems of this repository the recipients of the evidence stand outside the record,
and a program computes what they need. Here the partner and the auditors are abstractions. Each waits until its event horizon
suffices for its question.

## 1. Problem

An order w asks for 30. The rule changes once (G), the payee grants consent and renews it (A, C), and the account of the payer
receives 40 and then 20 (K₁, K₂). A statement (S) cites the last entry of each of the three streams. D is one judgment of w.

* d₁ needs a free number, cover and the owner's signature.
* d₂ also needs a consent in force: the last act is a grant.

The partner asks which rule applied and whether it admitted the payment. One auditor also asks which consent was in force. The
other asks for everything the rule had read.

## 2. Decomposition into binary relations

    Govern   = { (0, spec(d₂)) }                                                              ⊆ ℕ × Spec
    Enter    = { (k, the entry k + 1 of the stream) }, for consent and account                 ⊆ ℕ × Ent
    State    = { (C, citations of G, C, K₂) : all three are in C }                             ⊆ Ctx × Ent
    Pay_d    = { ((C, w), (w, the numbers of entries read)) : w valid under d on C }           ⊆ (Ctx × Ord) × Pay
    Disclose = { (k, the comparison k + 1 of the plan) : it is true and its stream permitted } ⊆ ℕ × Cmp
    Find_T   = { (H, t) : every history compatible with the horizon H has T = t }              ⊆ Hor × Val

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] What it proposes | [τ] What it admits | [C] Horizon |
|---|---|---|---|---|
| `governor` | Govern | the event that puts d₂ in force | the proposer is the authority, once | `governor` |
| `consent`, `account` | Enter | the next entry | the next entry of the stream | its own stream |
| `statement` | State | the statement, once its three sources are recorded | that statement, once, with correct citations | `governor`, `consent`, `account`, `statement` |
| `payment` | Pay | w with the numbers of entries it finds in the four streams | v1 (d₁), v2 (d₂), with the correct numbers for the streams they read | v1: `payment`, `account`; v2: also `consent`; the ontology also reads `governor` and `statement` |
| `message`, `supplement` | Disclose | the next comparison of its plan, once the payment is recorded | a true comparison on a permitted stream | `payment`, its own stream |
| `privacy` | Govern | the event that widens the permission of `message` | the proposer is the authority, once | `privacy` |
| `partner` | Find_Q | the value of Q, if all compatible histories agree | a value that every compatible history has | the four streams, `message` |
| `consent_auditor`, `auditor` | Find_T | the value of T, if all compatible histories agree | a value that every compatible history has | the four streams, `message`, `supplement` |

## 4. Design decisions

* **The payment names its reads.** Its payload states how many entries of each stream it found. The issuer derives every true
  comparison from it. Whoever reads the payment itself needs no comparison, and this is how R2 replays it.
* **The horizon is a declaration.** `partner` does not declare `payment` or `supplement`, and the auditors do not declare
  `payment`. What they are told is what `message` and `supplement` have admitted.
* **The permission is in the criterion.** A comparison on another stream is refused and leaves no event. A wider permission is
  the next version of the criterion, put in force by an admitted event of `privacy`.
* **A recipient does not guess.** While two compatible histories differ in the value it asks for, it has no candidate, and the
  invocation is Pending. A later comparison can only remove histories, so a finding never has to be withdrawn.
* **The recipient knows the rule.** It evaluates d₁ and d₂ on the entries it knows, with the functions that the criteria of
  `payment` use.
* **Nothing depends on the payment before D.** The four streams do not read `payment`, so D can stand at any position (H2).

## 5. Files

`system.json`, `lib.py`, `abstractions/*`. The system also runs on its own agenda; the study executes it in the
[registered](../../experiments/two-horizons/DESIGN.md) orders.
