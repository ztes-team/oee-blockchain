# Consent under a changing rule: design (step 0)

*Part of [Elaboration 16](../../experiments/consent-on-ztes/README.md) of the paper.
[All elaborations](../../elaborations/README.md). Tags: [C] epistemic, [ω] ontological, [τ] eschatological.*

**What this system adds.** The payment model of the paper, with the register of signed consents, as a
system that ZTES Minimal executes. Until now the renewal of consent was executed only on Hyperledger
Fabric (cases C2 and C3). The acts of the register and the two changes of the rule are independent of
the payment, so every order of them can be executed, and the record shows which rule and which act each
judgment used.

## 1. Problem

One order w asks for 30 from account a, whose balance is 40; its number is free and the owner's signature
is valid. The rule changes twice, by governing events: G puts d₂ in force instead of d₁, H puts d₃
instead of d₂. The payee's register holds signed acts for w in a fixed order. D is one judgment of w.

* d₁ needs a valid order: a free number, cover, the owner's signature.
* d₂ also needs an amount of at most 50 and a consent in force: the last act for w is a grant.
* d₃ suspends this kind of payment.

The register comes in four variants, given by the constant ACTS: `A grant, B revoke`; `A grant, C grant`
(a renewal without a break); `a grant, b revoke, c grant`; `a grant, c grant, e revoke`.

## 2. Decomposition into binary relations

    Govern  = { (r, spec(d_{r+1})) : the authority proposes the next version of the rule, r ≤ 2 }    ⊆ ℕ × Spec
    Consent = { (k, ACTS[k]) : the k-th signed act of the register }                                  ⊆ ℕ × Act
    Pay_d   = { ((C, w), w) : w valid on C [, amount(w) ≤ 50, last act for w a grant, under d₂] }     ⊆ (Ctx × Ord) × Ord

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] What it proposes | [τ] What it admits | [C] Horizon |
|---|---|---|---|---|
| `governor` | Govern | the event carrying the next version of `payment/criterion`, v2 then v3 | the proposer is the authority and the version follows the active one | `governor` |
| `consent` | Consent | the next act of ACTS | the act is the next one of the register, signed by the payee | `consent` |
| `payment` | Pay | the order w until it is recorded | v1 (d₁), v2 (d₂), v3 (d₃) | v1 and v3: `payment`; v2: `payment`, `consent` |

## 4. Design decisions

* **The contract is in the declarations.** The streams that the ground B must contain are read from the
  inputs that the active criterion declares, not from a table written for the study: `consent` is an input
  of v2 only.
* **The register does not depend on the payment.** Neither `governor` nor `consent` reads `payment`, so every
  order that keeps G before H and the order of the acts can be executed. This is assumption H2 of the paper,
  here by construction and by execution.
* **The payload names the order, not the act.** Two admitted payments with equal payloads may rest on
  different acts; the act is found only from the position of D in the record.
* **A refusal leaves no event.** The step of D is known from the log of the run, as in study X4.

## 5. Files

`system.json`, `lib.py`, `abstractions/*`. The system also runs on its own agenda to the end stated in
`system.json`; the study [X29](../../experiments/consent-on-ztes/DESIGN.md) executes it in every order.
