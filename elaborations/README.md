# Elaborations

These pages accompany *Event Order and the Cost of Auditing Decisions under Evolving
Rules* (EN 0.9). They give complete tables, individual cases and links to the
programs that produced the results. Part numbers beginning with S refer to the
[technical companion](../supplement/README.md). The [manuscript map](../PAPER.md)
retains the earlier numbering. Historical references inside individual elaborations
and registered studies refer to the corresponding manuscript versions.

For Theorem 7C and Lemma 6, see the [full-interval construction](full-interval.md).
The [verification guide](../checks/en-0.9/README.md) covers the finite tests.
The [joint-profile note](../supplement/profiles.md) is a separate extension.

| No. | Elaboration | Article or companion (EN 0.9) | What it adds |
|---|---|---|---|
| 1 | [The payment model and its 355 orders](01-payment-model.md) | S2 | why every order is realisable, how the orders are enumerated, what varies |
| 2 | [Outcome, activation and history](02-outcome-and-history.md) | §5, S2 | costs by outcome, why Q and B share their proofs, the control stream |
| 3 | [What a verifier may know besides the order](03-additional-knowledge.md) | §3, S2 | confirmed admission, the weaker condition H2′, the resolution of time |
| 4 | [Renewal of consent](04-renewal-of-consent.md) | S2 | renewal, revocation, the supplement in all 170 pairs, a known rule of choice |
| 5 | [A change of the rule over the same histories](05-change-of-rule.md) | S2 | the eight rules, the count 2,232 from parity, monotone rules |
| 6 | [The least proof and the comparison of goals](06-least-proof-and-criteria.md) | §§4–6 | checks of Theorems 2 and 3, Lemmas 3 and 4, Propositions 1–6 |
| 7 | [The cost of proving in two steps](07-two-step-cost.md) | §6 | checks of Theorems 4–6 and Propositions 7 and 8, the smallest instances |
| 8 | [Sets of total costs](08-sets-of-costs.md) and [full-interval companion](full-interval.md) | §7, Appendix A.7 | both constructions of Theorem 7, event minima, message counts and the nested families in Theorem 7C |
| 9 | [Executed on ZTES Minimal](09-executed-on-ztes.md) | S3 | the second transfer and the passage, the controls, all 63 subfamilies |
| 10 | [Complexity, disclosure and generalisations](../checks/review-v1.31/README.md), with [1.35](../checks/review-v1.35/README.md), [1.36](../checks/review-v1.36/README.md), [1.38–1.39](../checks/review-v1.38/README.md) and [EN 0.9](../checks/en-0.9/README.md) | §§6, 8, Appendix A.8, S5 | checks related to Theorems 8, 9 and 9′, Propositions 7′, 9″, 12–15 and 12′ and the statements on branches |
| 11 | [A debit under a changing rule](../systems/debit-rule-change/DESIGN.md) | S1 | the design of the system and its record |
| 12 | [Verification on Hyperledger Fabric](../fabric/README.md) | S4 | chaincodes, cases, recordings, verifier; [the reviewer's guide](../fabric/REVIEWING.md) |
| 13 | [Purpose limitation and readiness for audit (X24)](../experiments/purpose-limitation/README.md) | S5 | the registered study |
| 14 | [Blocks for the comparisons on Fabric (X25)](../experiments/fabric-disclosure/README.md) | S4 | positions, blocks and bytes without the read sets; completed and corrected by Elaboration 15 |
| 15 | [What the block of the decision discloses (X28)](../experiments/fabric-read-set/README.md) | S4 | comparisons, block numbers and read sets in the 20 recorded runs |
| 16 | [Consent on ZTES Minimal (X29)](../experiments/consent-on-ztes/README.md) | S2, S3 | the payment model executed in every order, the counts from the records |

## How to read them

The table gives the section of the paper each page belongs to. The page opens with what the paper states and
what it adds. Every table on pages 1–9 is recomputed from the stored results, and compared cell by cell, by
`tests/test_elaborations.py`; the numbers in the text are checked there too. The programs and their
results are in [`checks/`](../checks/README.md).

**Notation.** P is the partial order known from the extract, L(P) its linear extensions
and J the events before decision D in the actual history. The contract identifies the
required events R. The verifier can use comparisons with D from the set of sources Z.
Q combines the activation g and the Boolean verdict F. The historical basis B includes
the activation and all required prefixes.

The minimum certificate sizes are a for Q, b for B and d for B given only the value
of Q as additional information. Γ is the family of all minimum certificates for Q.
For each S ∈ Γ, r(S) counts the fewest additional comparisons that establish B.
The total cost is K(S) = a + r(S). The excess over the minimum audit cost is K(S) − b,
and nⱼ counts shortest messages of excess j. See [Elaboration 8](08-sets-of-costs.md)
for examples and the [full-interval note](full-interval.md) for the local notation of
Lemma 6. Assumption H2 makes every order in L(P) realizable.

### Terms of the paper

The table relates the terminology of the Serbian manuscript (1.40), the English
manuscript (EN 0.9) and the original experiments.

| Serbian text | English text | These pages | Symbol |
|---|---|---|---|
| odluka, pojava, tok | decision, event, stream | the same | D, V |
| izvod | extract: the complete streams and the part of their order that is known | the same | P |
| istorija (ostvariv red) | history, realizable order | realisable order | h ∈ ℋ ⊆ L(P) |
| parcijalni poredak | partial order | order | P |
| presek | cut: the events before the decision | the same | J |
| istorijski osnov, osnov | historical basis, basis | the history the decision rests on, its ground | B |
| aktivacija i ishod | activation and verdict | activation and outcome | Q = (g, F) |
| zahtevani tokovi | required streams | the streams the contract names | R |
| neposredni i pomoćni izvori | direct and auxiliary sources | the same | Z ⊆ R for direct sources only, Z ⊄ R with auxiliary sources |
| potvrda, poređenje, znak | confirmation, comparison, sign | the same | x < D or D < x |
| dokaz za Q, dokaz za B | certificate or evidence set for Q, audit certificate for B | proof of Q, proof of B | S, T |
| najkraći dokaz | minimum certificate, shortest initial message for Q | shortest first proof | S ∈ Γ |
| najmanji dokaz | least certificate, contained in every certificate for the goal | least proof | — |
| dopuna | supplement to an initial message | supplement to a first proof | r(S) counts additional signs |
| cena, ukupna cena, višak | cost, total cost, excess over b | the same | a, b, d; K(S); K(S) − b |
| provera u dva koraka | two-step verification | proving in two steps | K(S) = a + r(S) |
| ograničen na svrhu, spreman za reviziju | purpose-limited, audit-ready | within its purpose, ready for audit | β(S) |

A minimum certificate has the smallest cardinality. An inclusion-minimal certificate
has no sufficient proper subset. A least certificate, when one exists, is the unique
minimum certificate.

**Letters.** The following correspondences apply to the examples and recorded ledgers.
In Lemma 6, O instead denotes the residual set of omitted boundary signs. See
[Elaboration 8](08-sets-of-costs.md#shortest-messages-at-the-minimum-event-count).

| Legacy label (EN 0.8 and 1.40) | Original programs, data and pages 1–9 | What it is |
|---|---|---|
| A, A′, Ā | A, C, B; in the variants with a known activation a, c, b or e | the act that gives consent, its renewal, its revocation |
| z₁, z₂, z₃; p₁, p₂, p₃; t; O | R₁, R₂, R₃; F₁, F₂, F₃; T; O | requests, checks, the first transfer and the override of the second transfer |
| positions 1, 2, 3 with + or − | L, M, H with + or − | the place of D in the second transfer, and the side of O |
| acc₁, acc₂, acc₃ | a, b, c | accounts |

**Limits.** All inputs are synthetic. The enumerations test the model, the statements and the
constructions on small cases; statements for every finite order rest on the proofs in the paper. The
counts describe the cases enumerated and are not estimates of frequencies in real payments.

## Figures

[`figures/figures.py`](figures/figures.py) draws Figures 1–4. Figure 4 uses the stored
results. Figure numbers below identify the original artwork in EN 0.8.
The proof of the cycle criterion is in Appendix A.7 of EN 0.9.

| Figure | Original location (EN 0.8) | What it shows |
|---|---|---|
| [1](figures/figure-1-two-histories.svg) | §1.1 | two histories with the same outcome and different bases |
| [2](figures/figure-2-method.svg) | §3 | what the verifier receives and establishes, and the five steps by which the results were obtained and checked |
| [3](figures/figure-3-boundaries.svg) | §4.3.2 | the boundaries M and N, and the minimum evidence sets for the basis from direct and from all sources |
| [4](figures/figure-4-sets-of-costs.svg) | §4.3.7 | shortest initial messages by total cost for a = b = d = 5 |
