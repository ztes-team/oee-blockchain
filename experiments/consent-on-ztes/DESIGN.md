# X29. Consent under a changing rule, executed on ZTES Minimal: design and expected values

*Study X29 in the team's shared numbering. This design is committed before the system and the program of
the study. Later changes are listed under [Changes](#changes).*

## 1. Question

The paper computes how many confirmations of order the outcome and the ground of a payment need when the
rule changes and consent is revoked or renewed, by enumeration in a finite model. The renewal was executed
only on Fabric, in two cases. Does ZTES Minimal, executing the same contract in **every** order, give the
same activations, outcomes and grounds, and do the counts of the paper follow from the executed records
alone?

## 2. Executions

The system is [`systems/consent-renewal`](../../systems/consent-renewal/DESIGN.md). Each execution starts from an
empty record and invokes `governor`, `consent` and `payment` once per occurrence, in the given order; D is
the one invocation of `payment`.

* **Unknown activation.** Both changes of the rule G < H, two acts of the register, D: 5!/4 = 30 orders for
  `A grant, B revoke` and 30 for `A grant, C grant`.
* **Rule d₂ throughout.** G first, no H, and every position of D among the acts: for `A grant, C grant` with
  A before D (2 orders), for `a grant, b revoke, c grant` with a before D (3), for
  `a grant, c grant, e revoke` (4).

69 executions in all.

## 3. What is read from the record

The activation is the version of `payment/criterion` in force at D and the governing event that carried
it; the outcome is the result of the invocation; the cut is the set of events before D; the required
streams are `governor` and the inputs that the active criterion declares. Q is the activation and the
outcome, B the activation and the cut on the required streams. Nothing is taken from the formulas of the
paper.

## 4. The counts from the records

The program enumerates all partial orders on {G, H, two acts, D} that contain the two chains and, for each
with each of its cuts, finds the least proofs of Q and of B by search over the 16 sets of confirmations, with
the values of Q and B **read from the executed records**.

## 5. Expected values

They are known: the finite checks computed them for the paper. This study is a repetition by execution, not
a test of an open prediction.

* **W1.** In every execution the acts and the changes of the rule are admitted with the same payloads, and
  R2 replays the record.
* **W2.** The activation is d₁, d₂ or d₃ for 0, 1 or 2 governing events before D. Under d₁ the order is
  admitted, under d₃ refused, under d₂ admitted exactly when the last act before D is a grant.
* **W3.** An admitted D adds one event, a refused D none.
* **W4.** 355 partial orders and 997 pairs of an order and a cut, for both registers. With revocation the least
  numbers for Q and for B are 0, 1, 2, 3, 4 in 179, 574, 188, 52, 4 pairs, and Q and B have the same
  sufficient sets in every pair.
* **W5.** With renewal d = 1 in 170 pairs and d = 0 in 827. The supplement of a shortest proof of Q is always 1
  in 104 of the 170, depends on the proof in 60, and is always 0 in 6; by the last act 68, 17, 0 (A) and
  36, 43, 6 (C).
* **W6.** With d₂ throughout, the least numbers for Q and B are 0 and 1 for the renewal; 1 and 1, 2 and 2,
  1 and 1 for the revocation before the renewal; 1, 2, 2, 1 for both goals in the last variant.

## 6. Procedure

`run.py` writes `results.json` and `runs.csv`; `run.py --check` executes everything again and compares.
`tests/test_consent_on_ztes.py` runs the check. ZTES Minimal 0.1.5 is the version of `requirements.txt`.

## Changes

1. *When the program was written.* The criterion also declares the stream `payment` itself, for the free
   number. No payment precedes D in any execution, so this stream is left out of the required streams of §3.
