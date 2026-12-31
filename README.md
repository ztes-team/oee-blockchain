# OEE Blockchain

Programs, registered studies, recorded ledgers and the online companion of the article
*Event Order and the Cost of Auditing Decisions under Evolving Rules* (manuscript EN 0.9.28).

## The subject

A party that communicates over a blockchain must often justify a decision while disclosing no more data than the
purpose requires. When personal data fall within the scope of the GDPR, this limit is a legal requirement. The ledger keeps
the history on which the decision was made. A business partner and a later auditor each see only a part of it, their *event
horizon*. We study the design of these two horizons: which evidence of event order the partner needs to accept the decision, and
what the auditor needs in addition to reconstruct what the rule had read, all of it or a part.

Machine-to-machine payments are the running example. Suppose that a user grants consent and later renews it, that both
events precede a payment, and that the rule asks only for the grant. The auditor must also learn which consent was the
latest. Both parties know the events. Their order relative to the payment is what has to be disclosed.

| The issuer discloses | Does it certify the decision? | What the audit still needs | Comparisons in total |
|---|---|---|---:|
| the grant precedes the payment | yes | the place of the renewal | 2 |
| the renewal precedes the payment | yes, because the grant came earlier | nothing | 1 |

Both messages are equally short, and yet the first leads to twice as many comparisons in total. The cheaper way has a price. The
second message reveals which consent was the latest, although the decision does not require it. The article asks when such
differences occur, how large they can be and how hard it is to find the best choice.

The rule itself can change too. In the figure the debit D leaves the same balance in both histories. Only its order
relative to the rule change G shows which rule applied.

![Two histories with the same balance. In the first the rule change G precedes the debit D, in the second it follows D.](elaborations/figures/figure-1-two-histories.svg)

## The results

| Question | Answer in the article |
|---|---|
| **Identification.** When does a certificate of the decision already identify what the rule had read? | Exactly when every exchange of the decision with a neighboring event that changes the rule's inputs also changes the decision (Proposition 1, §4). |
| **Realization.** Which audit costs can equally short certificates have, and how few events does this take? | Theorem 7 (§7.2) lists the possible sets of costs. Theorem 7′ (§7.3) gives the least number of data events for each set when the decision costs less than the audit. When the decision costs 3 and the audit 4, for example, the excesses {0, 1, 2, 3} need seven events and {0, 3} need thirteen. When the two costs are equal, the least number can depend on the cycles of a graph (Theorems 7″–7E, §§7.4 and 7.5). If the partner may see less than the auditor, the decision can cost more than the whole audit (Proposition 8″, §6.4). |
| **Complexity.** How hard is it to find and compare such certificates? | Detecting that two shortest certificates differ in audit cost is Θ₃ᵖ-complete for Boolean circuits (Theorem 9′, §8.4). |

Each answer holds under stated assumptions, listed in Table 3 of the article. In the first two rows all comparisons are
available and every order compatible with the verifier's knowledge can occur (H2).

These terms and letters recur in all guides.

| Term | Meaning |
|---|---|
| decision D, cut | the evaluated instruction; the events that precede it |
| comparison | one disclosed fact, "x precedes D" or "x follows D" |
| Q | what the certificate shows: the rule in force and its verdict |
| B, historical basis | what the audit reconstructs: the rule in force and the exact events it had read |
| a, b, d | the least numbers of comparisons that establish Q, that establish B, and that establish B once Q is known |
| horizon of a verifier | the events it knows with the known part of their order, and the comparisons with D that it may receive (Definition 5′) |
| K(S), audit cost of S | the comparisons disclosed by the end of the audit when the message S comes first; b is the audit minimum |
| shortest message | a certificate for Q with the least possible number of comparisons, a |
| excess | what an audit that starts from a given shortest message costs above b |

## What follows for practice

The article derives this guidance under stated conditions (§10.3).

