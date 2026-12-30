# OEE Blockchain

Executable supplement to *Event Order and the Cost of Auditing Decisions under Evolving Rules*
(manuscript EN 0.9.14).

**Subject.** A party that communicates over a blockchain must often justify a decision while
disclosing no more data than the purpose requires. For personal data within its scope, the GDPR
makes this limit a legal requirement. The subject is the evidence of event order that such
communication needs, first to certify a decision and later to audit it.

**Aim.** An auditor may know which rule applied and what was decided while still lacking the
event order needed to reconstruct the decision's historical basis. How does the evidence chosen
for the decision affect the cost of the audit? The article answers three questions.

1. *Identification.* When does a certificate of the decision already identify its inputs?
2. *Realization.* Which total costs can equally short certificates incur, and how few events does this take?
3. *Complexity.* How hard is it to find, complete and compare such certificates?

**Research mechanism.** The examples are executed on [ZTES Minimal](#related-repositories), for two reasons. A change of the rule
passes the same admission as the acts that the rule governs, so both lie in one record and compare with a decision in the same
way. Every decision can also be replayed deterministically, so the inputs that an audit must recover are well defined (§3.6 of
the article). Runs on Hyperledger Fabric illustrate that the results can be applied in an established environment (§9.1).

For a fixed decision certificate the audit is an instance of minimum disclosure.
The inverse problem asks which costs can coexist for **all shortest certificates**
and how few data events can realize them. With the same individual costs (3, 4, 4),
the excesses {0, 1, 2, 3} require seven events and {0, 3} require thirteen under
Theorem 7′(i). [Lemma 7](checks/examples/changing_rule.py) extends such minima to changing rules. See the [comparison with Li](checks/en-0.9.2/fixed-branch.md)
and the [finite checks](checks/en-0.9.2/README.md).

The [manuscript map](PAPER.md) connects the proofs in the article to the
[technical companion](supplement/README.md), [complete tables](elaborations/README.md),
[verification programs](checks/en-0.9/README.md) and [validation record](checks/VERIFICATION.md).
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
The cost measures the amount of order information needed for a stated purpose.
Legal compliance and the reliability of external observations require separate evidence.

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

The English supplement runs independently with the Python 3.10+ standard library.
Run these commands from the repository root with assertions enabled.

```bash
python checks/examples/article.py --check   # the small examples of the article
python checks/examples/notes.py --check     # the examples of the notes to the proofs
python checks/examples/changing_rule.py --check  # Lemma 7 on changing rules
python checks/examples/appendix.py --check  # the constructions of Appendix A
python checks/examples/table6.py --check    # Table 6, the costs on ZTES Minimal and on Hyperledger Fabric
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
| [`checks/`](checks/README.md) | the [small examples](checks/examples/article.txt), the [EN 0.9.2 checks](checks/en-0.9.2/README.md), the [EN 0.9 checks](checks/en-0.9/README.md), the original finite checks and the reviews of earlier manuscript versions |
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

The current manuscript is EN 0.9.14. The numbers 1.25 to 1.38 below belong to the series of internal manuscripts that ended with
version 1.40, before the English series EN 0.x began. They are earlier than EN 0.9.14, and [`LEGACY-NUMBERS.md`](LEGACY-NUMBERS.md)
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
