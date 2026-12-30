# Online companion to Event Order and the Cost of Auditing Decisions under Evolving Rules

Manuscript EN 0.9.19. The article states the results and gives the proofs, with the full argument for Theorem 7E in §S5.5 of the companion. The companion uses ZTES Minimal to analyze the evidence of event order that blockchain communication requires when disclosure is limited, with machine-to-machine payments as the running example. The archived Hyperledger Fabric runs illustrate how additional ledger evidence affects audit costs. All program commands below start at the repository root.

## Reading the companion

The [online companion](Companion.pdf) follows the article's notation. The PDF is typeset from the [Word source](Companion.docx) by [`make_pdf.py`](make_pdf.py) with Pandoc and XeLaTeX. Page numbers can differ from those in Word, so refer to sections and tables. Section numbers with an S refer to the companion. Unprefixed section numbers refer to the article unless an external source is named. Tables S4–S18 retain the numeric identifiers used by the older application reports. For example, the article's Table 4 gives event and message minima, while Table S4 describes the evidence exchange.

| Companion | Question | Link to the article |
| --- | --- | --- |
| S1 | Which inputs must an auditor recover for a debit? | Sections 3–5, among them Corollary 3 |
| S2 | How do the verdict, activation and basis differ in the finite payment model? | Sections 4–6 |
| S3 | How do retries and restrictions on schedules change the available cuts, and how does the choice of evidence change the audit of a settlement? | Sections 3.6, 5–6, 7.2 and 9.1, Propositions 10 and 10′ in S3 |
| S3.8 | How much can checked citations save in a payment record? | [Study X31](../experiments/citations-on-ztes/README.md), §§3.6, 7.3 and 9.1, Table 6 |
| S4 | What do block positions and read sets add to an extract? | Sections 3 and 9 |
| S5 | Which assumptions extend to other systems and costs? | Sections 3–6 and 9.1, Propositions 11–15 in S5 |
| S5.5 | Which of two sets of excesses at U = 8 can occur with five shortest messages at the event minimum? | Theorem 7E, §7.5 and Appendix A.7.8 |
| S6 | What has been checked and how can the checks be repeated? | Sections 4–8 and Appendix A |
| S7 | How does the execution calculus supply the assumptions? | Section 3 |
| S8 | Which parameters, source sets and hypotheses enter each result? | Sections 3–8 |

The [joint-profile note](profiles.md) derives a separate corollary of Lemma 6. Theorem 7C characterizes the range of the **sum** of the multiplicities. The note tests the entire vector at the event minimum for an interval of excesses starting at zero. No proof in the article uses the additional corollary.

## Finite checks in companion §S6.3

The [EN 0.9.18 check](../checks/en-0.9.18/README.md) verifies the exact X31 savings by phase and the cut families in §S3.8.

The [EN 0.9.17 checks](../checks/en-0.9.17/README.md) test the constructions
for Lemma 8 and Theorem 7D, compare two searches for minimum covers in
Theorem 7E and test necessary conditions on the incidences in §S5.5.
An independent calculation recovers the X31 profiles from the records
and distinguishes the two goals for the control with terms as data (§S3.8).

The [EN 0.9.16 checks](../checks/en-0.9.16/README.md) compare the seven- and thirteen-event
constructions under H2 with two restrictions on the cuts of seven incomparable events (§7.3).

* With 121 cuts, the only feasible disclosure containing the branch XYZ is the full set for both rules.
  Its total cost is seven, including three signs for the branch. Only the first rule also has ABC
  as a shortest message. Its total cost is four. The excluded worlds are the same, but the families
  of shortest messages differ (§9.2).
* With 117 cuts, only the streams A, B, C and T are required. H2′(V) holds at the full cut.
  The four triples from these streams and XYZ give the profile (4, 0, 0, 1) on seven events.
  The local witnesses recover the audit boundary, but they do not guarantee the projection
  used in Appendix A.7.3.

The program also checks the [two-device settlement](../experiments/settlement-on-ztes/README.md).
Its 94 runs on ZTES Minimal cover every cut at the decision. The [system design](../systems/settlement/DESIGN.md)
explains why all 97,920 linear extensions are realizable. Cut coverage alone does not guarantee
adjacent swaps in the original histories (§S5.4, Proposition 14).

[Fixed certificates and the six-event order](../checks/en-0.9.2/README.md)
compares feasible disclosures in two encodings with direct recovery. It also
enumerates the 8,790 nondecreasing rules on 36 cuts, independently of the
earlier count over arbitrary Boolean tables. The 81 qualifying rules give
81 families and eighteen profiles. The [mathematical comparison](../checks/en-0.9.2/fixed-branch.md)
explains the fixed-branch correspondence and its scope.

## Reproduction

See the [article-to-program index](../PAPER.md), the [verification record](../checks/VERIFICATION.md) and the [finite-domain specifications](../checks/en-0.9/README.md). For the mathematical supplement run the following commands with Python 3.10 or later and assertions enabled.

```sh
python checks/examples/article.py --check
python checks/examples/notes.py --check
python checks/examples/changing_rule.py --check
python checks/examples/appendix.py --check
python checks/examples/table6.py --check
python checks/en-0.9.17/verify.py
python checks/en-0.9.16/verify.py
python checks/en-0.9.2/verify.py
python checks/en-0.9/verify.py
python checks/en-0.9/verify.py --interval
python checks/en-0.9/verify.py profiles criterion profile_realizations
```

The first two commands recompute the small examples of the [article](../checks/examples/article.txt) and of the [notes to its proofs](../elaborations/proof-notes.md). The next three test Lemma 7, the constructions in Appendix A and Table 6. The last two select subsets of the EN 0.9 suite. Counts from overlapping checks cannot be added to obtain a number of distinct instances. The [Fabric guide](../fabric/REVIEWING.md) distinguishes inspection of recorded ledgers from execution on a new network. The [original checks](../checks/README.md) cover the earlier studies and additional replay checks. To repeat the ZTES Minimal executions with the pinned release in [requirements.txt](../requirements.txt), follow the instructions for [consent](../experiments/consent-on-ztes/README.md), [the second transfer](../experiments/order-evidence/README.md), [settlement](../experiments/settlement-on-ztes/README.md) and [checked citations](../experiments/citations-on-ztes/README.md).

The earlier studies remain as historical records of experiments and their design. Their numbering and release information are local to the corresponding study. For the article use the section map above and the current index. The data and code retain their respective licenses.

## A separate check of Theorem 8(d)

Run `python supplement/governance_dp.py` from the repository root and compare the output with [governance_dp.json](governance_dp.json). This check compares direct enumeration with the streamwise recurrence after subtracting the known governance contribution from the threshold. It also runs a negative control that omits the subtraction. The adjusted recurrence agreed in all 51,840 cases. The negative control disagreed in 5,920. This is a separate finite check outside the 23 programs above. The proof of the unrestricted claim is in the article.
