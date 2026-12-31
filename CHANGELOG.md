# Changelog

No version has been released yet. Release 0.1.0 will contain everything below. Entries are grouped by the manuscript they
accompany, newest first. Entries before EN 0.9.19 name some folders as they were called then, and
[`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md#folders) translates the names.

## With EN 0.9.29

* Corrections after the coauthors' review of EN 0.9.27. The sufficient condition for H2 in §3.2 of the article also requires
  that the invocations stay live, as companion §S7.3 already did, and both texts require that the extract does not show the
  verdict. The advice on narrower audits in §10.3 names its conditions: the same initial message and the same permitted sources.
* [`checks/examples/two_horizons.py`](checks/examples/two_horizons.py) has an instance in which a narrower audit costs three
  comparisons instead of two once an auxiliary event is no longer permitted.
* No theorem, proof, stored result or registered design changes.

## With EN 0.9.28

* The article states the authors' contributions and the funding, and describes the use of AI tools more fully (§3.5 and
  Acknowledgments). The text of the companion is unchanged; its page header shows the current version.

## With EN 0.9.27

* Every passage that relies on the base paper is compared with its published version 8. The article and the companion now use
  its names: the event horizon (Definition 10), the selected view (Definition 11), R1 as endogenous governance and at most two
  comparisons per stream (Corollary 12).
* A label of an early draft of the base paper, which version 8 does not contain, is replaced by its Definition 7 (monotone
  criterion). Companion §S1.1 also says that monotonicity preserves verdicts only forward.
* Companion §S7.3 derives a sufficient condition for H2 from Proposition 20 of the base paper, and §3.2 of the article refers to it.
* Companion §S5.2 names the three policies for competing debits on one account (base paper, §5.7.3), and Table S15 has rows
  for §§4.2.7, 5.6, 5.7 and 6.9 of the base paper.
* No statement, number, stored result or registered design changes.

## With EN 0.9.26

* Version 8 of the base paper is published. The article, the companion, the README and `CITATION.cff` cite it by its own DOI,
  https://doi.org/10.5281/zenodo.25839099. The article names the AI tools as the base paper does.
* No statement, number, stored result or registered design changes.

## With EN 0.9.25

* EN 0.9.25 answers an independent review of EN 0.9.24, which found no false statement. Definition 5′ says what the horizon of
  the partner and of the auditor is: an extract and the comparisons with the decision that the verifier may receive.
* The article cites Corollary 12 of the base paper, by which two comparisons per stream suffice for a replay, and claims only
  the least evidence, the auxiliary sources and the restricted families as its own. A sentence on data protection no longer
  cites the base paper.
* Conditions that some sentences had lost are back: H2 in §§10.1, 10.3 and 11, the possible absence of a message that reveals
  nothing beyond the decision in the abstract, and the fixed rule in §10.4. The price of a purpose limit is the excess of a + d
  over the least total. *Audit cost* now means K(S) and *audit minimum* means b.
* Section 1.3 gives a case in which a verifier knows the events and not their common order. Three references are new, two on
  time stamps and one on occurrence nets.
* [`checks/examples/two_horizons.py`](checks/examples/two_horizons.py) also tests Proposition 8″(i)–(iii) without H2 and shows
  an instance in which part (iv) fails without it. The programs in `checks/examples` refuse to run when Python is told to skip
  assertions, and `checks/verify.py` switches them on for the programs that it starts.
* Two sentences of the README are corrected. Theorem 7A and Lemma 8(a) are worded differently and state the same, and
  Proposition 8″(ii) gives the bound 2b whenever a ≤ b. All other statements, all numbers, stored results and registered designs
  are unchanged.

## With EN 0.9.24

* EN 0.9.24 answers a review of the material on two horizons. Proposition 8″ has a new part (iv). Under H2 a shortest message
  that reveals nothing beyond the decision has the total a + d, for all permissions and also when the audit asks for a part of
  the basis. The proof is that of companion Proposition 12(b). [`checks/examples/two_horizons.py`](checks/examples/two_horizons.py)
  tests the new part and has a second sample, in which one event changes the rule.
* Four sentences are corrected. The bound 2b on the total needs equal permissions (§10.4). The first horizon is that of the
  partner in every section (§3). That the contract and data protection decide what another party may see is a statement of the
  article and not of the base paper (§3). A wider permission in the example of Proposition 8 raises the least total and lowers
  the greatest (§6.4).
* The article says how a comparison extends a horizon, that permissions are fixed before the decision, and which questions it
  leaves open. Section 2.3 relates the permissions to earlier work, with three new references. Several sentences are shorter,
  and the volume is unchanged.
* `CITATION.cff` and `.zenodo.json` name both horizons and the right number of elaborations, and a test compares them with the
  index. The report on [X34](experiments/two-horizons/README.md) also counts the cases in which neither verifier can decide.
  Stored results and registered designs are unchanged.

## With EN 0.9.23

* The article states its subject as the design of two event horizons on one history. The partner must be able to accept the
  decision, and the auditor must be able to reconstruct its basis, in full or in part. Execution keeps the history, and the
  system decides how much of it each of them may see. Table 2 classifies the resulting problems.
* Section 6.4 is new. Proposition 8″ gives the bounds on the total cost when the partner and the auditor have different
  permissions, and it covers audits of a part of the basis. If the partner may see less, the decision can cost more than the
  audit. [`checks/examples/two_horizons.py`](checks/examples/two_horizons.py) tests it on finite cases.
* Study [X34](experiments/two-horizons/README.md) is new, with the system [`two-horizons`](systems/two-horizons/DESIGN.md) and
  companion §S3.9. A partner and two auditors are abstractions that wait until their horizons suffice. The design was
  registered before the code, and all seven expected values hold.
* Four worked examples moved from §§7.4–7.6 to companion §S9.5. Section 10.3 gives its advice by horizon. Earlier statements,
  their numbers, proofs, stored results and registered designs are unchanged.
* [`supplement/make_pdf.py`](supplement/make_pdf.py) estimates the height of a table from its cells, so that fewer pages end early.

## With EN 0.9.22

* EN 0.9.22 answers an independent review. Section 6.2 states what a cheaper audit reveals: a shortest message that reveals
  nothing beyond the decision has the total a + d, the largest possible. The advice to issuers in §10.3 and in the README now
  distinguishes evidence for the decision alone from evidence for a later audit. Study [X24](experiments/purpose-limitation/README.md)
  had measured this conflict. [`checks/examples/purpose.py`](checks/examples/purpose.py) tests the statement on finite cases.
* The article reports what checked citations cost as well as what they save (§9.2), and it corrects a percentage in §9.3.
  The evidence on Fabric is 4–16% of the channel, or 9–25% without the configuration blocks, as
  [X28](experiments/fabric-read-set/README.md) and companion §S4 already said.
* The proof of Theorem 7E stands only in companion §S5.5. The article keeps the statement and the idea of the proof.
  A paragraph on Li’s model moved to companion §S9.7. Four references on data minimization and defining sets are new.
* Statements, their numbers, proofs, stored results and registered designs are unchanged.

## With EN 0.9.21

* A full reading compared EN 0.9.21 with EN 0.9.19. Every statement, equation and reference is in the article or in
  companion S9. Several sentences that the new arrangement had made inexact are corrected, among them the guidance for
  auditors, which the README repeats. Section 3.5 and the acknowledgments state how AI tools were used. Statements,
  proofs, computations and study data are unchanged.

## With EN 0.9.20

* The article states its aim, the gap in earlier results, the method and six contributions in the introduction, reports
  the executions in a section of their own (§9) and discusses significance, practical implications and limitations in
  §10. Tables 1 and 4 are new. The numbers of statements are unchanged, and
  [`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md#english-manuscripts-since-en-09) translates sections and tables.
* Section S9 of the [companion](supplement/README.md) is new. It takes over Propositions 4 and 8′, Lemma 4 and examples
  that the main line of the article does not use, with their proofs.
* The guides, the [map of the article](PAPER.md) and the program that prints the checks of Appendix A name the new
  sections and tables. No statement, computation, stored result of a study or registered design changed.

## With EN 0.9.19

* The repository is arranged by subject. The folders in [`checks/`](checks/README.md) carry the names of what they check
  instead of manuscript versions, and four folders on complexity and extensions became
  [one](checks/complexity-and-extensions/README.md). [`checks/verify.py`](checks/verify.py) runs all finite checks, or the
  studies, with one command. The README, the [map of the article](PAPER.md), the [index of elaborations](elaborations/README.md)
  and the [validation record](checks/VERIFICATION.md) are shorter and written anew. No statement, computation, stored result
  or registered design changed.
* EN 0.9.19 states the subject again in the abstract, §1 and the conclusion:
  the evidence of event order that blockchain communication requires when a party
  must justify a decision with limited disclosure. Machine-to-machine payments are
  the running example. The conclusion reports what checked citations save an audit.
  The article calls study X31 the metered payment, and [Table 6](checks/examples/table6.txt)
  uses the same labels. Results, proofs, numbering and study data are unchanged.
  [`make_pdf.py`](supplement/make_pdf.py) keeps the caption of every table with its rows.

## With EN 0.9.15 to 0.9.18

* EN 0.9.18 clarifies the projected histories in Lemma 8, the edge and
  detour counts in Theorem 7D, and the two incidence cases in Theorem 7E.
  The [new X31 check](checks/citation-savings/README.md) verifies the audit boundary
  at every realized cut and explains the savings in the 60 matched pairs.
  The study data and the six EN 0.9.17 verification programs are unchanged.

* EN 0.9.17 adds Lemma 8 on linked rule changes and Theorems 7D and 7E on
  sets of excesses at equal costs. The [companion](supplement/README.md)
  reports X31 in §S3.8 and gives the full proof for U = 8 in §S5.5.
  The [checks](checks/linked-rules-and-cycles/verify.py) accompany the new results.
* [Study X31](experiments/citations-on-ztes/README.md) tests citations in a
  payment record on ZTES Minimal. Among 60 matched cuts, checking citations
  saves one to three audit comparisons at all 48 cuts after the first change.
  The guide distinguishes the two goals for terms as data and identifies
  the two cuts attaining the bound with five data events. The registered
  design, systems and 396 runs are unchanged.
* EN 0.9.16. The [new checks](checks/local-witnesses/README.md)
  compare the two rules for the same branch XYZ (§9.2) and distinguish local
  audit witnesses from the projection used in Appendix A.7.3. In the proof of
  Lemma 7 the cost shift applies to corresponding shortest messages. The
  [settlement study](experiments/settlement-on-ztes/README.md) distinguishes
  coverage of cuts from realizability of orders. Software version 0.1.0 is unchanged.
* EN 0.9.15. The article uses ZTES Minimal to analyze evidence
  for M2M payments on a blockchain. Sections 2.3 and 9.2 distinguish the optimum
  for Li’s given branch from the costs that can coexist across all shortest messages
  of one decision. The [new checks](checks/realizability/README.md) reproduce the two
  constructions of §7.3, illustrate why the bounds need their realizability assumption,
  and distinguish cut coverage in [X30](experiments/settlement-on-ztes/README.md) from
  the design argument for H2. The manuscript retains the section and result numbers
  of EN 0.9.14. The software version remains 0.1.0.
## With EN 0.9.2 to 0.9.14

* EN 0.9.14. §3.6 states in fewer words how ZTES supplies the model: requirement R1 puts changes of
  the rule and the acts they govern into one record, and R2 gives the audit the inputs that it must recover. The conclusion
  turns the results into advice for the design of such systems. One term, *shortest message*, replaces *shortest initial message* in the
  article, the companion, Figure 3 and the guides; a *minimum certificate* belongs to a goal considered on its own. No statement, proof or number changed.
* EN 0.9.13: §3.6 presents ZTES as the research mechanism: one admission law for changes of
  the rule and for the acts they govern, and deterministic replay of every decision. Table 6 now gives the costs of the executions on
  ZTES Minimal, and the runs on Hyperledger Fabric stand beside them as an illustration of use in an established environment.
  [`checks/examples/table6.py`](checks/examples/table6.py) derives both parts and stops if they disagree.
* Study X30, registered before its program: [a settlement for two metering devices](experiments/settlement-on-ztes/README.md),
  executed for every cut of nine events with the new system [`systems/settlement`](systems/settlement/DESIGN.md). It replaces the abstract
  array of §7.2 by a natural example whose audits cost three and five comparisons, never four.
* Following an independent review, the article states early that only the order of known events is priced, gives the condition
  d ≤ b − γ for changing rules and the attainment of the minima, and derives Corollary 3 from R1 and R2 alone. §2 adds
  the spectrum of forcing numbers of perfect matchings (Afshani, Hatami and Mahmoodian, 2004), PeerReview (2007) and tamper-evident logs (Crosby and
  Wallach, 2009). Each letter has one meaning ([list](LEGACY-NUMBERS.md)), and nine references have complete page numbers.
  No statement, proof or earlier number changed.
* EN 0.9.12: Corollary 3 on deterministic replay from an audit certificate moved from the
  companion to §5.2 of the article and keeps its number. It assumes only a certificate for the basis, so H2′(Z) is not needed.
* For EN 0.9.11 Appendix A was read line by line against its statements. No proof changed; one
  repeated paragraph in the proof of Proposition 9 is gone. [`checks/examples/appendix.py`](checks/examples/appendix.py) builds the
  constructions of Appendix A from their wording and recomputes the costs that the proofs state.
* EN 0.9.10 restored links to the companion. A comparison with EN 0.2, 0.8 and 0.9.2 showed that the article no
  longer referred to several results of the companion. §1.2 now cites Propositions 11 and 14, §3.1 Corollary 3, §9.1 Proposition 12′
  and §9.3 Proposition 15, and [`PAPER.md`](PAPER.md) lists these places. §2.2 again covers decisions without a total order. Each
  complexity class, index and list has one notation in the article and the companion. The references print the full address of this repository and of the sources
  that exist only on the web. The README explains the two series of manuscript numbers. No statement, table or number changed.
* EN 0.9.9 added Table 6, which gives the least evidence in the 20 executions of study X28, and
  [`checks/examples/table6.py`](checks/examples/table6.py) derives it from the stored results. §9.1 also discusses unequal costs and
  informative selection of comparisons. EN 0.9.8 shortened the text with the same statements, numbers, tables and formulas.
  Appendix A defines the standard instance once and refers to it in each construction. Since EN 0.9.7 the article opens with its motivation, subject and aim, and each part
  states which of the three questions it answers. Lemma 7 extends the event and message minima to changing rules when no known
  relation connects a change of the rule with a data event. [`checks/examples/changing_rule.py`](checks/examples/changing_rule.py)
  tests it on every instance with one rule change and up to two data events and on a sample of larger ones. No other statement
  and no number changed. Since EN 0.9.4 the state of the art stays in §2, the detailed comparison follows the
  results in §9.2, and §3.1 joins the former §§3.1–3.3. The [map](PAPER.md) lists the sections and statements of the current
  article and companion; [`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md) translates the numbers of earlier manuscripts, which the
  archived programs, designs and records keep. The guides and [elaborations](elaborations/README.md#terms-and-letters)
  use the terms and letters of the article, among them *realizable cut* and *shortest message*. [`figures.py`](elaborations/figures/figures.py) draws its four figures and checks
  the cycles of Figure 4 against all messages of five signs.
* The [companion](supplement/README.md) has stable file names. It states the six properties used in Proposition 11,
  uses the terms of the article throughout and corrects the labels of three references. The PDF is typeset from the Word file.
* The [notes to the proofs](elaborations/proof-notes.md) take over remarks and examples from Appendix A that no proof
  needs, and [`checks/examples/notes.py`](checks/examples/notes.py) recomputes them.
* [`checks/examples/article.py`](checks/examples/article.py) recomputes the small examples of the article, including
  the renewed consent (§6.1), the seven events with excesses 0 to 3 (§7.3) and the case E = {0} (§7.5).
  No earlier computation, stored result or registered design changed.
* The repository is in English throughout. The guides of the archived supplement, of its review and of the
  cold-chain probe, three messages and two program headings are translated, the figure generator writes only
  English labels, and the table of terms has no Serbian column. No computation and no stored result changed. Files, folders
  and columns of the archive keep their labels, which the [glossary](checks/README.md#glossary) explains.
* EN 0.9.2 integrates the bibliographic and attribution corrections with the
  comparison to Li, the scope of the boundary and monotonicity assumptions,
  and the revised [companion](supplement/README.md). It adds the
  [fixed-branch analysis](checks/fixed-branch/fixed-branch.md) and
  [two finite reports](checks/fixed-branch/README.md). All changes are relative
  to [EN 0.9](https://github.com/ztes-team/oee-blockchain/tree/4c933af117992e0db3b522edc9a951a5c717b7d4).
  The 23 programs and 27 reference outputs in `checks/en-0.9/` are unchanged.

## With EN 0.9

* EN 0.9 places the technical application studies, complete validation guide and
  reference tables in the [companion](supplement/README.md). The [manuscript map](PAPER.md)
  preserves the links to earlier versions and the sixteen elaborations.
* The [maintained suite](checks/minima/README.md) now runs 23 programs against 27 references.
  It checks the factor n_U in the lower bound, the correction at rank zero and the
  adjacent-rank incidence inequalities. The five-event census covers U = 2 beyond
  the earlier four-event exhaustive search. Three further tests cover the
  [joint-profile result](supplement/profiles.md) outside the article.
* The [validation record](checks/VERIFICATION.md) identifies the finite domains and
  the recorded ledger checks. CI also runs the signature verifier with both ledger
  directories, the read-set and consent studies, and the earlier formal checks.
* The program directory supersedes `checks/en-0.8/`. The original registered studies
  and archival supplements keep their earlier numbering and data.

## With EN 0.8

* The [manuscript map](PAPER.md) now covers *Event Order and the Cost of Auditing Decisions
  under Evolving Rules* (EN 0.8) and retains the Serbian 1.40 map.
* The EN 0.8 checks reproduced the finite results for the English
  manuscript. The full run compared outputs from 19 programs with 23 expected files.
  The `--interval` option ran the seven programs for the full interval of excesses.
* [Elaboration 8](elaborations/08-sets-of-costs.md) records the exact minimum of 21 data
  events in the path example. Its [companion note](elaborations/full-interval.md) covers
  the sharp bounds in Theorem 7C and the nested families at the event minimum. The 16
  elaborations retain their numbers.
* CI ran the EN 0.8 checks under Python 3.12. The original check driver uses UTF-8
  for child processes on Windows. Git preserves line endings in the archived material
  covered by the five SHA256SUMS manifests.

## With the internal manuscripts 1.25 to 1.40

* PAPER.md and the index of elaborations map manuscript version 1.40: corrections found while the text was translated
  into English. No number, formula or theorem changes, and the results stored here stay as they are.
* The English figures use the words of the English manuscript (basis, evidence set), and the index of elaborations
  gives the terms of the Serbian text, of its English translation and of these pages side by side.
* `checks/review-v1.38`: three points raised by the co-authors on manuscript 1.37. Both lower bounds of Theorem 8(c)
  follow from a known result (Hatami and Maserrat, 2005, Theorem 4), so the paper does not claim them as new; the cost
  of a supplement follows inclusion of the possible bases, not their number; Theorem 9 assumes that a proof of B exists.
  PAPER.md maps manuscript version 1.39, which keeps every number of version 1.37.
* PAPER.md and the index of elaborations map manuscript version 1.37, a copyedit of the Serbian text of 1.36 that changes
  no statement or number.
* `checks/review-v1.36`: Proposition 12′, on checking the ground of a decision without the contents of the events,
  and the statements of §5.2 on branches and finality. Both ideas come from the first full draft of the paper (1.16).
  PAPER.md maps manuscript version 1.36, which keeps every number of version 1.35 and adds these statements.
* Corrections after an independent review of manuscript 1.34 and of this repository; PAPER.md maps manuscript
  version 1.35.
  * `experiments/fabric-read-set`, study X28: the block of a decision on Fabric holds the versions of the keys it
    read, which study X25 had left out. With them the outcome needs no further block and the history none or one.
    One expected value of the design failed and is recorded: block numbers are more than comparisons. X25 keeps its
    results and says what they mean.
  * `fabric/signatures.py`: the signatures and certificates in the recorded blocks, 1,166 in all, with the standard
    library only. A changed signature with repaired hashes, which `verify.py` cannot see, is found.
  * `systems/consent-renewal` and `experiments/consent-on-ztes`, study X29: the payment model with revocation and
    renewal of consent executed on ZTES Minimal in every order, 69 executions; the counts of the paper follow from the
    records.
  * `checks/review-v1.35`: Proposition 7′ (a longer first proof), Theorem 9 under H2, Theorem 8(a) with every source.
  * `elaborations/figures`: a new Figure 2, the method; Figures 2 and 3 became 3 and 4. The index of elaborations lists
    Elaborations 15 and 16 and the letters of version 1.35.
* PAPER.md maps manuscript version 1.34, a pass of harmonisation that changes no number. The index of
  elaborations lists the Serbian terms of the paper with the English words used here. `.zenodo.json` and
  `CITATION.cff` name studies X24 and X25, the checks of 1.31 and the elaborations. Elaboration 2 gives the exact
  reason why auxiliary sources do not help in the model with two streams.
* PAPER.md maps manuscript version 1.33, which explains every claim in one place: §4.6 joined §4.3.2, §§4.7–4.10
  became §§4.6–4.9 and §§5.1–5.4 became §§5.1 and 5.2. Statements, tables, figures, equations and elaborations keep
  their numbers. Only PAPER.md and the index of elaborations now give section numbers of the current manuscript.
* `elaborations/`: the elaborations of the paper. Manuscript version 1.32 keeps the definitions, statements,
  proofs and main numbers, and refers by number to fourteen elaborations; nine are new pages here, with the
  tables and cases that left §4.7 and Appendix B, and five are pages that already existed (the checks of 1.31, the
  debit of §4.8, Fabric, X24, X25). `elaborations/figures` draws the three figures of the paper.
  `tests/test_elaborations.py` recomputes every table of the new pages from the stored results. PAPER.md maps
  version 1.32 and gives the section, table and equation numbers of every earlier version; the other pages now
  refer to statements and elaborations, whose numbers do not change.
* `checks/review-v1.31`: `audit_formal.py`, the finite checks of the statements added in manuscript
  version 1.31 (Theorems 8 and 9, Propositions 12–15), with its stored results and a README;
  `tests/test_formal.py` runs it in CI and checks that a broken reduction is noticed. PAPER.md maps
  version 1.31 and states what §4.3.16 of version 1.30 had wrong.
* Studies X24 and X25, registered before any code (`experiments/purpose-limitation/DESIGN.md`,
  `experiments/fabric-disclosure/DESIGN.md`) and run on 25 December 2026. X24: on the 170 pairs of
  Table 13 every shortest proof of Q is either within its purpose or ready for audit, never both; in six
  pairs the purpose-limited proof is one comparison longer; all five predictions hold, and the shortest
  proofs agree with the supplement row by row. X25: positions, pairs, blocks and bytes a verifier
  receives from the recorded Fabric ledgers with a shortest proof; M1–M3 hold after one correction of
  the program, recorded under Changes in its design. Tests in `tests/test_purpose_limitation.py` and
  `tests/test_fabric_disclosure.py`; README, PAPER.md and the CI list them. PAPER.md maps manuscript
  version 1.30, which adds Theorem 8, Proposition 11, Corollary 4 and Table 26.
* Harmonised with manuscript versions 1.28 and 1.29, now titled *Minimal Evidence of Event Order for
  Deterministic Agents under Evolving Rules*. New `PAPER.md`: the map from the sections and tables of
  the current manuscript to the code, and the table numbers of earlier versions. The README states the
  scope beyond payments (agents deciding deterministically under changing rules, data minimisation)
  and links `PAPER.md`; `checks/README.md` and `checks/run.py` give the tables in the numbering of
  version 1.28 (Theorem 5: Table 21, Theorem 7: Table 22, Proposition 10: Table 23); `CITATION.cff`
  and `.zenodo.json` carry the new title of the paper and of the repository, mention the verification
  on Fabric and add keywords. Frozen material (the supplement, its review, the registered designs)
  keeps its numbers. The list of related repositories names OEE Evolutive Consensus.
* `fabric/REVIEWING.md`: the reviewer's guide to the Fabric results: checking the recordings with
  Python alone (3.9 or newer), and the local conditions and steps for running the cases again; linked
  from the README, whose list of planned work no longer names the Fabric verification.
* `fabric/ledgers/testnet-2026-12-25`: the second recording of study X23, made on the authors' laptop
  on the Docker test network (Fabric 2.5.17, Docker Engine 29.10.2, WSL 2). Every prediction F1-F9
  holds on it too (313 checks); `tests/test_fabric.py` checks both recordings.
* Study X23 executed: `fabric/client` (a Fabric Gateway client that runs the steps of a case and fetches
  its blocks), `fabric/network/x23.sh` (up, one channel per run, run one case or all, down; the Docker
  test network or the nano test network of native processes), `fabric/cases` (C1-C6 with their
  expected values and sources), `fabric/verify.py` (the independent verifier, standard library only)
  and the first recording, `fabric/ledgers/cloud-2026-12-25`, made on Fabric 2.5.17 in the cloud
  workspace of the session. Every prediction F1-F9 holds (313 checks). `tests/test_fabric.py` runs the
  verifier in CI and checks that it rejects altered ledgers and expected values; CI also builds the
  client. `fabric/VERSIONS.md` records the environments; the decisions made are under Changes in
  `fabric/DESIGN.md`. The install instructions now name Fabric 2.5.17, since Docker Engine 29 needs
  2.5.15 or newer.
* `fabric/chaincode/`: the three chaincodes of study X23 in Go, `consent` (C1-C3, C5), `payment` (C4)
  and `debit` (C6), each its own module with `fabric-contract-api-go/v2` v2.2.0, and unit tests that run
  the cases on a minimal ledger without Fabric; the decisions made while writing them are recorded
  under Changes in `fabric/DESIGN.md`. CI vets and tests them with Go. Nothing is executed on Fabric yet.
* `fabric/DESIGN.md`: the registered design of study X23, verification on Hyperledger Fabric, written
  before any code and before the first run: three chaincodes (`consent`, `payment`, `debit`), the cases
  C1–C6 with their expected values, the predictions F1–F9, the verifier and the negative controls.
* `checks/review-v1.25`: the three independent programs of the internal review of manuscript 1.25,
  unchanged with their tables and digests, which check the statements added in manuscript 1.26
  (Lemma 5, Propositions 8′, 9′ and 10′, the construction of linear size for Theorem 7). `checks/run.py`
  runs them with the other twelve and compares their six tables byte for byte; `tests/test_checks.py`
  checks the digests of both folders.
* `fabric/README.md`: the planned verification on Hyperledger Fabric, its checks (V1–V6), its
  characteristic cases (C1–C6) with the sources of their expected values, its layout, the setup on
  Windows 11 and notes on the first draft. Nothing is executed on Fabric yet.
* `systems/debit-rule-change`: the system for §4.8 of the paper (Table 14), with its design, a debit
  under rule d1, a repeated number refused, a governed change to d2 carried by an event, a refusal for
  lack of cover with its report, and a new attempt admitted after a credit. It meets its expected end,
  the seven events e3-e9 in the order of the table, and replays; `tests/test_systems.py` also judges
  both versions of the rule on the inputs of the checks of the cause.
* The finite checks of the paper, `checks/`: the supplement of manuscript version 1.25 (twelve
  programs, their results and the tables of single cases) unchanged in `checks/supplement-v1.25`,
  with its own digests; `checks/run.py`, which runs every program again in a temporary directory and
  compares it with the stored result; a guide in English with a glossary of the Serbian labels; and
  `tests/test_checks.py`. All twelve give their stored results on ZTES Minimal 0.1.5.
* The cold-chain probe, `experiments/cold-chain/`: an exploratory probe made by the paper's authors,
  in which a wrong maximum temperature is admitted or refused depending on what the record keeps. Its
  files are unchanged in `probe/`; `check.py` runs it again, compares its results and records, and
  replays the 26 records; `tests/test_cold_chain.py`. It names ZTES Minimal revision `bc3c7a92`, and
  gives the same results and records on release 0.1.5, which this repository pins.
* CI clones ZTES Minimal 0.1.5 for the three finite checks that execute systems and for the probe.
* The base paper is cited by version 8 (all versions: https://doi.org/10.5281/zenodo.20474341), whose labels from version 7 are
  unchanged; the design of X4 records the change of citation under Changes.
* The order-evidence study, `experiments/order-evidence`, with `tests/test_order_evidence.py`. It was
  registered and first run in ZTES Minimal on 24 December 2026, as its study X4, and moved here the
  same day with its history. A verifier that holds the complete local streams of a record but not
  their order asks how many confirmations of order it needs for the outcome of one judgment and for
  the history it rests on. All 16 registered predictions hold, and the stored results are the same
  when computed again here.
* `examples/payment` and `examples/passage/snapshot`, copied unchanged from ZTES Minimal 0.1.5, with
  their digests in `examples/SHA256SUMS.txt` and `tests/test_examples.py`.
* ZTES Minimal is installed at the revision of release 0.1.5 (`requirements.txt`).
* README, citation metadata with the ZTES team as the author, licenses (MIT for code, CC BY 4.0 for
  records, results and documentation) and CI.

## How the repository came about

* **24 December 2026.** The order-evidence study was registered and first run in ZTES Minimal, as its study X4. It moved here
  the same day with its history. The commit that registered the design comes first.
* **25 December 2026.** The finite checks and the cold-chain probe came from the working material of the authors. Study X23 on
  Hyperledger Fabric was registered, executed and recorded twice, in the cloud and on a laptop. Studies X24 and X25 followed.
* **After an independent review.** The review of manuscript 1.34 and of this repository found one error in study X25 and
  several gaps. Studies X28 and X29, the check of the signatures and the checks written for manuscript 1.35 answer it.
* **With the English manuscripts.** The numbers 1.25 to 1.40 belong to a series of internal manuscripts. The English series
  EN 0.x began after it. Studies X30 and X31 belong to the English series.
