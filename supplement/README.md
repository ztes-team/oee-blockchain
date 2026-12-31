# Online companion

*Companion to* Event Order and the Cost of Auditing Decisions under Evolving Rules, *manuscript EN 0.9.26*

The article states the results and gives the proofs. The companion contains the payment applications, the executions on ZTES
Minimal and Hyperledger Fabric, the extensions of the model, the proof of Theorem 7E, the tables of notation, and further results and
examples that the main line of the article does not use.

| File | Contents |
|---|---|
| [`Companion.pdf`](Companion.pdf) | the companion for reading |
| [`Companion.docx`](Companion.docx) | its Word source |
| [`make_pdf.py`](make_pdf.py) | typesets the PDF from the Word source with Pandoc and XeLaTeX |
| [`profiles.md`](profiles.md) | a separate note on joint profiles of shortest messages |
| [`governance_dp.py`](governance_dp.py), [`governance_dp.json`](governance_dp.json) | a check of Theorem 8(d) and its stored output |

## Reading the companion

Section numbers with an S refer to the companion, and the others to the article. Tables S4–S18 are numbered apart from the
tables of the article. Table 5 of the article, for example, gives event and message minima, and Table S4 describes the exchange
of evidence. Page numbers in Word can differ from those in the PDF, so refer to sections and tables.

| Companion | Question | Link to the article |
| --- | --- | --- |
| S1 | Which inputs must an auditor recover for a debit? | Sections 3–5, among them Corollary 3 |
| S2 | How do the verdict, activation and basis differ in the finite payment model? | Sections 4–6 |
| S3 | How do retries and restrictions on schedules change the available cuts, and how does the choice of evidence change the audit of a settlement? | Sections 3.5, 5–6, 7.2 and 9.1, Propositions 10 and 10′ in S3 |
| S3.8 | How much can checked citations save in a payment record? | [Study X31](../experiments/citations-on-ztes/README.md), §§3.5, 7.3, 9.1 and 9.2, Table 6 |
| S3.9 | What must a partner and an auditor see, and when can each of them decide? | [Study X34](../experiments/two-horizons/README.md), §6.4 |
| S4 | What do block positions and read sets add to an extract? | Sections 3 and 9.3 |
| S5 | Which assumptions extend to other systems and costs? | Sections 3–6, 10.3 and 10.4, Propositions 11–15 in S5 |
| S5.5 | Which of two sets of excesses at U = 8 can occur with five shortest messages at the event minimum? | Theorem 7E, §7.5, whose proof is here |
| S6 | What has been checked and how can the checks be repeated? | Sections 4–8 and Appendix A |
| S7 | How does the execution calculus supply the assumptions? | Section 3 |
| S8 | Which parameters, source sets and hypotheses enter each result? | Sections 3–8 |
| S9 | What holds when some orders are excluded or some content is hidden, and which examples show that the assumptions are needed? | Sections 3–7 and 10.2, Propositions 4 and 8′ and Lemma 4 in S9 |

The [joint-profile note](profiles.md) derives a further consequence of Lemma 6. Theorem 7C describes the range of the **sum** of
the multiplicities. The note characterizes the entire vector at the event minimum, for excesses 0 through U. No proof in the
article uses it.

## Repeating the checks and executions

Companion §S6.3 describes the finite checks. `python checks/verify.py --long`, started in the root of the repository, runs all
of them, and `python checks/verify.py --studies` executes the studies again on ZTES Minimal. The [guide to the
checks](../checks/README.md) explains the programs, the [validation record](../checks/VERIFICATION.md) lists the cases they
cover, and the [map of the article](../PAPER.md) leads from each statement to its program. The [reviewer's
guide](../fabric/REVIEWING.md) explains how to inspect the recorded Fabric ledgers and how to repeat the cases on a new network.

## A separate check of Theorem 8(d)

Run `python supplement/governance_dp.py` from the repository root and compare the output with [governance_dp.json](governance_dp.json). This check compares direct enumeration with the streamwise recurrence after subtracting the known governance contribution from the threshold. It also runs a negative control that omits the subtraction. The adjusted recurrence agreed in all 51,840 cases. The negative control disagreed in 5,920. This is a separate finite check outside the 23 programs above. The proof of the unrestricted claim is in the article.
