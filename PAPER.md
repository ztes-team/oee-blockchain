# The article and this repository

The article *Event Order and the Cost of Auditing Decisions under Evolving Rules* (manuscript EN 0.9.19)
states the results and gives the proofs, with the full argument for Theorem 7E in companion §S5.5. The [companion](supplement/README.md) contains the payment
applications, the extensions of the model and the tables of notation. This repository holds the programs, the data
and the [elaborations](elaborations/README.md), with the complete tables and single cases. This page connects the
three. The article cites version 8 of the [base paper](https://doi.org/10.5281/zenodo.20474341).

Archived programs, registered designs and recorded cases keep the numbers of earlier manuscripts;
[`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md) translates them.

## By section of the article

| Article | Content | In the companion and here |
|---|---|---|
| §1 | evidence of event order for blockchain communication with limited disclosure, M2M payments as the running example, the three questions, scope and main results, Table 1 and [Figure 1](elaborations/figures/figure-1-two-histories.svg) | Fabric case C1 in [Elaboration 12](fabric/README.md) |
| §2 | related work and the inverse problem (Table 2) | [Li’s fixed branch and the family of shortest certificates](checks/en-0.9.2/fixed-branch.md) (§§2.3 and 9.2) |
| §3 | the model: admission, deterministic replay, the debit contract and the verifier’s extract (the reduct in §3.1), H1–H5 (Table 3), the basis, certificates and their cost; ZTES as the primary tool of analysis (§3.6) | companion S1, S3, S7 and S8; [Elaboration 3](elaborations/03-additional-knowledge.md) for §3.5; [Elaboration 11](systems/debit-rule-change/DESIGN.md) for §3.1; [Elaborations 9](elaborations/09-executed-on-ztes.md), [16](experiments/consent-on-ztes/README.md), [17](experiments/settlement-on-ztes/README.md) and [18](experiments/citations-on-ztes/README.md) for the executions of §3.6 |
| §4 | when a certificate for Q identifies the basis | [Elaborations 5](elaborations/05-change-of-rule.md) and [6](elaborations/06-least-proof-and-criteria.md) |
| §5, Appendices A.1–A.4 | the boundary of an audit certificate and deterministic replay from it (Corollary 3); [Figure 2](elaborations/figures/figure-2-boundaries.svg) | [Elaborations 2](elaborations/02-outcome-and-history.md) and [6](elaborations/06-least-proof-and-criteria.md) |
| §6, Appendices A.5, A.6 | the cost of retaining a certificate, its sharp bounds, confirmed admission | [Elaborations 6](elaborations/06-least-proof-and-criteria.md) and [7](elaborations/07-two-step-cost.md) |
| §7, Appendix A.7 | sets of costs, minimum event counts, independent and linked rule changes (Lemmas 7 and 8) and message counts; Tables 4 and 5, Figures [3](elaborations/figures/figure-3-sets-of-costs.svg) and [4](elaborations/figures/figure-4-cycles.svg) | [Elaboration 8](elaborations/08-sets-of-costs.md), [Elaboration 17](experiments/settlement-on-ztes/README.md) for the settlement of §7.2, the [full-interval construction](elaborations/full-interval.md) and the [profile note](supplement/profiles.md) |
| §7.5, Appendix A.7.8 | cycle constructions and successive minima for U = 8 (Theorems 7D and 7E) | [Construction checks and finite witnesses](checks/en-0.9.17/README.md), companion §S5.5 |
| §8, Appendix A.8 | complexity | [Elaboration 10](checks/review-v1.31/README.md), the [comparison proof](checks/en-0.9/comparison-proof.md) and the [governance adjustment](supplement/governance_dp.py); companion Table S18 |
| §9 | §9.1 draws the consequences for communication under disclosure limits and gives the costs of the executions on ZTES, with Hyperledger Fabric as an illustration ([Table 6](checks/examples/table6.txt), [X31](experiments/citations-on-ztes/README.md) and [study X28](experiments/fabric-read-set/README.md)); §9.2 compares the theorems with the closest earlier results | companion S5; [Elaboration 13](experiments/purpose-limitation/README.md); [comparison with Li (2026)](checks/en-0.9.2/fixed-branch.md), [fixed XYZ under both rules](checks/en-0.9.16/README.md) and the [encoding after Gamba et al.](elaborations/proof-notes.md#11-both-stages-as-one-optimization-problem) for §9.2 |
| §10 | choosing order evidence for later audits | [Direct comparisons and the boundary](checks/en-0.9.15/README.md), [settlement on ZTES](experiments/settlement-on-ztes/README.md) |
| Appendix A | the conventions for constructions and the proofs | the [notes to the proofs](elaborations/proof-notes.md): remarks and examples, a construction of linear size for Theorem 7 |

The article relies on the companion in these places.

| Article | Result of the companion |
|---|---|
| §1.2, scope beyond payments and ledgers with a partial order | Propositions 11 and 14 (S5) |
| §3.6, settlement on ZTES and coverage of cuts | Settlement for two devices (S3.7) and the cut argument of Proposition 14 (S5) |
| §§3.6, 7.3 and 9.1, Table 6 | Checked citations in the payment record (S3.8), including the five-data-event case of Lemma 8(b) |
| §7.5, Appendix A.7.8 | Full argument for Theorem 7E at U = 8 (S5.5) |
| §9.1, purpose limitation, confidential contents and unequal costs | Propositions 12, 12′ and 13 (S5) |
| §9.3, several decisions in a known order | Proposition 15 (S5) |

## By section of the companion

| Companion | Content | Here |
|---|---|---|
| S1 | verifying a debit under an evolving contract; Corollary 3 in the notation of the base paper, Table S4 | [Elaboration 11](systems/debit-rule-change/DESIGN.md); Fabric case C5 |
| S2 | the payment model, Tables S5–S7 | [Elaborations 1](elaborations/01-payment-model.md)–[5](elaborations/05-change-of-rule.md) and [16](experiments/consent-on-ztes/README.md); Fabric cases C2 and C3 |
| S3 | executions on ZTES Minimal, Tables S8–S10, Propositions 10 and 10′ | [Elaborations 9](elaborations/09-executed-on-ztes.md), [11](systems/debit-rule-change/DESIGN.md) and [17](experiments/settlement-on-ztes/README.md) (S3.7); the registered study [X4](experiments/order-evidence/README.md); Fabric cases C4 and C6 |
| S3.8 | checked citations, matched cuts and the two controls | [Elaboration 18](experiments/citations-on-ztes/README.md), [certificate verification](checks/en-0.9.17/verify_X31.py) and [order counts and savings](checks/en-0.9.18/README.md) |
| S4 | executions on Hyperledger Fabric, Table S11 | [Elaborations 12](fabric/README.md) with the [reviewer's guide](fabric/REVIEWING.md), [14](experiments/fabric-disclosure/README.md) and [15](experiments/fabric-read-set/README.md) |
| S5 | scope, limitations and extensions, Table S12, Propositions 11–15 | [Elaborations 10](checks/review-v1.31/README.md) and [13](experiments/purpose-limitation/README.md); the [cold-chain probe](experiments/cold-chain/README.md) is a small example outside payments and outside the article |
| S5.5 | successive minima for the two sets at U = 8 | [Witnesses and incidence tests](checks/en-0.9.17/README.md) |
| S6 | elaborations, programs and domains, Tables S13, S14 and S14A | [Checks](checks/README.md), [validation record](checks/VERIFICATION.md) |
| S7 | relation to the execution calculus, Table S15 | text only |
| S8 | notation, assumptions and complexity, Tables S16–S18 | text only |

## By statement

The general statements rest on the proofs. The programs test them, and the constructions, on finite domains that the
guides specify. The small examples of §§4.3, 5.1, 6.1, 7.3, 7.5 and A.7.3 are recomputed by
[`checks/examples/article.py`](checks/examples/article.py), those of the notes to the proofs by [`notes.py`](checks/examples/notes.py).
[`appendix.py`](checks/examples/appendix.py) builds the constructions of Appendix A from their wording and recomputes their costs
([table](checks/examples/appendix.txt)). The [EN 0.9.15 checks](checks/en-0.9.15/README.md) contrast full and restricted
families of cuts in §7.3 and compare the cuts in study X30 with the possible linear extensions (§3.6).
The [EN 0.9.16 guide](checks/en-0.9.16/README.md) distinguishes the 121-cut example used for
Li’s fixed branch from the 117-cut example that preserves local audit witnesses at the full cut.
Names without a path are run by `python checks/run.py --only NAME`; names marked \* by
`python checks/en-0.9/verify.py NAME`.

| Statement | Programs |
|---|---|
| Theorems 1 and 3, Lemma 3 | `audit` |
| Corollary 3 | no separate program; it follows from Theorem 1, Lemma 2 and the requirements R1 and R2 (§3.1); R2 is checked on every record of studies X29 and X30 |
| Theorem 2, Propositions 1–3, Corollary 2 | `criteria`, `evidence`, `extensions`, `bounds` |
| Proposition 4, Lemma 4 | `evidence`, `extensions`; for §5.3 also [`checks/en-0.9.2/verify.py`](checks/en-0.9.2/verify.py) |
| Propositions 5 and 6 | `extensions`, `bounds` |
| Theorem 4, Proposition 7 | `bounds`, `sharpness` |
| Theorem 5 | `joint_prices`, `cost_sets` |
| Theorem 6, Proposition 8 | `sharpness`, `joint_prices`, `cost_sets` |
| Proposition 7′ | [`checks/review-v1.35`](checks/review-v1.35/README.md) |
| Theorem 7, Propositions 8′, 9 and 9′, Lemma 5 | `cost_sets`, `audit7`, `audit9` |
| Theorem 7′(i), scope of H2 | [Seven and thirteen events, and a restricted family on seven events](checks/en-0.9.15/verify.py), [local witnesses and projection in Appendix A.7.3](checks/en-0.9.16/verify.py) |
| Theorems 7′ and 7″ | `recheck`\*, `checks`\*, `two_blocks`\*, `parity`\*, `families`\* |
| Theorems 7A and 7B | `three`\*, `boolean`\*, `grid`\*, `finite`\*, `verify7b`\* |
| Lemma 7 | [Which costs shift when fixing the activation](checks/en-0.9.16/verify.py), [`checks/examples/changing_rule.py`](checks/examples/changing_rule.py); the settlement with and without an open change of the rule in [study X30](experiments/settlement-on-ztes/README.md) |
| Theorem 7C, Lemma 6 | `python checks/en-0.9/verify.py --interval`; the 81 families of §7.6 by [`checks/en-0.9.2/verify.py`](checks/en-0.9.2/verify.py) |
| Lemma 8 | [Constructions for one open change](checks/en-0.9.17/check_lemma8.py) and [study X31](experiments/citations-on-ztes/README.md) for two open changes |
| Theorem 7D | [Cycle constructions](checks/en-0.9.17/check_7d.py) |
| Theorem 7E | [Minimum covers](checks/en-0.9.17/u8_witnesses.py) and [two incidence tests](checks/en-0.9.17/README.md) |
| Theorem 8(a)–(e), Theorem 9(A) and (B) | [`checks/review-v1.31`](checks/review-v1.31/README.md), [`review-v1.35`](checks/review-v1.35/README.md) and [`review-v1.38`](checks/review-v1.38/README.md); 8(d) with governance by [`supplement/governance_dp.py`](supplement/governance_dp.py) |
| Proposition 9″, Theorem 9(C) | `recheck`\* |
| Theorem 9′ | `worst`\*, `worst_direct`\* |
| Propositions 10 and 10′ (companion) | `cut_families`, `audit10` |
| Propositions 12–15 and 12′ (companion) | [`checks/review-v1.31`](checks/review-v1.31/README.md), [`review-v1.36`](checks/review-v1.36/README.md) and [`review-v1.38`](checks/review-v1.38/README.md) |
| Joint multiplicities, outside the article | `profiles`\*, `criterion`\*, `profile_realizations`\*; the [profile note](supplement/profiles.md) |
