# A debit under a changing rule: design (step 0)

*Paper: §4.8, Table 14. Status: design only; the system is not written yet. Tags: [C] epistemic,
[ω] ontological, [τ] eschatological.*

**What this system adds.** The complete example of §4.8 of the paper as a system that ZTES Minimal
executes: a payment agent debits account a under rule d1, a repeated number is refused, the rule is
changed to d2 by a governing event, an order without cover is refused and reported, and after a new
credit the same order is admitted. The record shows which rule judged each debit; the refused attempts
leave no event of their own.

## 1. Problem

Account a starts at 0. An authorized credit of 100 arrives. The payment agent P submits, in order:
number 1, 60 to b; number 1 again, 30 to c; then, after the rule changes, number 2, 30 to c, and
number 3, 20 to b. Every order carries the signatures of the owner and of the recipient. Under d1 a
debit needs a free number, cover and the owner's signature; the recipient's signature is allowed but
not required. d2 adds a limit of 50 and requires the recipient's signature. A refused order for lack of
cover is reported, with the attempt and the prefix on which it was judged. Agent S then initiates an
authorized credit of 50, and P submits number 3 again.

## 2. Decomposition into binary relations

    Credit    = { (k, CR[k]) : CR[k] authorized, its trigger in C }                      ⊆ ℕ × Cred
    Govern    = { (r, spec(d₂)) : the authority proposes d₂ once a debit is recorded }        ⊆ ℕ × Spec
    Debit_d   = { ((C, w), w) : w ∈ O current, key (a, no(w)) free, balance(C) ≥ amount(w),
                               sig_owner(w) [, amount(w) ≤ 50, sig_recipient(w) under d₂] } ⊆ (Ctx × Ord) × Ord
    Report    = { ((C, w), (w, n, cover)) : w refused on Cⁿ for lack of cover, not yet reported } ⊆ (Ctx × Ord) × Rep

The payload of a debit names the order, not the rule: two debits with equal payloads may have been
judged by different rules. The rule is read from the record, as the version active at the debit.

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] Ontology: what it proposes | [τ] Criterion: what it admits | [C] Horizon |
|---|---|---|---|---|
| `credit` | Credit | the next credit of CR whose trigger holds (the first at once, the second after a recorded report) | the credit is in the list of authorized credits AUTHC, in order | `credit`, `diagnosis` |
| `governor` | Govern | once a debit is recorded and d₂ is not yet active: a candidate carrying `debit/criterion.v2` | the proposer is the governing authority GOV and the carried version follows the active one | `governor`, `debit` |
| `debit` | Debit | the current order of P: the first order of O for the active regime that is not yet recorded | v1 (d₁): free number, cover, owner's signature; v2 (d₂): also amount ≤ 50 and recipient's signature | `debit`, `credit` |
| `diagnosis` | Report | for the current order, when it fails for lack of cover and is not yet reported: the order, the prefix length n and the reason | the order is the current one, its number is free, the balance on Cⁿ is below its amount, no earlier report names it | `diagnosis`, `debit`, `credit` |

Each order of O names the regime in which P submits it: the first two under d₁, the last two under
d₂. The repeated number 1 therefore expires with d₁, as in the paper, where P moves on to number 2.

## 4. Design decisions and what they illustrate

* **The rule is a version in the record (R1).** d₁ is `debit/criterion.v1`, recorded in phase 1. d₂ is
  `debit/criterion.v2`, carried by an event of `governor` and admitted by the criterion in force for
  governance, as in the paper, where the earlier governing criterion approves the change. The
  ontology o₁ stays: the change is in the criterion only.
* **Proposing is not admitting.** `debit` proposes each order of P; only the active criterion decides.
  Number 1 for 30 has cover and both signatures and is refused solely because the key (a, 1) is taken.
  Number 3 for 20 is refused under d₂ for lack of cover, and the number stays free.
* **A refusal leaves no event.** The two refused attempts appear in the run log and in the counts of
  outcomes, not in C. The report of `diagnosis` is the only evidence of the second refusal in the
  record; it names the attempt and the prefix on which the order fails. Whether the refused invocation
  of `debit` came before or after the report on the same prefix is not recorded, because no refusal is.
* **Waiting and a new attempt.** After the refusal `debit` leaves the agenda. The credit of 50 adds an
  event to its horizon, `debit` is evaluated again, and number 3 is admitted: a new judgment on a new
  prefix, not a retry of the old one.
* **The duplicate stays refused under d₁.** The repeated number is submitted under d₁ only; when d₂
  becomes active, P's current order is number 2.

## 5. Plan

Phase 1, phase 2, phase 3 until terminal, then one KPI step.

## 6. Expected end

The subsequence of the record that Table 14 shows, in order:

| Table 14 | Event in C | Balance of a |
|---|---|---|
| e₁ | `debit/criterion.v1` (d₁), phase 1 | 0 |
| e₂ | `debit/ontology.v1` (o₁), phase 2, bound to d₁ | 0 |
| e₃ | `credit`: 100 to a, by the authority | 100 |
| e₄ | `debit`: number 1, 60 to b, judged by d₁ | 40 |
| — | `debit` refuses number 1, 30 to c (the key is taken) | 40 |
| e₅ | `governor`: the event carrying `debit/criterion.v2` (d₂) | 40 |
| e₆ | `debit`: number 2, 30 to c, judged by d₂ | 10 |
| — | `debit` refuses number 3, 20 to b (no cover) | 10 |
| e₇ | `diagnosis`: the report naming number 3 and its prefix | 10 |
| e₈ | `credit`: 50 to a, initiated by S | 60 |
| e₉ | `debit`: number 3, 20 to b, judged by d₂ | 40 |

At the end `debit` waits with no order left, `credit` waits with no credit left, `governor` and
`diagnosis` wait. Outcomes of `debit`: three admitted, two refused. R2 replays the record. The other
specification events of phases 1 and 2 precede e₃; their number, and the total count of events, are
fixed in `system.json` when the system is written.

**Checks of the cause (§4.8).** Judged on the same inputs, a balance of 100, number 1 free and both
signatures valid, d₁ admits 60 and d₂ refuses it only for the limit of 50. For e₆, with both signatures
and a balance of 40, both versions admit; without the recipient's signature they differ. The tests
judge both versions of the criterion on these constructed prefixes.

**What S can prove.** The credit on account c shows that the debit was recorded. That d₂ judged e₆
needs evidence that e₅ was admitted before the decision and no later change of the rule came before
it; with the governing stream through e₉ confirmed, the comparison of e₅ with the judgment of e₆ is the
only further evidence needed. A later step computes this with the method of the order-evidence study.

## 7. Files (planned)

```
system.json                                    types Credit, Order, Report; constants CR, AUTHC, O, GOV; bindings; expect
DESIGN.md
abstractions/credit/{criterion, ontology}.v1.json
abstractions/governor/{criterion, ontology}.v1.json      the ontology carries debit/criterion.v2
abstractions/debit/{criterion.v1, criterion.v2, ontology.v1}.json
abstractions/diagnosis/{criterion, ontology}.v1.json
```

If ZTES Minimal requires the ontology to be bound again to d₂, `governor` carries `debit/ontology.v2`
with the body of o₁, and the change is recorded below.

## Changes

None yet.
