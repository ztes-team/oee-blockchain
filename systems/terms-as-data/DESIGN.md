# The same payment with the terms as data: design (step 0)

*Part of study [X31](../../experiments/citations-on-ztes/DESIGN.md) of the paper. [All elaborations](../../elaborations/README.md).
Tags: [C] epistemic, [ω] ontological, [τ] eschatological.*

**What this system adds.** It repeats [`systems/terms`](../terms/DESIGN.md) without a governing event. The terms are published on an
ordinary stream, and one fixed criterion reads them and applies the version in force. The study compares what an audit costs in the two designs.

## 1. Problem

The payment, the parties, their entries and the rules d₁, d₂ and d₃ are those of [`systems/terms`](../terms/DESIGN.md). The events G and H are now two
entries of the stream `terms`, with versions 2 and 3.

## 2. Decomposition into binary relations

    Publish   = { (k, version k + 2) : k = 0, 1, the cited objection is recorded }             ⊆ ℕ × Ver
    Consent_i, Enter                                                                           as in systems/terms
    Pay       = { ((C, w), w) : w covered and what d_(1 + number of versions in C) asks for is in C }  ⊆ (Ctx × Ord) × Ord

## 3. Lifting: the abstractions

| Abstraction | Relation | [ω] What it proposes | [τ] What it admits | [C] Horizon |
|---|---|---|---|---|
| `terms` | Publish | the next version of the terms | that version, if the objection it cites is recorded | `terms`, `objection` |
| `consent_1`, `consent_2` | Consent | the acceptance, with the version it cites | that entry, once, if the cited version is recorded | its own stream, `terms` |
| `consent_3`, `objection`, `notice` | Consent, Enter | as in `systems/terms` | as in `systems/terms` | its own stream |
| `payment` | Pay | the order w until it is recorded | one version: d₁, d₂ or d₃, by the number of published versions | `payment`, `terms` and the five streams |

## 4. Design decisions

* **The rule is an input.** The criterion of `payment` never changes. What governs the decision is read from the prefix at D, like any other datum.
* **A fixed criterion declares everything.** The declaration cannot depend on what the criterion will read, so it lists every stream that
  one of the rules may need, also while d₁ applies.
* **The citations are those of `systems/terms`**, with `terms` as the cited stream in place of `governor`.

## 5. Files

`system.json`, `lib.py`, `abstractions/*`. The library is a copy of that of `systems/terms`.
