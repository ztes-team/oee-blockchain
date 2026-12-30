# Elaborations

These pages accompany *Event Order and the Cost of Auditing Decisions under Evolving
Rules*. They give complete tables, individual cases and links to the
programs that produced the results. Part numbers beginning with S refer to the
[technical companion](../supplement/README.md). The [map of the article](../PAPER.md) leads from
each section and statement to its page. Registered designs keep the numbers of the manuscript of their
time, which [`LEGACY-NUMBERS.md`](../LEGACY-NUMBERS.md) translates.

For Theorem 7C and Lemma 6, see the [full-interval construction](full-interval.md).
For Lemma 8 and Theorems 7D and 7E see the [new checks](../checks/en-0.9.17/README.md)
and [companion §S5.5](../supplement/README.md) for the proof at U = 8.
The [verification guide](../checks/en-0.9/README.md) covers the finite tests.
The [notes to the proofs](proof-notes.md) hold remarks and examples that accompany Appendix A and §9.2.
The [joint-profile note](../supplement/profiles.md) is a separate extension.

| No. | Elaboration | Article or companion | What it adds |
|---|---|---|---|
| 1 | [Payment model](01-payment-model.md) | S2.1 | why every order is realizable, how the orders are enumerated, what varies |
| 2 | [Verdict and basis](02-outcome-and-history.md) | §5.2, S2.2 | costs by verdict, why Q and B share their certificates, the control stream |
| 3 | [Additional knowledge](03-additional-knowledge.md) | §3.5, S2.3 | confirmed admission, the weaker condition H2′, the resolution of time |
| 4 | [Renewal of consent](04-renewal-of-consent.md) | S2.4 | renewal, revocation, the supplement in all 170 pairs, a known selection rule |
| 5 | [Rule change](05-change-of-rule.md) | S2.5 | the eight rules, the count 2,232 from parity, monotone rules |
| 6 | [Minimum evidence and comparison of goals](06-least-proof-and-criteria.md) | §§4, 5, 6.1 | checks of Theorems 2 and 3, Lemmas 3 and 4, Propositions 1–6 |
| 7 | [Cost of two-step verification](07-two-step-cost.md) | §§6.2, 6.3 | checks of Theorems 4–6 and Propositions 7 and 8, the smallest instances |
| 8 | [Sets of total costs](08-sets-of-costs.md) and [full-interval companion](full-interval.md) | §7, Appendix A.7 | both constructions of Theorem 7, event minima, message counts and the nested families in Theorem 7C |
| 9 | [Executed on ZTES Minimal](09-executed-on-ztes.md) | S3 | the second transfer and the passage, the controls, all 63 subfamilies |
| 10 | [Complexity and generalizations](../checks/review-v1.31/README.md), with [1.35](../checks/review-v1.35/README.md), [1.36](../checks/review-v1.36/README.md), [1.38–1.39](../checks/review-v1.38/README.md) and [EN 0.9](../checks/en-0.9/README.md) | §§6, 8, Appendix A.8, S5 | checks related to Theorems 8, 9 and 9′, Propositions 7′, 9″, 12–15 and 12′ and the statements on branches |
| 11 | [Debit with a rule change](../systems/debit-rule-change/DESIGN.md) | S3.1 | the design of the system and its record |
| 12 | [Hyperledger Fabric](../fabric/README.md) | S4 | chaincodes, cases, recordings, verifier; [the reviewer's guide](../fabric/REVIEWING.md) |
| 13 | [Purpose and audit (X24)](../experiments/purpose-limitation/README.md) | S5.3 | the registered study |
| 14 | [Blocks needed for comparisons on Fabric (X25)](../experiments/fabric-disclosure/README.md) | S4 | positions, blocks and bytes without the read sets; completed and corrected by Elaboration 15 |
| 15 | [What the decision block reveals (X28)](../experiments/fabric-read-set/README.md) | S4 | comparisons, block numbers and read sets in the 20 recorded runs |
| 16 | [Consent on ZTES Minimal (X29)](../experiments/consent-on-ztes/README.md) | S2.6 | the payment model executed in every order, the counts from the records |
| 17 | [A settlement on ZTES Minimal (X30)](../experiments/settlement-on-ztes/README.md) | §§3.6, 7.2, 9.1 | two shortest certificates whose audits cost three and five comparisons, executed for every cut |
| 18 | [Citations of the rule on ZTES Minimal (X31)](../experiments/citations-on-ztes/README.md) | §§3.6, 7.3 and 9.1, Table 6, companion §S3.8 | audit savings from checked citations and an example attaining the lower bound in Lemma 8(b) |

## How to read them

The table gives the section of the article or companion each page belongs to. The page opens with what that
section states and what the page adds. Every table on pages 1–9 is recomputed from the stored results, and compared cell by cell, by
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
Lemma 6. H2 requires every linear extension in L(P) to be realizable.
To compute these costs, one representative of each realizable cut suffices
because Q, B and the disclosed comparisons depend only on the cut.
[Elaboration 17](../experiments/settlement-on-ztes/README.md) explains the
distinction for the settlement on ZTES. The [restricted examples](../checks/en-0.9.15/README.md)
show how missing cuts can change the event bounds. The [additional example](../checks/en-0.9.16/README.md)
isolates the projection step in Appendix A.7.3 while preserving local witnesses for
each required event at the full cut.

### Terms and letters

These pages use the terms, letters and numbering of the article and the companion. Companion Table S16 lists
the notation.

| Term | Meaning | Symbol |
|---|---|---|
| extract | the complete local streams and the known part of their order | P |
| cut | the events before the decision | J |
| historical basis | the activation and the exact prefixes of the required streams | B |
| certificate for Q, audit certificate | a set of confirmed comparisons that establishes Q, or B | S, T |
| minimum certificate for Q; shortest message | a certificate for Q of the smallest size a; the same certificate when it is sent and may later be supplemented | S ∈ Γ |
| least certificate | a certificate contained in every certificate for the goal | |
| supplement | the comparisons added to S to establish B | r(S) counts them |
| total cost, excess | a + r(S), and its difference from b | K(S), K(S) − b |

A minimum certificate has the smallest cardinality. An inclusion-minimal certificate
has no sufficient proper subset. A least certificate, when one exists, is the unique
minimum certificate.

The original programs, their data and the registered designs were written earlier and keep their own words and
letters. They say *proof* for certificate, *first proof* for initial message, *history* or *ground* for basis, *outcome*
for verdict and *intersection* for cut.

| Article, companion and these pages | Programs, data and registered designs | What it is |
|---|---|---|
| A, A′, Ā | A, C, B; in the variants with a known activation a, c, b or e | the grant of consent, its renewal, its revocation |
| z₁, z₂, z₃; p₁, p₂, p₃; t; O | R1, R2, R3; F1, F2, F3; T; O | requests, checks, the first transfer and the override of the second transfer |
| positions 1, 2, 3 with + or − | L, M, H with + or − | the place of D in the second transfer, and the side of O |
| acc₁, acc₂, acc₃ | a, b, c | accounts |

In Lemma 6 the letter O denotes the residual set of omitted boundary signs. See
[Elaboration 8](08-sets-of-costs.md#shortest-messages-at-the-minimum-event-count).

**Limits.** All inputs are synthetic. The enumerations test the model, the statements and the
constructions on small cases; statements for every finite order rest on the proofs in the article and companion. The
counts describe the cases enumerated and are not estimates of frequencies in real payments.

## Figures

[`figures/figures.py`](figures/figures.py) draws the four figures of the article. Figure 2 is computed from the order,
Figure 3 is read from the stored results, and Figure 4 is computed from all messages of five signs on its 21 data
events.

| Figure | Section of the article | What it shows |
|---|---|---|
| [1](figures/figure-1-two-histories.svg) | §1.1 | the same debit before and after a rule change |
| [2](figures/figure-2-boundaries.svg) | §5.2 | the boundaries M and N, and the minimum certificates for B with and without the control stream |
| [3](figures/figure-3-sets-of-costs.svg) | §7.7 | shortest messages by total cost for a = b = d = 5 |
| [4](figures/figure-4-cycles.svg) | Appendix A.7.4 | why the excess three disappears at a = b = d = 5 |
