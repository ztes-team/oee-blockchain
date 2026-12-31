# The article and this repository

This page leads from a section or statement of the article to the place in this repository that supports it. It follows
manuscript EN 0.9.29 of *Event Order and the Cost of Auditing Decisions under Evolving Rules*.

* **The article** states the results and gives the proofs.
* **The [companion](supplement/README.md)** contains the payment applications, the extensions of the model, the tables of
  notation and the proof of Theorem 7E (§S5.5). Its sections begin with S.
* **This repository** holds the programs, the data and the [elaborations](elaborations/README.md), which give complete
  tables and single cases.

Archived programs, registered designs and recorded cases keep the numbers of earlier manuscripts;
[`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md) translates them.

## By section of the article

| Article | Content | In the companion and here |
|---|---|---|
| §1 | motivation and [Figure 1](elaborations/figures/figure-1-two-histories.svg), prior results and the gap, the aim, the three questions and the method, six contributions | Fabric case C1 in [Elaboration 12](fabric/README.md) |
| §2 | related work and the research gap (§2.5, Table 1: what is known, how it is used, what the article adds) | the [comparison with Li (2026)](checks/fixed-branch/fixed-branch.md) (§§2.3 and 10.2) |
| §3 | the three horizons, the design problems (Table 2) and the model: admission, deterministic replay, the debit contract and the verifier’s extract (the reduct in §3.1), H1–H5 (Table 3), the basis, certificates, the horizon of a verifier (Definition 5′) and the costs; the method: proof, enumeration, executions on ZTES and the comparison with Fabric (§3.5) | companion S1, S3, S7, S8 and S9.1; [Elaboration 11](systems/debit-rule-change/DESIGN.md) for §3.1; [Elaborations 9](elaborations/09-executed-on-ztes.md), [16](experiments/consent-on-ztes/README.md), [17](experiments/settlement-on-ztes/README.md), [18](experiments/citations-on-ztes/README.md) and [19](experiments/two-horizons/README.md) for the executions of §3.5 |
| §4 | when a certificate for Q identifies the basis | [Elaborations 5](elaborations/05-change-of-rule.md) and [6](elaborations/06-least-proof-and-criteria.md); companion S9.2–S9.4 for restricted histories and sources |
| §5, Appendices A.1–A.4 | the boundary of an audit certificate and deterministic replay from it (Corollary 3); [Figure 2](elaborations/figures/figure-2-boundaries.svg) | [Elaborations 2](elaborations/02-outcome-and-history.md) and [6](elaborations/06-least-proof-and-criteria.md) |
| §6, Appendices A.5, A.6 | the cost of retaining a certificate, its sharp bounds, what a cheaper audit reveals (§6.2), confirmed admission (§6.3), separate permissions and partial audits (§6.4) | [Elaborations 6](elaborations/06-least-proof-and-criteria.md) and [7](elaborations/07-two-step-cost.md), [Elaboration 13](experiments/purpose-limitation/README.md) for §6.2, [Elaboration 19](experiments/two-horizons/README.md) for §6.4 |
| §7, Appendix A.7 | sets of costs, minimum event counts, independent and linked rule changes (Lemmas 7 and 8) and message counts; Table 4 lists the results, Table 5 the minima for three costs; Figures [3](elaborations/figures/figure-3-sets-of-costs.svg) and [4](elaborations/figures/figure-4-cycles.svg) | [Elaboration 8](elaborations/08-sets-of-costs.md), [Elaboration 17](experiments/settlement-on-ztes/README.md) for the settlement of §7.2, the [full-interval construction](elaborations/full-interval.md) and the [profile note](supplement/profiles.md) |
| §7.5, Appendix A.7.8 | cycle constructions and successive minima for U = 8 (Theorems 7D and 7E) | [Construction checks and finite witnesses](checks/linked-rules-and-cycles/README.md), companion §S5.5 |
| §8, Appendix A.8 | complexity | [Elaboration 10](checks/complexity-and-extensions/README.md), the programs on [auxiliary signs and circuits](checks/minima/README.md), the [comparison proof](checks/minima/comparison-proof.md) and the [governance adjustment](supplement/governance_dp.py); companion Table S18 |
| §9 | the executions: costs on ZTES (§9.1, [Table 6](checks/examples/table6.txt)), what citations save (§9.2), the comparison with Hyperledger Fabric (§9.3) | studies [X29](experiments/consent-on-ztes/README.md), [X4](experiments/order-evidence/README.md), [X30](experiments/settlement-on-ztes/README.md) and [X31](experiments/citations-on-ztes/README.md) on ZTES, [X23](fabric/README.md) and [X28](experiments/fabric-read-set/README.md) on Fabric; [what citations save](checks/citation-savings/README.md); companion S3 and S4 |
| §10 | discussion: scientific significance (§10.1), relation to earlier results (§10.2), practical implications (§10.3), limitations (§10.4), open problems (§10.5) | [comparison with Li (2026)](checks/fixed-branch/fixed-branch.md), [one branch under two rules](checks/local-witnesses/README.md) and the [encoding after Gamba et al.](elaborations/proof-notes.md#11-both-stages-as-one-optimization-problem) for §10.2; [Elaboration 13](experiments/purpose-limitation/README.md) and [boundary signs and disclosure](checks/realizability/README.md) for §10.3; companion S5 and S9.7 |
| §11 | conclusions: the answers to the three questions, the message for practice and the scope beyond payments | text only |
| Appendix A | the conventions for constructions and the proofs | the [notes to the proofs](elaborations/proof-notes.md): remarks and examples, a construction of linear size for Theorem 7 |

The article relies on the companion in these places.

| Article | Result of the companion |
|---|---|
| §3.2, scope beyond payments and ledgers with a partial order | Propositions 11 and 14 (S5) |
| §3.4, content and time that comparisons cannot replace | When order evidence cannot resolve a decision (S9.1) |
| §§3, 3.5 and 6.4, verifiers as abstractions | Two horizons on one record (S3.9) |
| §3.5, settlement on ZTES and coverage of cuts | Settlement for two devices (S3.7) and the cut argument of Proposition 14 (S5) |
| §4.5, end, and §5.3, restricted histories and sources | Proposition 4 and Lemma 4 (S9.2 and S9.3), examples on the assumptions (S9.4) |
| §§6.1 and 7.3, what fails without local witnesses or H2 | Examples on Proposition 6(b) and Theorem 7′ (S9.4) |
| §7.6, message counts at and beyond the event minimum, and an excess in every choice | S9.5, Proposition 8′ (S9.6) |
| §§3.5, 7.3, 9.1 and 9.2, Table 6 | Checked citations in the payment record (S3.8), including the five-data-event case of Lemma 8(b) |
| §7.5 | Proof of Theorem 7E (S5.5) |
| §§6.2, 10.3 and 10.4, purpose limitation, confidential contents and unequal costs | Propositions 12, 12′ and 13 (S5) |
| §10.2, completion of a fixed branch after Li (2026) | Excluded worlds and their complexity (S9.7) |
| §10.5, several decisions in a known order | Proposition 15 (S5) |

## By section of the companion

| Companion | Content | Here |
|---|---|---|
| S1 | verifying a debit under an evolving contract; Corollary 3 in the notation of the base paper, Table S4 | [Elaboration 11](systems/debit-rule-change/DESIGN.md); Fabric case C5 |
| S2 | the payment model, Tables S5–S7 | [Elaborations 1](elaborations/01-payment-model.md)–[5](elaborations/05-change-of-rule.md) and [16](experiments/consent-on-ztes/README.md); Fabric cases C2 and C3 |
| S3 | executions on ZTES Minimal, Tables S8–S10, Propositions 10 and 10′ | [Elaborations 9](elaborations/09-executed-on-ztes.md), [11](systems/debit-rule-change/DESIGN.md) and [17](experiments/settlement-on-ztes/README.md) (S3.7); the registered study [X4](experiments/order-evidence/README.md); Fabric cases C4 and C6 |
| S3.8 | checked citations, matched cuts and the two controls | [Elaboration 18](experiments/citations-on-ztes/README.md), [certificate verification](checks/linked-rules-and-cycles/verify_X31.py) and [order counts and savings](checks/citation-savings/README.md) |
| S3.9 | a partner and two auditors as abstractions, Table S10A | [Elaboration 19](experiments/two-horizons/README.md) and the [system](systems/two-horizons/DESIGN.md) |
| S4 | executions on Hyperledger Fabric, Table S11 | [Elaborations 12](fabric/README.md) with the [reviewer's guide](fabric/REVIEWING.md), [14](experiments/fabric-disclosure/README.md) and [15](experiments/fabric-read-set/README.md) |
| S5 | scope, limitations and extensions, Table S12, Propositions 11–15 | [Elaborations 10](checks/complexity-and-extensions/README.md) and [13](experiments/purpose-limitation/README.md); the [cold-chain probe](experiments/cold-chain/README.md) is a small example outside payments and outside the article |
| S5.5 | successive minima for the two sets at U = 8 | [Witnesses and incidence tests](checks/linked-rules-and-cycles/README.md) |
| S6 | elaborations, programs and domains, Tables S13, S14 and S14A | [Checks](checks/README.md), [validation record](checks/VERIFICATION.md) |
| S7 | relation to version 8 of the base paper, Table S15; a sufficient condition for H2 (§S7.3) | text only |
| S8 | notation, assumptions and complexity, Tables S16–S18 | text only |
| S9 | further results and examples: hidden content and time (S9.1), Proposition 4 (S9.2), Lemma 4 (S9.3), the role of the assumptions (S9.4), message counts, two rows of Table 5 and an order on six events (S9.5), Proposition 8′ (S9.6), a fixed branch (S9.7) | [Elaborations 3](elaborations/03-additional-knowledge.md), [6](elaborations/06-least-proof-and-criteria.md) and [8](elaborations/08-sets-of-costs.md); [realizability](checks/realizability/README.md), [local witnesses](checks/local-witnesses/README.md) and [fixed branch](checks/fixed-branch/README.md) |

## By statement

The general statements rest on the proofs. The programs test them, and the constructions, on finite cases that the
[validation record](checks/VERIFICATION.md) specifies. `python checks/verify.py` runs all of them except the long suites.

* [`article.py`](checks/examples/article.py) recomputes the small examples of §§4.3, 5.1, 6.1, 7.3, 7.5 and A.7.3
  ([table](checks/examples/article.txt)), and [`notes.py`](checks/examples/notes.py) those of the notes to the proofs.
* [`appendix.py`](checks/examples/appendix.py) builds the constructions of Appendix A from their wording and recomputes
  their costs ([table](checks/examples/appendix.txt)).
* In the table, a name without a path is one of the original programs and runs with `python checks/run.py --only NAME`. A
  name marked \* runs with `python checks/minima/verify.py NAME`.

| Statement | Programs |
|---|---|
| Theorems 1 and 3, Lemma 3 | `audit` |
| Corollary 3 | no separate program; it follows from Theorem 1, Lemma 2 and the requirements R1 and R2 (§3.1); R2 is checked on every record of studies X29–X31 and X34 |
| Theorem 2, Propositions 1–3, Corollary 2 | `criteria`, `evidence`, `extensions`, `bounds` |
| Proposition 4, Lemma 4 (companion §§S9.2 and S9.3) | `evidence`, `extensions`; for Lemma 4 also [`checks/fixed-branch/verify.py`](checks/fixed-branch/verify.py) |
| Propositions 5 and 6 | `extensions`, `bounds` |
| Theorem 4, Proposition 7 | `bounds`, `sharpness` |
| Theorem 5 | `joint_prices`, `cost_sets` |
| Theorem 6, Proposition 8 | `sharpness`, `joint_prices`, `cost_sets` |
| Proposition 8″ | [`two_horizons.py`](checks/examples/two_horizons.py) ([table](checks/examples/two_horizons.txt)), parts (i)–(iv), and parts (i)–(iii) also without H2; parts (i)–(iii) for every pair of permissions in one payment by [study X34](experiments/two-horizons/README.md) |
| Proposition 7′ | [`audit_first_proof.py`](checks/complexity-and-extensions/README.md) |
| Theorem 7, Propositions 9 and 9′, Lemma 5, Proposition 8′ (companion §S9.6) | `cost_sets`, `audit7`, `audit9` |
| Theorem 7′(i), scope of H2 | [Seven and thirteen events, and a restricted family on seven events](checks/realizability/verify.py), [local witnesses and projection in Appendix A.7.3](checks/local-witnesses/verify.py) |
| Theorems 7′ and 7″ | `recheck`\*, `checks`\*, `two_blocks`\*, `parity`\*, `families`\* |
| Theorems 7A and 7B | `three`\*, `boolean`\*, `grid`\*, `finite`\*, `verify7b`\* |
| Lemma 7 | [Which costs shift when fixing the activation](checks/local-witnesses/verify.py), [`checks/examples/changing_rule.py`](checks/examples/changing_rule.py); the settlement with and without an open change of the rule in [study X30](experiments/settlement-on-ztes/README.md) |
| Theorem 7C, Lemma 6 | `python checks/minima/verify.py --interval`; the 81 families on six events (companion §S9.5) by [`checks/fixed-branch/verify.py`](checks/fixed-branch/verify.py) |
| Lemma 8 | [Constructions for one open change](checks/linked-rules-and-cycles/check_lemma8.py) and [study X31](experiments/citations-on-ztes/README.md) for two open changes |
| Theorem 7D | [Cycle constructions](checks/linked-rules-and-cycles/check_7d.py) |
| Theorem 7E | [Minimum covers](checks/linked-rules-and-cycles/u8_witnesses.py) and [two incidence tests](checks/linked-rules-and-cycles/README.md) |
| Theorem 8(a)–(e), Theorem 9(A) and (B) | [`complexity-and-extensions`](checks/complexity-and-extensions/README.md); 8(d) with governance by [`supplement/governance_dp.py`](supplement/governance_dp.py) |
| Proposition 9″, Theorem 9(C) | `recheck`\* |
| Theorem 9′ | `worst`\*, `worst_direct`\* |
| Propositions 10 and 10′ (companion) | `cut_families`, `audit10` |
| Propositions 12–15 and 12′ (companion) | [`complexity-and-extensions`](checks/complexity-and-extensions/README.md); purpose-limited shortest messages (§6.2) by [`purpose.py`](checks/examples/purpose.py) |
| Joint multiplicities, outside the article | `profiles`\*, `criterion`\*, `profile_realizations`\*; the [profile note](supplement/profiles.md) |
