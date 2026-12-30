# Online companion to Event Order and the Cost of Auditing Decisions under Evolving Rules

Manuscript EN 0.9.14. The article contains the definitions, statements and proofs of Theorems 1–9′. This directory supplies the applications, extensions and computational evidence. All program commands below start at the repository root.

## Reading the companion

The [online companion](Companion.pdf) follows the article's notation. The [Word file](Companion.docx) is its source, and [`make_pdf.py`](make_pdf.py) typesets the PDF from it. Section numbers with an S refer to the companion. Unprefixed section numbers refer to the article unless an external source is named. Tables S4–S18 retain the numeric identifiers used by the older application reports. For example, the article's Table 4 gives event and message minima, while Table S4 describes the evidence exchange.

| Companion | Question | Link to the article |
| --- | --- | --- |
| S1 | Which inputs must an auditor recover for a debit? | Sections 3–5, among them Corollary 3 |
| S2 | How do the verdict, activation and basis differ in the finite payment model? | Sections 4–6 |
| S3 | How do retries and restrictions on schedules change the available cuts, and how does the choice of evidence change the audit of a settlement? | Sections 3.6, 5–6, 7.2 and 9.1, Propositions 10 and 10′ in S3 |
| S4 | What do block positions and read sets add to an extract? | Sections 3 and 9 |
| S5 | Which assumptions extend to other systems and costs? | Sections 3–6 and 9.1, Propositions 11–15 in S5 |
| S6 | What has been checked and how can the checks be repeated? | Sections 4–8 and Appendix A |
| S7 | How does the execution calculus supply the assumptions? | Section 3 |
| S8 | Which parameters, source sets and hypotheses enter each result? | Sections 3–8 |

The [joint-profile note](profiles.md) derives a separate corollary of Lemma 6. Theorem 7C characterizes the range of the **sum** of the multiplicities. The note tests the entire vector at the event minimum for an interval of excesses starting at zero. No proof in the article uses the additional corollary.

## New checks in companion §S6.3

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
python checks/en-0.9.2/verify.py
python checks/en-0.9/verify.py
python checks/en-0.9/verify.py --interval
python checks/en-0.9/verify.py profiles criterion profile_realizations
```

The first two commands recompute the small examples of the [article](../checks/examples/article.txt) and of the [notes to its proofs](../elaborations/proof-notes.md). The last two select subsets of the EN 0.9 suite. Counts from overlapping checks cannot be added to obtain a number of distinct instances. The [Fabric guide](../fabric/REVIEWING.md) distinguishes inspection of recorded ledgers from execution on a new network. The [original checks](../checks/README.md) cover the earlier studies and the optional ZTES Minimal replay.

The earlier studies remain as historical records of experiments and their design. Their numbering and release information are local to the corresponding study. For the article use the section map above and the current index. The data and code retain their respective licenses.

## A separate check of Theorem 8(d)

Run `python supplement/governance_dp.py` from the repository root and compare the output with [governance_dp.json](governance_dp.json). This check compares direct enumeration with the streamwise recurrence after subtracting the known governance contribution from the threshold. It also runs a negative control that omits the subtraction. The adjusted recurrence agreed in all 51,840 cases. The negative control disagreed in 5,920. This is a separate finite check outside the 23 programs above. The proof of the unrestricted claim is in the article.
