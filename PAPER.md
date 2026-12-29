# The paper and this repository

The English manuscript **EN 0.9.2**, *Event Order and the Cost of Auditing Decisions
under Evolving Rules*, contains the mathematical statements and proofs. The
[companion](supplement/README.md) contains the application studies, technical
extensions and supporting tables. This map preserves the identifiers of the
[EN 0.8 manuscript](#english-manuscript-en-08) and the
[Serbian text](#shared-section-map-and-serbian-version-140) for readers of the archived files.

The Serbian manuscript, version 1.40 (26 December 2026), was titled *Minimal Evidence
of Event Order for Deterministic Agents under Evolving Rules*. Versions through 1.27
were titled *Deterministic Admission and Minimal Evidence of Event Order for M2M
Payments on Blockchains with Evolving Rules*. The manuscript cites version 8 of the
[base paper](https://doi.org/10.5281/zenodo.20474341).

## How the paper and the repository divide the work

[Sixteen numbered elaborations](elaborations/README.md) connect the mathematical
results to the systems, records and original experimental designs. The English
[verification guide](checks/en-0.9/README.md) documents the domains, exclusions,
normalizations and overlaps of the finite tests. See the
[validation record](checks/VERIFICATION.md) for the reproduced outputs.
The archived programs keep their original identifiers for comparison with prior results.

## English manuscript EN 0.9.2

The article retains the EN 0.9 theorem numbering. The manuscript cites the
[EN 0.9 snapshot](https://github.com/ztes-team/oee-blockchain/tree/4c933af117992e0db3b522edc9a951a5c717b7d4)
for the original programs, data and ledgers. The present version supplies
the revised [companion](supplement/README.md) and the additional
[checks for §§2.4, 5.3 and 7.6](checks/en-0.9.2/README.md).

* §§2.1 and 3.7 distinguish replay at known prefixes from recovering unknown
  endpoints, and distinguish a revision in force from one locally available.
  §§3.1 and 9.1 state what the execution substrate and a unit disclosure cost imply.
* §§2.3–2.4 separate robust cores, completion of a fixed certificate and inverse
  realization. The [fixed-branch note](checks/en-0.9.2/fixed-branch.md) gives
  the correspondence with Li (2026), including the empty-certificate convention.
* §§5.3 and 10 specify the witness condition for the boundary test. §6 defines
  the supplement for longer certificates too. The lower bound in Proposition 6(a)
  is for shortest certificates. Appendix A.7.7 cites Theorem 5 for the zero case.
* §§7.3 and 7.6 distinguish the set of costs from the number of messages at each
  cost. The [81 families](checks/en-0.9.2/expected/families.csv) include one
  nested chain at the event minimum. See companion §S6.3.
* §8.1 and companion §S8 treat monotonicity in Theorems 8(b) and 9(A) as
  promised under each activation. For Theorem 8(d), a sign can bound a
  feature from only one side. The complexity claims in 9(C) and 9′ use
  Boolean circuits with an implicit family of shortest certificates.

| Article or note | Result and scope | Supporting material |
|---|---|---|
| §§1–3 | Motivation, prior work, evidence model and assumptions | [Terminology](elaborations/README.md) and companion S1 and S7 |
| §4 | Identifying the historical basis | [Elaboration 6](elaborations/06-least-proof-and-criteria.md) and the [original checks](checks/README.md) |
| §5 | Boundary signs and direct sources | [Elaborations 2 and 6](elaborations/README.md) and the original checks |
| §6 | Two-stage costs, extensions and comparisons between goals | [Elaboration 7](elaborations/07-two-step-cost.md) and [independent reviews](checks/README.md) |
| §7, Appendix A.7 | Theorem 7, Propositions 8′, 9 and 9′. Attainable costs in a single history | [Elaboration 8](elaborations/08-sets-of-costs.md) |
| §7, Appendix A.7 | Theorems 7′ and 7″. Minimum event counts and the cycle criterion | `recheck`, `checks`, `two_blocks`, `parity`, `families` |
| §7, Table 4 | Theorems 7A and 7B. Equal initial and audit costs | `three`, `boolean`, `grid`, `finite`, `verify7b` |
| §7, Table 5 | Lemma 6 and Theorem 7C. All excesses from 0 to U when a < b | [Proof outline and six-event example](elaborations/full-interval.md), `verify.py --interval` |
| §8, Appendix A.8 | Proposition 9″ and Theorems 8, 9 and 9′. Algorithms and complexity | `recheck`, `worst`, `worst_direct`, [governance adjustment](supplement/governance_dp.py), [earlier checks](checks/review-v1.31/README.md), [comparison proof](checks/en-0.9/comparison-proof.md) |
| §§9–10 | Interpretation, limitations and future work | Companion S5 and S7 |
| [Additional profile result](supplement/profiles.md) | Realizability of an entire multiplicity vector | `profiles`, `criterion` and `profile_realizations`, outside the article |

Use `python checks/en-0.9/verify.py` followed by the check names in any row.
The unqualified command runs the EN 0.9 suite. Run `python checks/en-0.9.2/verify.py` separately for the two new reports. The article proves the general
statements. The finite programs evaluate constructions and reductions on explicit domains.

### Companion and records

| Part | Material | Repository entry points |
|---|---|---|
| S1 | Debit and verification | [Debit system](systems/debit-rule-change/DESIGN.md) |
| S2 | Payment orders, knowledge, consent and rule variation | [Elaborations 1–5 and 16](elaborations/README.md), [consent study](experiments/consent-on-ztes/README.md) |
| S3 | Retry and ZTES schedules | [Order evidence](experiments/order-evidence/README.md), [execution cases](elaborations/09-executed-on-ztes.md) |
| S4 | Recorded Fabric executions and disclosure | [Verification](fabric/REVIEWING.md), [read sets](experiments/fabric-read-set/README.md) |
| S5 | Scope and extensions | [Reviews](checks/README.md), [purpose limitation](experiments/purpose-limitation/README.md) |
| S6 | Validation guide | [Checks and domains](checks/en-0.9/README.md), [run record](checks/VERIFICATION.md) |
| S7 | Execution calculus | [System examples](examples/README.md) and the [base paper](https://doi.org/10.5281/zenodo.20474341) |
| S8 | Reference tables | [Elaboration index](elaborations/README.md) |

## Legacy section numbers

The following tables refer to earlier manuscripts. In the historical maps below,
links to executable English checks now point to the maintained EN 0.9 suite.
Original programs, registered designs and experimental records retain their original
numbering. The supplemental material covers the applications and extensions that
previously appeared alongside the theoretical results.

### English manuscript EN 0.8

| Where to look | Question or result | Evidence and code |
|---|---|---|
| §4.3.7, Figure 4, Appendix A.7 | Which total costs can occur together? Theorem 7 and Propositions 8′, 9 and 9′ | [Elaboration 8](elaborations/08-sets-of-costs.md) and [Figure 4](elaborations/figures/figure-4-sets-of-costs.svg) |
| §4.3.7, Appendix A.7, Figure 5 | Theorems 7′ and 7″ on minimum data-event counts, including the 21-event path and the cycle criterion | [Current checks](checks/en-0.9/README.md). Figure 5 in the manuscript illustrates the cycle criterion. |
| §4.3.7, Table 3A, Appendix A.7 | Theorems 7A and 7B on three excesses at a = b. First minimize the event count, then the number of shortest messages. | [Current checks](checks/en-0.9/README.md) |
| §4.3.7, Table 3B, Appendix A.7 | Theorem 7C and Lemma 6 on the full interval at a < b. Sharp bounds and nested families attaining every intermediate message count at the event minimum. | [Full-interval construction](elaborations/full-interval.md) and [Current checks](checks/en-0.9/README.md) |
| §4.3.8, Appendix A.8, Table 18 | Proposition 9″, Theorems 9(C) and 9′. Extension with auxiliary signs, complexity for Boolean circuits, maximum cost and cost variation. | [Current checks](checks/en-0.9/README.md) and [earlier checks](checks/review-v1.31/README.md) |
| §§B.1–B.3, Tables 13, 14 and 14A | Index of elaborations, scope of the finite checks and instructions for reproduction | [Elaborations](elaborations/README.md), [checks](checks/README.md) and [Current verification guide](checks/en-0.9/README.md) |

### Shared section map and Serbian version 1.40

The following table retains the references for version 1.40. For sections expanded in
English, read the corresponding row above alongside the original entry below.

| Manuscript 1.40 | What it states | Where in this repository |
|---|---|---|
| §1.1, Figure 1 | One order, two grounds with the same outcome | [figure](elaborations/figures/figure-1-two-histories.svg); Fabric case C1: [`fabric/cases/C1.json`](fabric/cases/C1.json), chaincode `consent` |
| §3, Figure 2 | The model of the check and the method | [figure](elaborations/figures/figure-2-method.svg) |
| §§3.7, 4.6.3 | What a verifier may know besides the order | [Elaboration 3](elaborations/03-additional-knowledge.md) |
| §§4.1–4.3.4, Figure 3 | Sufficiency of an extract, Theorems 1–3, Propositions 1–6; the example with a control stream (§4.3.2) | [Elaborations 6](elaborations/06-least-proof-and-criteria.md) and [2](elaborations/02-outcome-and-history.md) |
| §§4.3.5, 4.3.6, Appendices A.5–A.7 | The cost of proving in two steps, Theorems 4–6, Propositions 7, 7′ and 8 | [Elaboration 7](elaborations/07-two-step-cost.md); Proposition 7′ in [Elaboration 10](checks/review-v1.35/README.md) |
| §4.3.7, Figure 4, Appendix A.7 | Sets of total costs, Theorem 7, Propositions 8′, 9 and 9′ | [Elaboration 8](elaborations/08-sets-of-costs.md) |
| §4.3.8, Appendix A.8, Table 18 | Computational complexity, Theorems 8 and 9 | [Elaboration 10](checks/review-v1.31/README.md); Theorem 9 under H2 and Theorem 8(a) with every source in [`checks/review-v1.35`](checks/review-v1.35/README.md); the known lower bounds of Theorem 8(c) and the existence of the proofs in Theorem 9 in [`checks/review-v1.38`](checks/review-v1.38/README.md) |
| §4.5, Table 4 | Forming and checking the extract; the same block and a late change of rule | Fabric case C5 |
| §§4.6.1, 4.6.2, Tables 5, 6 | The payment model: 355 orders, 997 pairs | [Elaborations 1](elaborations/01-payment-model.md) and [2](elaborations/02-outcome-and-history.md) |
| §4.6.4, Table 7 | Renewal of consent, the supplement in 170 pairs | [Elaboration 4](elaborations/04-renewal-of-consent.md); Fabric cases C2 and C3 |
| §4.6.5 | A change of the rule over the same histories | [Elaboration 5](elaborations/05-change-of-rule.md) |
| §4.6.6 | The payment model executed on ZTES Minimal in every order | [Elaboration 16](experiments/consent-on-ztes/README.md) (study X29), system [`consent-renewal`](systems/consent-renewal/DESIGN.md) |
| §§3.2, 4.7, Table 8 | The debit contract and a change of rule carried by an event | [Elaboration 11](systems/debit-rule-change/DESIGN.md); Fabric case C6, chaincode `debit` |
| §4.8, Tables 9, 10, Appendix A.9 | Two experiments on ZTES Minimal, Propositions 10 and 10′ | [Elaboration 9](elaborations/09-executed-on-ztes.md); the registered study [X4](experiments/order-evidence/README.md); Fabric case C4 |
| §4.9, Table 11 | Verification on Hyperledger Fabric; what a verifier receives from the ledger | [Elaborations 12](fabric/README.md) (study X23, [guide for reviewers](fabric/REVIEWING.md)) [14](experiments/fabric-disclosure/README.md) (study X25) and [15](experiments/fabric-read-set/README.md) (study X28, which corrects X25) |
| §§1.4, 5.3, Table 12, Proposition 11 | Transfer to other domains | text only; the [cold-chain probe](experiments/cold-chain/README.md) is a small example outside payments, not part of the paper |
| §5.3, Proposition 12 | Purpose limitation and readiness for audit | [Elaborations 13](experiments/purpose-limitation/README.md) (study X24, d = 1) and [10](checks/review-v1.31/README.md); inclusion and the number of bases in [`checks/review-v1.38`](checks/review-v1.38/README.md) |
| §5.3, Proposition 12′ | Checking the ground of a decision without the contents of the events | [`checks/review-v1.36`](checks/review-v1.36/README.md) (Elaboration 10) |
| §5.2 | Branches of a chain and the finality of the block of the decision | [`checks/review-v1.36`](checks/review-v1.36/README.md) (Elaboration 10) |
| §5.4, Propositions 13–15 | Weighted costs, a partial order of admission, several decisions | [Elaboration 10](checks/review-v1.31/README.md) |
| Appendix B, Tables 13, 14 | The list of elaborations; statements, programs and extent of the checks | [`elaborations/README.md`](elaborations/README.md), [`checks/README.md`](checks/README.md) |
| Appendix C, Table 15 | The execution model of the base paper and its use here | text only |
| Appendix D, Tables 16, 17 | Notation; the assumptions of each result | text only |

## Numbers in earlier versions

Frozen material keeps the numbers of the version it was written for: the supplement and its review
(`checks/supplement-v1.25`, `checks/review-v1.25`), the registered designs (`experiments/*/DESIGN.md`,
`fabric/DESIGN.md`), the Fabric cases and chaincodes (`fabric/cases`, `fabric/chaincode`) and the debit
under a changing rule (`systems/debit-rule-change`, §4.8 up to version 1.32). Existing
results retain their identifiers. Since version 1.35, the text following Proposition 12
incorporates Corollary 4 of versions 1.30–1.34.

### Sections

Version 1.40 enters corrections found while the text was translated into English; it changes no number, formula or
theorem. It says what study X28 measured on Fabric (at most one block beyond the block of the decision), limits Theorem 9
under H2 to monotone rules where the introduction summarises it, says that Proposition 12′ uses H2 and lists it so in
Appendix D, describes the 104 pairs of study X24 without the word conflict, and in Appendix A asks the family of sets of
Theorem 8(a) to cover E, gives the empty maximum in Theorem 8(d) a value and calls the second construction of Theorem 7(i)
linear, not smaller.

Versions 1.38 and 1.39 follow the co-authors' remarks on version 1.37 and keep all its numbers. Version 1.39 states that both
lower bounds of Theorem 8(c) follow from a known result (Hatami and Maserrat, 2005, Theorem 4) and what the theorem adds to
it. Version 1.38 states the condition of Proposition 12(b)
in the abstract, tells inclusion from the number of bases in §5.3, and assumes b < ∞ in Theorem 9. Version 1.37 is a copyedit of version 1.36; no statement, number or formula changes.

Version 1.36 keeps every number of version 1.35. It adds Proposition 12′ in §5.3 and, in §§2.3 and 5.2, paragraphs
on payments without a total order and on branches of a chain, three ideas of the first full draft (1.16).

Version 1.35 corrects the paper after an independent review. The account of the execution model in §§3.1, 3.2 and
3.4 moved to Appendix C, and a short §3.1 took its place, so §§3.3, 3.5, 3.6, 3.7, 3.8 and 3.9 became §§3.2–3.7. New
are §4.6.6, Figure 2 (Figures 2 and 3 became 3 and 4), Proposition 7′ and property (vi) in §1.4; Theorem 9 also
holds under H2. The letters changed as listed under [the terms](elaborations/README.md#terms-of-the-paper).
Version 1.34 harmonises the terms of the paper and changes no number
([the terms](elaborations/README.md#terms-of-the-paper)). Version 1.33 explains every claim in one place and
leaves short references elsewhere. The example of §4.6 moved into §4.3.2, so §§4.7–4.10 became §§4.6–4.9,
and §§5.1–5.4 were joined into §§5.1 and 5.2. The five properties of a system, (S1)–(S5) in Proposition
11 of versions 1.30–1.32, are (i)–(v) in §1.4. Version 1.32 joined the subsections of §§4.3 and 4.7 and
moved the proofs of §§4.3.8–4.3.15 and of Proposition 10 to Appendix A. Version 1.28 added §1.4, so §§1.4
and 1.5 of earlier versions became §§1.5 and 1.6. Every other section keeps its number.

| Versions 1.25–1.31 | Version 1.32 | Versions 1.33–1.40 |
|---|---|---|
| 3.1, 3.2, 3.4 | the same | 3.1, 3.2, 3.4; from 1.35 Appendices C.1–C.3, in short 3.1 |
| 3.3; 3.5–3.9 | the same | 3.3; 3.5–3.9; from 1.35 3.2; 3.3–3.7 |
| 4.3.1, 4.3.2, 4.3.3 | 4.3.1 | the same |
| 4.3.4 | 4.3.2 | the same |
| 4.3.5 | 4.3.3 | the same |
| 4.3.6, 4.3.7 | 4.3.4 | the same |
| 4.3.8, 4.3.9, 4.3.10 | 4.3.5, proofs in A.5 | the same |
| 4.3.11, 4.3.12 | 4.3.6, proofs in A.6 | the same |
| 4.3.13, 4.3.14, 4.3.15 | 4.3.7, proofs in A.7 | the same |
| 4.3.16 (from 1.30) | 4.3.8 | the same |
| 4.6 | 4.6 | 4.3.2 |
| 4.7.1, 4.7.2 | 4.7.1; Elaboration 1 | 4.6.1 |
| 4.7.3 | 4.7.2; Elaboration 2 | 4.6.2 |
| 4.7.4, 4.7.5, 4.7.6 | 4.7.3; Elaboration 3 | 4.6.3 |
| 4.7.7, 4.7.9 | 4.7.4; Elaboration 4 | 4.6.4 |
| 4.7.8 | 4.7.5; Elaboration 5 | 4.6.5 |
| 4.8 | 4.8 | 4.7 |
| 4.9, 4.9.1–4.9.4 | 4.9, 4.9.1–4.9.4 | 4.8, 4.8.1–4.8.4 |
| 4.10 (from 1.27) | 4.10 | 4.9 |
| 5.1 | 5.1 | 5.1 |
| 5.2, 5.3, 5.4 | 5.2, 5.3, 5.4 | 5.2, the choice of the first message in 5.1; what repeated earlier sections is removed |
| 5.5 (from 1.28) | 5.5 | 5.3 |
| 5.6 (from 1.31) | 5.6 | 5.4 |
| 5.7 (from 1.31) | 5.7 | 5.5 |
| A.5 (from 1.31) | A.8 | the same |
| B.1, B.2 | Elaborations 1 and 2 | the same |
| B.3–B.6 | Elaboration 6 | the same |
| B.7, B.8 | Elaborations 6 and 7 | the same |
| B.9 | Elaboration 9 | the same |
| B.10 | Elaborations 8 and 9; the proof of Proposition 10 in A.9 | the same |
| B.11 | Elaborations 8 and 9 | the same |
| B.12 (from 1.31) | Elaboration 10 | the same |

### Tables

| 1.25, 1.26 | 1.27 | 1.28–1.31 | 1.32–1.40 | Table |
|---|---|---|---|---|
| 1–6 | 1–6 | 1–6 | 1–6 | unchanged |
| 7 | 7 | 7 | Elaboration 2 | When the history costs more than the outcome |
| 8, 9 | 8, 9 | 8, 9 | Elaboration 3 | Additional knowledge; the weaker condition |
| 10, 11 | 10, 11 | 10, 11 | Elaboration 4 | Renewal and revocation |
| 12 | 12 | 12 | Elaboration 5 | Three tests on 2,840 pairs |
| 13 | 13 | 13 | 7 | Supplement of the shortest proofs of Q in 170 pairs |
| 14 | 14 | 14 | 8 | The trace of the debit under a changing rule |
| 15 | 15 | 15 | 9 | Six cuts of the second transfer |
| 16 | 16 | 16 | 10 | The same 30 transfers under a rule of the scheduler |
| — | 17 | 17 | 11 | Cases executed on Hyperledger Fabric |
| — | — | 18 | 12 | Elements of the model in three domains |
| 17 | 18 | 19 | Elaboration 1 | Procedure of the exhaustive check |
| 18 | 19 | 20 | Elaboration 7 | Four orders that attain the upper bounds at b = 4 |
| 19 | 20 | 21 | Elaboration 7 | The six pairs of extreme costs (Theorem 5) |
| 20 | 21 | 22 | Elaboration 8 | Realisable sets of costs (Theorem 7) |
| 21 | 22 | 23 | Elaboration 9 | The second transfer by the number of admitted cuts |
| — | — | — | 13 | Sections of the paper and their elaborations |
| — | — | — | 14 | Statements, programs and extent of the checks |
| 22 | 23 | 24 | 15 | From the conditions of execution to the check of one debit (Appendix C) |
| — | — | 25 | 16 | Notation (Appendix D) |
| — | — | 26 (from 1.30) | 17 | The assumptions of the main results |
| — | — | 27 (from 1.31) | 18 | Complexity of the least proofs |

### Equations

Up to version 1.31 the order of Theorem 4 was (6) and the formula of Theorem 7 (14). Since version 1.32
they are (A1) and (A2) in Appendix A; (7)–(13) became (6)–(12) and (15) became (13). Equations (1)–(5)
keep their numbers.

## A correction in version 1.31

Version 1.30 said in §4.3.16 that finding a least proof is hard only when the histories are given as a
list, and that monotone rules have a direct formula by Corollary 2. Both were wrong. With auxiliary
sources the least proof of B is already NP-hard when every order allowed by P is realisable (Appendix
A.3), and for monotone rules the least proof of Q is NP-hard as well; Corollary 2 only says when the
proofs of Q and B coincide. Theorem 8 of version 1.31 states each case, and the sentences that repeated
the claim are corrected. No statement of versions up to 1.29, no number and no program was affected.
