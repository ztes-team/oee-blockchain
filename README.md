# OEE Blockchain

Executable supplement to *Event Order and the Cost of Auditing Decisions under Evolving Rules*
(manuscript EN 0.9.19).

**Subject.** A party that communicates over a blockchain must often justify a decision
while disclosing no more data than the purpose requires. When personal data fall within
the scope of the GDPR, this limit is a legal requirement. We study the evidence of event
order that such communication requires, first to certify a decision and later to audit it
(§§1 and 9.1).

Machine-to-machine (M2M) payments are the running example. A device may have to establish
that a user granted consent before the payment. A later audit may also have to establish
whether the user had renewed that consent by then. The parties know the events but see
only part of their order.

**Aim.** An auditor may know which rule applied and what was decided while still lacking the
event order needed to reconstruct the decision's historical basis. How does the evidence chosen
for the decision affect the cost of the audit? The article answers three questions.

1. *Identification.* When does a certificate of the decision already identify its inputs?
2. *Realization.* Which total costs can equally short certificates incur, and how few events does this take?
3. *Complexity.* How hard is it to find, complete and compare such certificates?

**Research mechanism.** We use [ZTES Minimal](#related-repositories) as the primary tool
for the analysis. A rule change and the acts it governs enter the same record under
one admission law. Deterministic replay recovers the verdict for an admitted candidate
on its original prefix. For a rejected attempt, the candidate and the point of
evaluation must be available separately. We vary event order on ZTES, extract
the decision and its inputs from each run and compute the certificates and
their costs from these observations (§3.6). Archived Hyperledger Fabric runs
illustrate how a blockchain can supply part of the evidence through its blocks
and read sets (§9.1).

For a nonempty shortest message S and a finite audit cost, retain S and exclude every history
with a different historical basis by disclosing a comparison on which it differs.
In [Li’s minimum-disclosure model](checks/en-0.9.2/fixed-branch.md) with unit costs
and no defeaters, the optimum for this branch is the total K(S), including S.
The audit needs K(S) − |S| further comparisons. In the [two rules of §7.3](checks/en-0.9.16/README.md),
confirming that X, Y and Z precede the decision costs three comparisons. Both
rules require four more for the audit. Only the first rule also admits ABC as
a shortest message, at a total cost of four (§9.2).

In the inverse problem a single partial order and rule must generate the family
of shortest certificates and realize **exactly the prescribed set of totals**
across that family. We seek the
minimum number of data events that makes this possible.

Write a and b for the minimum costs of certifying the decision and its historical
basis separately. Let d be the cost of certifying the basis given the decision alone.
With constant activation, all comparisons available and every linear extension
realizable (H2), Theorem 7′(i) gives two different minima at (a, b, d) = (3, 4, 4).
If the set of excesses K(S) − b is {0, 1, 2, 3}, the minimum is seven data events.
If it is {0, 3}, the minimum is thirteen.
[Restricting the possible cuts](checks/en-0.9.15/README.md) can reduce the second
count to seven. The [117-cut example](checks/en-0.9.16/README.md) attains that
count even with all the local audit witnesses H2′(V) at the actual cut.

When governance and data cuts combine freely under H1–H5 and all
governance signs are available, fixing the activation subtracts the number γ of
unresolved governance boundaries from both a and b. It preserves d, the excesses
and their multiplicities ([Lemma 7](checks/examples/changing_rule.py)). With all
signs available and γ = 1 the same two minima therefore apply at (4, 5, 4).

Citations can constrain the positions of rule changes relative to data. Lemma 8
treats these linked changes by counting the unresolved governance boundaries
as required data events at fixed activation. In [X31](experiments/citations-on-ztes/README.md),
the shorter payment attains the minimum of five data events for (a, b, d) = (3, 4, 4)
and totals 4 through 7 when two changes are open. With the full payment, checking
citations saves one to three audit comparisons at all 48 matched cuts after the
first change. These numbers refer to comparisons with the debit decision D.

The verifier sees a reduct of the execution record. Here a and b count extra
comparisons with D in that reduct. In [X30](experiments/settlement-on-ztes/README.md),
a = b = 3 concerns two evidence costs at the full actual cut. The verifier still lacks
the global position of D. Given the complete order and D's position, both costs
vanish. These numbers do not measure the work of executing or replaying a transaction.

For a = b, §§7.4–7.5 give a cycle criterion and constructions for sets
with gaps (Theorem 7D). Theorem 7E separates the two minimizations.
At fixed activation with H1–H5, Z = V, a = b ≥ 8 and d = U = 8, both
{0, 2, 4, 5, 8} and {0, 3, 4, 6, 8} require at least b + 25 data events.
At that minimum, the first set needs six shortest messages and the second
needs five. Realizing the first set with exactly five requires one more event.
[Companion §S5.5](supplement/README.md) gives the full argument.
The successive minima for arbitrary sets with gaps remain open (§9.3).

The [manuscript map](PAPER.md) connects the proofs in the article to the
[technical companion](supplement/README.md), [complete tables](elaborations/README.md),
[verification programs](checks/README.md) and [validation record](checks/VERIFICATION.md).
The [joint-profile criterion](supplement/profiles.md) is a separate mathematical note.
The [software citation](CITATION.cff) retains the software version independently of the manuscript number.

## Beyond payments

The model applies when a recorded proposal and the rule in force determine admission.
A proposal can come from a nondeterministic process. The record retains the proposal
actually evaluated. Governance events determine the active rule, and the contract
specifies which local prefixes form the historical basis of the decision. A verifier
with incomplete order information learns the signs of the disclosed comparisons.
The choice of comparisons carries no additional signal.

Companion S5 discusses applications to access control and agents that use tools.
The cost counts explicit comparisons. A single comparison can imply several others.
The count alone cannot establish how much the recipient can infer, whether the
disclosure meets data minimization requirements or how reliable the observations are.

## Start here

| What would you like to do? | Where to start |
|---|---|
| Inspect individual cases, experiments and their complete tables | [The elaborations](elaborations/README.md) |
| Find the code behind a section, statement, table or figure of the article | [`PAPER.md`](PAPER.md) |
| See the question, the results and what they show | [The order-evidence study](experiments/order-evidence/README.md) |
| See the design, registered before the first run | [`DESIGN.md`](experiments/order-evidence/DESIGN.md) |
| See the systems the study executes | [Systems](examples/README.md) |
| Recompute the small examples of the article | [`article.py`](checks/examples/article.py) and its [table](checks/examples/article.txt) |
| Read the remarks and examples that accompany the proofs | [Notes to the proofs](elaborations/proof-notes.md) |
| Check all X31 cut boundaries and the exact savings by phase | [EN 0.9.18 checks](checks/en-0.9.18/README.md) |
| Test linked changes and the equal-cost constructions in §§7.3 and 7.5 | [EN 0.9.17 checks](checks/en-0.9.17/verify.py) |
| Compare the two rules for XYZ and test local witnesses in §7.3 | [EN 0.9.16 guide](checks/en-0.9.16/README.md) and [program](checks/en-0.9.16/verify.py) |
| Check the seven- and thirteen-event examples and distinguish cuts from orders in X30 | [Scope of H2](checks/en-0.9.15/README.md) |
| Check fixed branches and enumerate all nondecreasing rules on the six-event order | [EN 0.9.2 verification guide](checks/en-0.9.2/README.md) |
| Reproduce the EN 0.9 results on event counts, message counts and complexity | [EN 0.9 verification guide](checks/en-0.9/README.md) |
| Follow the full-interval construction in Theorem 7C | [Companion to Elaboration 8](elaborations/full-interval.md) |
| Run the original finite checks and the subsequent reviews | [Guide to the checks](checks/README.md) |
| See the companion's example of a debit under a changing rule, executed | [The system and its design](systems/debit-rule-change/DESIGN.md) |
| See whether a consignee can detect a wrong temperature report | [The cold-chain probe](experiments/cold-chain/README.md) |
| See the same contract executed on Hyperledger Fabric | [Verification on Fabric](fabric/README.md) |
| Check the Fabric results as a reviewer | [The reviewer's guide](fabric/REVIEWING.md) |
| See whether a certificate can be purpose-limited and still audit-ready | [Purpose limitation (X24)](experiments/purpose-limitation/README.md) |
| See two shortest certificates whose audits cost three and five comparisons, never four | [A settlement on ZTES Minimal (X30)](experiments/settlement-on-ztes/README.md) |
| See what an audit saves when a consent cites the rule it accepts | [Citations on ZTES Minimal (X31)](experiments/citations-on-ztes/README.md) |
| See what the block of a decision on Fabric already discloses (Table 6) | [The read set of the decision (X28)](experiments/fabric-read-set/README.md) |
| See the payment model executed in every order, with consent revoked or renewed | [Consent on ZTES Minimal (X29)](experiments/consent-on-ztes/README.md) |
| Reproduce the studies and finite checks | [Run it](#run-it) |
| Find the substrate and the other applications | [Related repositories](#related-repositories) |
| See what changed | [Changelog](CHANGELOG.md) |

## Run it

The finite checks below use the standard library of Python 3.10 or later.
Run these commands from the repository root with assertions enabled.

```bash
python checks/examples/article.py --check   # the small examples of the article
python checks/examples/notes.py --check     # the examples of the notes to the proofs
python checks/examples/changing_rule.py --check  # Lemma 7 on changing rules
python checks/examples/appendix.py --check  # the constructions of Appendix A
python checks/examples/table6.py --check    # Table 6, the costs on ZTES Minimal and on Hyperledger Fabric
python checks/en-0.9.15/verify.py          # H2, restricted cuts and the settlement on ZTES
python checks/en-0.9.18/check_X31_orders.py  # X31 cut counts, boundaries and savings
python checks/en-0.9.17/verify.py          # Lemma 8, Theorems 7D and 7E, study X31
python checks/en-0.9.16/verify.py          # local witnesses, Lemma 7 and Li’s fixed branch
python checks/en-0.9.2/verify.py           # fixed certificates and six-event families
python checks/en-0.9/verify.py --interval  # eight checks for excesses 0 through U
python checks/en-0.9/verify.py profiles criterion profile_realizations
python checks/en-0.9/verify.py             # 23 programs and 27 reference files
```

The experiments and the full test suite also use the dependencies below.

```bash
python -m pip install -r requirements.txt             # Python 3.12 or later, ZTES Minimal 0.1.5
python experiments/order-evidence/run.py --check      # computes every result again and compares
python -m pytest -q                                   # the checks of the systems, the study and the finite checks
python checks/run.py                                  # twelve original checks using the standard library
python experiments/purpose-limitation/run.py --check  # study X24
python experiments/fabric-disclosure/run.py --check   # study X25, on the recorded ledgers
python experiments/fabric-read-set/run.py --check     # study X28, on the recorded ledgers
python experiments/consent-on-ztes/run.py --check     # study X29, 69 executions
python experiments/settlement-on-ztes/run.py --check  # study X30, 94 executions
python experiments/citations-on-ztes/run.py --check   # study X31, 396 executions
python checks/review-v1.31/audit_formal.py --check
python fabric/verify.py fabric/ledgers/cloud-2026-12-25 --quiet
python fabric/verify.py fabric/ledgers/testnet-2026-12-25 --quiet
python fabric/signatures.py fabric/ledgers/cloud-2026-12-25 fabric/ledgers/testnet-2026-12-25
```

Three additional checks and the cold-chain probe require an unmodified checkout of
ZTES Minimal 0.1.5. Use the pinned revision below.

```bash
git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python checks/run.py --ztes .ztes-minimal             # fifteen checks from the original supplement and its review
python experiments/cold-chain/check.py --ztes .ztes-minimal
```

## What is here

| Path | Contents |
|---|---|
| [`experiments/order-evidence/`](experiments/order-evidence/README.md) | the study: its registered design, the driver `run.py`, the stored results and their digests |
| [`elaborations/`](elaborations/README.md) | the index of 18 elaborations, detailed tables and cases, the [full-interval construction](elaborations/full-interval.md), the [notes to the proofs](elaborations/proof-notes.md) and the program that draws the four figures of the article |
| [`checks/`](checks/README.md) | the [small examples](checks/examples/article.txt), the [EN 0.9.17 checks](checks/en-0.9.17/verify.py), the [EN 0.9.16 checks](checks/en-0.9.16/README.md), the [EN 0.9.15 checks](checks/en-0.9.15/README.md), the [EN 0.9.2 checks](checks/en-0.9.2/README.md), the [EN 0.9 checks](checks/en-0.9/README.md), the original finite checks and the reviews of earlier manuscript versions |
| [`experiments/cold-chain/`](experiments/cold-chain/README.md) | an exploratory probe: a wrong maximum temperature, accepted or rejected depending on what the record keeps |
| [`examples/`](examples/README.md) | `payment` and `passage/snapshot`, copied unchanged from ZTES Minimal 0.1.5, with their digests |
| [`fabric/`](fabric/README.md) | the same contract on Hyperledger Fabric (study X23): chaincodes, client, scripts, six cases, the recorded ledgers, an independent verifier and a check of the signatures; every prediction holds on both recordings (cloud and laptop) |
| [`experiments/purpose-limitation/`](experiments/purpose-limitation/README.md) | study X24: whether a minimum certificate for the decision discloses the basis beyond its purpose, and what purpose limitation costs if an audit follows |
| [`experiments/fabric-disclosure/`](experiments/fabric-disclosure/README.md) | study X25: positions, pairs, blocks and bytes that the comparisons of the model cost on the recorded Fabric ledgers, without the read sets; corrected by X28 |
| [`experiments/fabric-read-set/`](experiments/fabric-read-set/README.md) | study X28: what the block of the decision itself discloses, and the minimum number of blocks that establish the decision and its basis |
| [`experiments/consent-on-ztes/`](experiments/consent-on-ztes/README.md) | study X29: the payment model with revocation and renewal of consent, executed in every order; the counts in companion S2 from the records |
| [`experiments/settlement-on-ztes/`](experiments/settlement-on-ztes/README.md) | study X30: a settlement for two metering devices under a changing rule, executed for every cut; the gap in the audit costs of §7.2 |
| [`experiments/citations-on-ztes/`](experiments/citations-on-ztes/README.md) | study X31: what an audit saves when consents cite the terms they accept and changes of the rule cite the objections they answer, executed for every cut |
| `systems/` | systems of this repository, executed on ZTES Minimal: [a debit under a changing rule](systems/debit-rule-change/DESIGN.md), [consent under a changing rule](systems/consent-renewal/DESIGN.md), [a settlement for two devices](systems/settlement/DESIGN.md) and a payment under terms that change twice, [with citations](systems/terms/DESIGN.md) and with [the terms as data](systems/terms-as-data/DESIGN.md) |
| `tests/` | the copies match their digests, each system meets its expected end and replays, every prediction of the study holds, the finite checks give their stored results, and every table of the elaborations equals the stored numbers |
| [`PAPER.md`](PAPER.md) | the map from the sections, statements, tables and figures of the article and its companion to the repository; [`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md) translates the numbers of earlier manuscripts |

## The results in brief

### Certificates and inverse problems

Suppose that certifying the activation and verdict costs less than identifying the
historical basis. Assume H1–H5, constant activation and access to all comparisons
with the decision. If the possible excesses are exactly 0 through U, the minimum
number of data events is **b + U**, where b is the cost of identifying the basis
directly. At that minimum, one pairing of events with boundary events describes all
shortest certificates. The converse in Lemma 6 constructs a rule for every admissible
family. [Theorem 7C](elaborations/full-interval.md) gives sharp bounds on the number
at each cost. Changing the rule on one fixed order realizes every integer between the
two extrema of the total count.

For direct sources Z = R with local witnesses H2′(R), a shortest certificate
within the audit boundary M ∪ N always attains the least total cost b
(Proposition 6(b)). Use the unresolved predecessors maximal under the known
order and the unresolved successors minimal under it. An endpoint of one
stream can cease to be extremal because of a comparison across streams.

The [profile note](supplement/profiles.md) addresses a distinct question. For
(a,b,d,U) = (3,4,4,2), both (3,6,1) and (4,5,1) sum to ten and meet the separate
rank and incidence bounds. Only (4,5,1) can arise. The [independent programs](checks/en-0.9/README.md)
compare the combinatorial conditions with direct enumeration.

### What the execution studies measure

* In the [payment study](experiments/order-evidence/README.md#results), the second
  transfer requires one comparison for the decision and two or three for
  its basis. A known scheduling restriction reduces the latter cost from three to
  two. Retaining the initial certificate still requires three comparisons in total.
  In the passage example, 46 placements give ten possible bases. The verdict
  requires no comparison, while the prefix requires one at either end and two in the
  interior. All 16 registered predictions hold on the specified domains.
* In [the consent model](experiments/consent-on-ztes/README.md), 69 executions
  reproduce the results for 355 orders and 997 pairs. The [purpose study](experiments/purpose-limitation/README.md)
  considers 170 pairs from [Elaboration 4](elaborations/04-renewal-of-consent.md).
  Restricting the first disclosure costs zero, one or two additional comparisons at
  audit in 104, 60 and 6 pairs, respectively.
* In [the settlement](experiments/settlement-on-ztes/README.md), 94 executions cover every cut of nine events. Two shortest
  certificates of the same decision lead to audits of three and five comparisons in total, and none to four.
* The [Fabric read-set study](experiments/fabric-read-set/README.md) clarifies how
  the disclosure unit changes the cost. Including the recorded read versions, the
  decision block suffices for the verdict and the basis may need one further block.
  The [earlier estimate](experiments/fabric-disclosure/README.md) of two to five
  blocks applies to the restricted extract that omits read sets.
* The [debit system](systems/debit-rule-change/DESIGN.md) records three accepted
  debits and a rule change. It rejects a duplicate number and a debit without
  sufficient funds. In the [cold-chain study](experiments/cold-chain/README.md),
  retaining only the reported maximum can leave accurate and inaccurate reports
  indistinguishable on replay. Retaining the samples makes the discrepancy detectable.

### Provenance of earlier checks

The [original checks](checks/README.md) include all 336 admissible combinations
of least and greatest total costs through b = 6. Historical reports cover
[complexity and extensions](checks/review-v1.31/README.md),
[variants under H2](checks/review-v1.35/README.md),
[verification without event contents](checks/review-v1.36/README.md) and the
[corrections to version 1.38](checks/review-v1.38/README.md).
The [current validation record](checks/VERIFICATION.md) distinguishes tested
domains from the general claims established in the proofs.

## History

The current manuscript is EN 0.9.19. The numbers 1.25 to 1.38 below belong to the series of internal manuscripts that ended with
version 1.40, before the English series EN 0.x began. They are earlier than EN 0.9.19, and [`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md)
translates their section and table numbers.

The study was registered and first run in ZTES Minimal on 24 December 2026, as its study X4, and
moved here the same day with its history: the commit that registered the design comes first. Its
results are the same, computed again on ZTES Minimal 0.1.5 with the copied systems.

The finite checks and the cold-chain probe were added on 25 December 2026 from the working material
of the paper's authors: the checks are the supplement of manuscript version 1.25, the probe its
companion; both give their stored results again on ZTES Minimal 0.1.5.

The verification on Hyperledger Fabric, study X23, was registered, executed and recorded twice on
25 December 2026, in the cloud workspace of the authors' session and on their laptop
([results](fabric/README.md#results)). Studies X24 and X25 were registered and run the same day, for
manuscript version 1.30. The checks of the statements added in version 1.31 followed on the same day.

An independent review of manuscript 1.34 and of this repository found one error in study X25 and several gaps.
Studies X28 and X29, the check of the signatures and the checks of manuscript 1.35 answer it. Manuscript 1.36
returns three ideas of the first full draft (1.16) in the terms of the present model.

## Related repositories

This section holds the links to the other repositories of the ZTES team.

* [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with Axiom 0, the record,
  R1 and R2, the examples of the base paper and its registered studies (release 0.1.5,
  https://doi.org/10.5281/zenodo.25577484).
* [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and
  their experiments on the same substrate.
* [OEE History and Creation](https://github.com/ztes-team/oee-history-creation): Seobe, the
  executable instance of the ontology of history and creation; its circle dance draws on this study.
* [OEE Evolutive Consensus](https://github.com/ztes-team/oee-evolutive-consensus): the executable
  supplement of *Evolutive consensus for agentic AI*, with the registered studies X5–X17 and X19–X21
  (release 0.1.0, https://doi.org/10.5281/zenodo.25642899).
* [The ZTES team](https://github.com/ztes-team): all repositories, the papers and the team.

## Authorship

The [ZTES team](https://github.com/ztes-team). Parts of the code and documentation were prepared with
the help of AI assistants (Claude, ChatGPT). The current materials are prepared for author review.

## License

Code: MIT, see [LICENSE](LICENSE). Records, results and documentation: CC BY 4.0, see
[LICENSE-DATA.md](LICENSE-DATA.md).

## Notice

This repository is research software, a supplement to scientific papers. It is provided as is, for
research and teaching, with no warranty that it is correct or fit for any purpose. It is not designed
for use where an error could cause harm; whoever uses it does so at their own risk, and the authors
accept no liability for any use of it.
