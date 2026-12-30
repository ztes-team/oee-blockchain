# A settlement for two metering devices under a changing rule: design (step 0)

*Part of [Elaboration 17](../../experiments/settlement-on-ztes/README.md) of the paper.
[All elaborations](../../elaborations/README.md). Tags: [C] epistemic, [ω] ontological, [τ] eschatological.*

**What this system adds.** The example of §7.2 of the article as a system that ZTES Minimal executes: two shortest
certificates of one decision whose audits cost three and five comparisons, never four. The change of the
rule is one event of the same record and passes the same admission as the records of the devices.

## 1. Problem

One order w asks for 30 from an account with a balance of 40, to settle a billing period. Two devices serve the account.
Each records a reading and a signed consent. The receipt of a device lists its two records. The closing of a kind
is entered once both devices have delivered that kind. G puts d₂ in force instead of d₁. D is one judgment of w.

* d₁ needs a free number, cover and the owner's signature.
* d₂ also needs both kinds of record to be complete: the closing is recorded, or the records of both devices are.

## 2. Decomposition into binary relations

    Govern   = { (r, spec(d₂)) : the authority proposes d₂, once }                              ⊆ ℕ × Spec
    Record_x = { (0, the record x) }, for the reading and the consent of each device             ⊆ ℕ × Rec
    Summary  = { ((x, y), the list of x and y) : both recorded }, two receipts and two closings  ⊆ Rec² × Sum
    Settle_d = { ((C, w), w) : w signed and covered on C [, both kinds complete, under d₂] }     ⊆ (Ctx × Ord) × Ord

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] What it proposes | [τ] What it admits | [C] Horizon |
|---|---|---|---|---|
| `governor` | Govern | the event carrying `settlement/criterion.v2` | the proposer is the authority and the version follows the active one | `governor` |
| `reading_1`, `reading_2`, `consent_1`, `consent_2` | Record | the record of the device for the period | that record, once | its own stream |
| `receipt_1`, `receipt_2` | Summary | the list of the two records of the device | that list, once both are recorded | its own stream, the two records |
| `closing_reading`, `closing_consent` | Summary | the list of the two records of the kind | that list, once both are recorded | its own stream, the two records |
| `settlement` | Settle | the order w until it is recorded | v1 (d₁), v2 (d₂) | v1: `settlement`; v2: also the four records and the two closings |

## 4. Design decisions

* **Governance and execution share one law.** `governor` proposes and its criterion admits, as for every other abstraction, and
  G lies in the same record. The position of G relative to D is therefore evidence of the same kind as the position of a reading.
* **The contract is in the declarations.** The streams that the basis B must contain are the inputs that the active criterion
  declares. d₂ declares the closings, because it accepts them in place of the single records, and does not declare the receipts.
* **The closings do not change the verdict.** A closing follows both of its records, so on every realizable cut d₂ accepts exactly
  when the four records are there. Still, an audit has to establish which closings the rule read.
* **Nothing depends on the settlement.** No other abstraction reads `settlement`, so every order that keeps the known relations can be
  executed. This is assumption H2 of the article, here by construction and by execution.
* **A refusal leaves no event.** The step of D is known from the log of the run, as in studies X4 and X29.

## 5. Files

`system.json`, `lib.py`, `abstractions/*`. The system also runs on its own agenda; the study
[X30](../../experiments/settlement-on-ztes/DESIGN.md) executes it for every cut.
