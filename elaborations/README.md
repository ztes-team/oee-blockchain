# Elaborations

**The paper states every definition, result and proof, and describes each model and experiment with
its main numbers. The pages listed here hold the rest: complete tables, single cases, the arguments
behind them and the programs that produce them.**

The paper is *Minimal Evidence of Event Order for Deterministic Agents under Evolving Rules* (in
preparation, in Serbian, where an elaboration is a *razrada*). It refers to these pages by number, for
example "Razrada 4". The numbers are stable: they stay the same when sections and tables of the paper
are renumbered. Table 13 of the paper is this list; [`PAPER.md`](../PAPER.md) maps the sections and
tables of every version.

| No. | Elaboration | Paper (1.39) | What it adds |
|---|---|---|---|
| 1 | [The payment model and its 355 orders](01-payment-model.md) | §4.6.1 | why every order is realisable, how the orders are enumerated, what varies |
| 2 | [Outcome, activation and history](02-outcome-and-history.md) | §§4.3.2, 4.6.2 | costs by outcome, why Q and B share their proofs, the control stream |
| 3 | [What a verifier may know besides the order](03-additional-knowledge.md) | §§3.7, 4.6.3 | confirmed admission, the weaker condition H2′, the resolution of time |
| 4 | [Renewal of consent](04-renewal-of-consent.md) | §4.6.4 | renewal, revocation, the supplement in all 170 pairs, a known rule of choice |
| 5 | [A change of the rule over the same histories](05-change-of-rule.md) | §4.6.5 | the eight rules, the count 2,232 from parity, monotone rules |
| 6 | [The least proof and the comparison of goals](06-least-proof-and-criteria.md) | §§4.1–4.3.4 | checks of Theorems 2 and 3, Lemmas 3 and 4, Propositions 1–6 |
| 7 | [The cost of proving in two steps](07-two-step-cost.md) | §§4.3.5, 4.3.6 | checks of Theorems 4–6 and Propositions 7 and 8, the smallest instances |
| 8 | [Sets of total costs](08-sets-of-costs.md) | §4.3.7 | how many sets there are, both constructions of Theorem 7, chains |
| 9 | [Executed on ZTES Minimal](09-executed-on-ztes.md) | §4.8 | the second transfer and the passage, the controls, all 63 subfamilies |
| 10 | [Complexity, disclosure and generalisations](../checks/review-v1.31/README.md), with the statements added in [1.35](../checks/review-v1.35/README.md) and [1.36](../checks/review-v1.36/README.md) and changed in [1.38 and 1.39](../checks/review-v1.38/README.md) | §§4.3.5, 4.3.8, 5.2–5.4 | checks of Theorems 8 and 9, of Propositions 7′, 12–15 and 12′ and of the statements on branches |
| 11 | [A debit under a changing rule](../systems/debit-rule-change/DESIGN.md) | §4.7 | the design of the system and its record |
| 12 | [Verification on Hyperledger Fabric](../fabric/README.md) | §4.9 | chaincodes, cases, recordings, verifier; [the reviewer's guide](../fabric/REVIEWING.md) |
| 13 | [Purpose limitation and readiness for audit (X24)](../experiments/purpose-limitation/README.md) | §5.3 | the registered study |
| 14 | [Blocks for the comparisons on Fabric (X25)](../experiments/fabric-disclosure/README.md) | §4.9 | positions, blocks and bytes without the read sets; completed and corrected by Elaboration 15 |
| 15 | [What the block of the decision discloses (X28)](../experiments/fabric-read-set/README.md) | §4.9 | comparisons, block numbers and read sets in the 20 recorded runs |
| 16 | [Consent on ZTES Minimal (X29)](../experiments/consent-on-ztes/README.md) | §4.6.6 | the payment model executed in every order, the counts from the records |

## How to read them

The table gives the section of the paper each page belongs to. The page opens with what the paper states and
what it adds. Every table on pages 1–9 is recomputed from the stored results, and compared cell by cell, by
`tests/test_elaborations.py`; the numbers in the text are checked there too. The programs and their
results are in [`checks/`](../checks/README.md).

**Notation.** D is one decision. The cut J is the set of events admitted before D. P is the order known
from the extract, L(P) all its linear extensions. The activation g is the last governing event before D,
F the outcome, Q = (g, F). B is the history the decision rests on: the activation and the prefixes of the
streams the contract names. A confirmation is a comparison of one event with D; Z is the set of events
whose comparison may be used, R the set of events the contract names. The cost of a goal is the least
number of confirmations that prove it: a for Q, b for B, d for B once the value of Q is known. r(S) is the
least supplement of a proof S of Q to a proof of B, and K(S) = a + r(S). H1–H5 are the assumptions of
the paper; H2 says that every order in L(P) is realisable.

### Terms of the paper

The frozen Serbian text (version 1.39) is being translated into English. The table gives the terms of both texts and
the words these pages have used so far. The figures already use the words of the English text.

| Serbian text | English text | These pages | Symbol |
|---|---|---|---|
| odluka, pojava, tok | decision, event, stream | the same | D, V |
| izvod | extract: the complete streams and the part of their order that is known | the same | P |
| istorija (ostvariv red) | history, realizable order | realisable order | h ∈ ℋ ⊆ L(P) |
| parcijalni poredak | partial order | order | P |
| presek | cut: the events before the decision | the same | J |
| istorijski osnov, osnov | historical basis, basis | the history the decision rests on, its ground | B |
| aktivacija i ishod | activation and outcome | the same | Q = (g, F) |
| zahtevani tokovi | required streams | the streams the contract names | R |
| neposredni i pomoćni izvori | direct and auxiliary sources | the same | Z = R; Z ⊄ R |
| potvrda, poređenje, znak | confirmation, comparison, sign | the same | x < D or D < x |
| dokaz za Q, dokaz za B | evidence set for Q, for B | proof of Q, of B | S, T |
| najkraći dokaz, najmanji dokaz | minimum evidence set | shortest proof, least proof | Γ |
| dopuna | supplement of a first evidence set | supplement of a first proof | r(S) |
| cena, ukupna cena, višak | cost, total cost, excess over b | the same | a, b, d; K(S); K(S) − b |
| provera u dva koraka | two-step verification | proving in two steps | K(S) = a + r(S) |
| ograničen na svrhu, spreman za reviziju | purpose-limited, audit-ready | within its purpose, ready for audit | β(S) |

In the English text "proof" is only a mathematical proof, and "evidence" is what the issuer sends to the verifier.

**Letters.** Since version 1.35 the paper gives every letter one meaning. The programs, their data, the recorded ledgers
and the older pages keep their letters; the two sets correspond as follows.

| Paper (1.39) | Programs, data and pages 1–9 | What it is |
|---|---|---|
| A, A′, Ā | A, C, B; in the variants with a known activation a, c, b or e | the act that gives consent, its renewal, its revocation |
| z₁, z₂, z₃; p₁, p₂, p₃; t; O | R₁, R₂, R₃; F₁, F₂, F₃; T; O | requests, checks, the first transfer and the override of the second transfer |
| positions 1, 2, 3 with + or − | L, M, H with + or − | the place of D in the second transfer, and the side of O |
| acc₁, acc₂, acc₃ | a, b, c | accounts |

**Limits.** All inputs are synthetic. The enumerations test the model, the statements and the
constructions on small cases; statements for every finite order rest on the proofs in the paper. The
counts describe the cases enumerated and are not estimates of frequencies in real payments.

## Figures

The four figures of the paper are drawn by [`figures/figures.py`](figures/figures.py); the fourth reads
its numbers from the stored results.

| Figure | Paper (1.39) | What it shows |
|---|---|---|
| [1](figures/figure-1-two-histories.svg) | §1.1 | two histories with the same outcome and different bases |
| [2](figures/figure-2-method.svg) | §3 | what the verifier receives and establishes, and the five steps by which the results were obtained and checked |
| [3](figures/figure-3-boundaries.svg) | §4.3.2 | the boundaries M and N, and the minimum evidence sets for the basis from direct and from all sources |
| [4](figures/figure-4-sets-of-costs.svg) | §4.3.7 | the number of minimum first evidence sets by total cost, for a = b = d = 5 |
