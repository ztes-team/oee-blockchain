# A payment under terms that change twice, with citations: design (step 0)

*Part of study [X31](../../experiments/citations-on-ztes/DESIGN.md) of the paper. [All elaborations](../../elaborations/README.md).
Tags: [C] epistemic, [ω] ontological, [τ] eschatological.*

**What this system adds.** Consents name the terms they accept, and a change of the rule names the objection it answers. Since
changes of the rule and the entries of the parties pass the same admission into one record, the criterion of each checks its
citation there. An order between rules and data thus becomes part of the record.

## 1. Problem

One order w asks for 30 from an account with a balance of 40, for metered data of three parties. The terms change twice
in the period. The first change G puts d₂ in force. The second party objects to a use of its readings (o). The second
change H puts d₃ in force in answer to the objection. The first party accepts terms 2 (r₁) and the second party terms 3 (r₂). The third party
grants its consent (g₃) and later renews it (r₃). A notice of the period (n) is recorded. D is one judgment of w.

* d₁ needs a free number, cover, the owner's signature and the grant of the third party.
* d₂ needs the same and reads five streams, every entry of which must be signed.
* d₃ also needs the consent of the second party.

## 2. Decomposition into binary relations

    Govern    = { (r, spec(d₂)), (r + 1, spec(d₃)) : the cited objection is recorded }         ⊆ ℕ × Spec
    Consent_i = { ((x, C), entry of party i) : every cited change is in C }, i = 1, 2          ⊆ Rec × Ent
    Consent_3 = { (k, the entry k + 1 of the third party) : k = 0, 1 }                         ⊆ ℕ × Ent
    Enter     = { (0, the objection) }, { (0, the notice) }                                    ⊆ ℕ × Ent
    Pay_d     = { ((C, w), w) : w covered and what d asks for is in C }                        ⊆ (Ctx × Ord) × Ord

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] What it proposes | [τ] What it admits | [C] Horizon |
|---|---|---|---|---|
| `governor` | Govern | the event carrying the next version of the payment criterion | the proposer is the authority, the version follows the active one, and the objection it cites is recorded | `governor`, `objection` |
| `consent_1`, `consent_2` | Consent | the acceptance, with the change of the terms it cites | that entry, once, if the cited change is recorded | its own stream, `governor` |
| `consent_3` | Consent | the grant, then the renewal | the next entry of the stream | its own stream |
| `objection`, `notice` | Enter | the entry | that entry, once | its own stream |
| `payment` | Pay | the order w until it is recorded | v1 (d₁), v2 (d₂), v3 (d₃) | v1: `payment`, `consent_3`; v2, v3: also `consent_1`, `consent_2`, `objection`, `notice` |

## 4. Design decisions

* **A citation is checked, not trusted.** It names a stream and a number. The criterion admits the citing entry only if that many
  entries of the cited stream are in the record. The proposal does not wait for the source, so an entry that comes too early
  is proposed, refused and leaves no event.
* **The same check runs in both directions.** A consent cites a change of the rule, and a change of the rule cites an objection. Nothing in
  the admission law distinguishes the two.
* **The variant without citations is this system with empty lists of citations.** Then there is nothing to check, and every order of
  the streams can occur. The study changes only the constants `R1`, `R2` and `ANSWERS`.
* **The contract is in the declarations.** The streams that the basis B must contain are the inputs that the active criterion declares.
* **Nothing depends on the payment.** No other abstraction reads `payment`, so D can stand anywhere.

## 5. Files

`system.json`, `lib.py`, `abstractions/*`. The system also runs on its own agenda; the study executes it in the
[registered](../../experiments/citations-on-ztes/DESIGN.md) orders.