* **Issuers of evidence** should first settle whether the evidence serves the decision alone or also a later audit. If an
  audit is expected and the purpose allows the disclosure, they confirm the last event establishing each required fact, in
  the example above the renewal. If the purpose covers the decision alone, they confirm the grant, and the audit costs more.
  If every order compatible with the known one can occur, a shortest certificate that reveals nothing beyond the decision
  leads to the largest total, a + d, for all permissions and for partial audits too (§§6.2 and 6.4).
* **Contract designers** should declare the streams that each rule reads and the comparisons that each verifier may receive,
  and record changes of the rule and of these permissions together with the acts they govern. Consents that cite the rule they accept shorten the audit, but they
  disclose the citation and exclude the orders in which a proposal precedes the entry it cites.
* **Auditors** need the last events before the decision and the first ones after it on the required streams, but only
  those whose position neither the known order nor another such event settles. An audit with a narrower purpose should ask
  only for the streams it examines (§6.4).

## The method

[ZTES Minimal](#related-repositories) is the primary tool of the analysis, for two reasons. A change of the rule enters
the same record as the acts it governs, so both compare with a decision in the same way. Every admitted decision can
also be replayed deterministically, so its inputs are well defined. We execute a scenario in many event orders, read the
decision and its inputs from each record and compute the costs from these observations (§3.5). Recorded runs on
Hyperledger Fabric illustrate the same costs on an established platform (§9.3).

Each study was registered in a `DESIGN.md` before its program was written.

| Study | Question | Finding |
|---|---|---|
| [X4, order evidence](experiments/order-evidence/README.md) | What does it cost to certify and audit a second transfer? | One comparison certifies the decision, and two or three identify its basis. A known scheduling rule lowers the least audit cost from three to two, yet the only shortest certificate still leads to three. |
| [X29, consent](experiments/consent-on-ztes/README.md) | What happens when consent is revoked or renewed? | 69 executions reproduce the costs for all 355 partial orders of the model. |
| [X30, settlement](experiments/settlement-on-ztes/README.md) | Can the audit costs of one decision have a gap? | Yes. Two shortest certificates lead to three and five comparisons, and none to four. |
| [X31, citations](experiments/citations-on-ztes/README.md) | What does an audit save when consents cite the rule and rule changes cite the objection? | One to three comparisons at every one of the 48 positions after the first change. The article calls this study the metered payment. |
| [X34, two horizons](experiments/two-horizons/README.md) | What must a partner see to accept a payment, and what an auditor to examine it? | The partner and two auditors are abstractions and wait until their horizons suffice. If one comparison is withheld from the partner alone, the decision costs three comparisons and the whole audit one. |
| [X24, purpose limitation](experiments/purpose-limitation/README.md) | Can a certificate disclose nothing beyond its purpose and still be ready for audit? | Only when d = 0. In the payment model the restriction adds zero, one or two comparisons at audit. |
| [X23, Hyperledger Fabric](fabric/README.md) | Do the costs reappear on an established platform? | Yes, in six cases recorded on two networks. All registered predictions hold. |
| [X28, read sets](experiments/fabric-read-set/README.md) | What does the block of a decision already disclose? | It suffices for the decision. The basis needs at most one further block. The design records one expected value that failed. |
| [X25, comparisons on Fabric](experiments/fabric-disclosure/README.md) | What do the comparisons cost in blocks and bytes without read sets? | Two to five blocks. X28 corrects this estimate for the full block. |

The [cold-chain probe](experiments/cold-chain/README.md) is a small exploratory example outside payments and outside the article.

## Where to start

| If you want to | Open |
|---|---|
| go from a section, theorem, table or figure of the article to its program or data | [the map of the article](PAPER.md) |
| read the applications, extensions and tables of notation | [the companion](supplement/Companion.pdf) and [its guide](supplement/README.md) |
| see complete tables and single cases, worked out | [the elaborations](elaborations/README.md) |
| check a statement on finite cases | [the guide to the checks](checks/README.md) |
| know exactly which cases were tested, and when | [the validation record](checks/VERIFICATION.md) |
| review the Fabric results or repeat them on a new network | [the reviewer's guide](fabric/REVIEWING.md) |
| translate a number from an earlier manuscript | [earlier numbers](LEGACY-NUMBERS.md) |
| see what changed and how the repository came about | [the changelog](CHANGELOG.md) |

## Run it

The finite checks need Python 3.10 or later and nothing else. This command takes under a minute and prints one line
for each check:

```bash
python checks/verify.py
```

The studies execute their systems on ZTES Minimal 0.1.5 and need Python 3.12 or later:

```bash
python -m pip install -r requirements.txt
python checks/verify.py --studies     # eight studies, each compared with its stored results
python -m pytest -q                   # the complete test suite, several minutes
```

Three of the original checks and the cold-chain probe read an unmodified checkout of ZTES Minimal 0.1.5:

```bash
git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python checks/run.py --ztes .ztes-minimal
python experiments/cold-chain/check.py --ztes .ztes-minimal
```

The [guide to the checks](checks/README.md) explains each program and the two long suites.

## What is where

| Path | Contents |
|---|---|
| [`supplement/`](supplement/README.md) | the companion as Word and PDF, a note on [joint profiles](supplement/profiles.md) and the program that typesets the PDF |
| [`elaborations/`](elaborations/README.md) | nineteen numbered elaborations, the [notes to the proofs](elaborations/proof-notes.md) and the figures of the article |
| [`checks/`](checks/README.md) | the finite checks of the theorems, by subject, and the original supplement |
| `experiments/` | the studies in the table above: design, program, stored results |
| `systems/` | the systems that X29–X31, X34 and companion §S3.1 execute: [debit under a changing rule](systems/debit-rule-change/DESIGN.md), [consent](systems/consent-renewal/DESIGN.md), [settlement](systems/settlement/DESIGN.md), and a payment under changing terms, [with citations](systems/terms/DESIGN.md) and [with the terms as data](systems/terms-as-data/DESIGN.md), and [a payment with its partner and auditors](systems/two-horizons/DESIGN.md) |
| [`examples/`](examples/README.md) | the two systems that X4 executes, copied unchanged from ZTES Minimal |
| [`fabric/`](fabric/README.md) | chaincode, client, cases, recorded ledgers and an independent verifier |
| `tests/` | tests of the systems, studies, checks, tables and links |

## Scope

The model applies whenever a recorded proposal and the rule in force determine admission. The proposal can come from a
nondeterministic process, such as an AI agent, because the record keeps the proposal actually evaluated. Companion S5
discusses access control and agents that use tools.

The cost counts explicit comparisons. One comparison can imply several others, so the count alone does not show how much
a recipient can infer or whether a disclosure is lawful. The finite checks and executions test the statements on
specified cases. The general claims rest on the proofs in the article and its companion. All data are synthetic.

## Related repositories

* [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with the record, its requirements R1 and R2
  and the examples of the base paper (release 0.1.5, https://doi.org/10.5281/zenodo.25577484).
* [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and their experiments on
  the same substrate.
* [OEE History and Creation](https://github.com/ztes-team/oee-history-creation): Seobe, the executable instance of the
  ontology of history and creation.
* [OEE Evolutive Consensus](https://github.com/ztes-team/oee-evolutive-consensus): the executable supplement of
  *Evolutive consensus for agentic AI* (release 0.1.0, https://doi.org/10.5281/zenodo.25642899).
* [The ZTES team](https://github.com/ztes-team): all repositories, the papers and the team.

The article builds on version 8 of the [base paper](https://doi.org/10.5281/zenodo.25839099).

## Citation, authorship and license

Cite the software by [`CITATION.cff`](CITATION.cff). Its version number is independent of the number of the manuscript.

The author is the [ZTES team](https://github.com/ztes-team). Parts of the code and documentation were prepared with the
help of AI assistants (Claude, ChatGPT).

Code is under the [MIT license](LICENSE). Records, results and documentation are under
[CC BY 4.0](LICENSE-DATA.md).

This is research software and a supplement to scientific papers. It is provided as is, for research and teaching, with
no warranty that it is correct or fit for any purpose. It is not designed for use where an error could cause harm.
Whoever uses it does so at their own risk, and the authors accept no liability for any use of it.
