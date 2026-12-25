# OEE Blockchain: minimal evidence of event order for deterministic agents under evolving rules

**An agent's decision is admitted by the rule in force and recorded once. A verifier that receives
the complete local streams of a record, but not their order, may know the outcome of the decision and
still not know the history it rests on. This repository measures how much evidence of order such a
verifier needs, on systems executed by the OEE calculus and on Hyperledger Fabric, and checks the
paper's results on orders and costs on every case of bounded size. The worked domain is
machine-to-machine payment on a blockchain; the results do not depend on it.**

It is the executable supplement of a paper in preparation, *Minimal Evidence of Event Order for
Deterministic Agents under Evolving Rules* (titled *Deterministic Admission and Minimal Evidence of
Event Order for M2M Payments on Blockchains with Evolving Rules* up to version 1.27), and runs on
[ZTES Minimal](#related-repositories), the substrate of the calculus, at a pinned release.
The paper
states every definition, result and proof and describes each experiment; the
[elaborations](elaborations/README.md) hold the complete tables and cases behind it, under the numbers the paper
uses. [`PAPER.md`](PAPER.md) maps the sections and tables of every version.

## Beyond payments

The model needs five properties of the system in which an agent decides: a deterministic criterion
admits proposals into a shared record (the proposal itself may come from a nondeterministic agent,
such as a language model, if the judged proposal is recorded); rules change only by admitted
governing events; events belong to named local streams; a contract or policy names the prefixes a
decision rests on; and the verifier knows only part of the order between streams. Access control
under changing policies, compliance monitoring and tool-using agents have them as well (Proposition 11
of the manuscript). The least number of confirmations a goal needs measures how much
order information its purpose requires, a technical measure of the data minimisation principle of
the GDPR, Art. 5(1)(c); it is not a claim of legal compliance.

## Start here

| What would you like to do? | Where to start |
|---|---|
| Read more than the paper says about a model, a table or an experiment | [The elaborations](elaborations/README.md) |
| Find the code behind a section or table of the paper, in any version | [`PAPER.md`](PAPER.md) |
| See the question, the results and what they show | [The order-evidence study](experiments/order-evidence/README.md) |
| See the design, registered before the first run | [`DESIGN.md`](experiments/order-evidence/DESIGN.md) |
| See the systems the study executes | [Systems](examples/README.md) |
| Check the paper's results on orders and costs | [The finite checks](checks/README.md) |
| See the paper's example of a debit under a changing rule, executed | [The system and its design](systems/debit-rule-change/DESIGN.md) |
| See whether a consignee can detect a wrong temperature report | [The cold-chain probe](experiments/cold-chain/README.md) |
| See the same contract executed on Hyperledger Fabric | [Verification on Fabric](fabric/README.md) |
| Check the Fabric results as a reviewer | [The reviewer's guide](fabric/REVIEWING.md) |
| See whether a proof can stay within its purpose and still be ready for audit | [Purpose limitation (X24)](experiments/purpose-limitation/README.md) |
| See what a verifier receives from a Fabric ledger, in blocks and bytes | [Disclosure on Fabric (X25)](experiments/fabric-disclosure/README.md) |
| Run everything again | [Run it](#run-it) |
| Find the substrate and the other applications | [Related repositories](#related-repositories) |
| See what changed | [Changelog](CHANGELOG.md) |

## Run it

```bash
pip install -r requirements.txt                       # Python 3.12 or later; installs ZTES Minimal 0.1.5
python experiments/order-evidence/run.py --check      # computes every result again and compares (a few seconds)
python -m pytest -q                                   # the checks of the systems, the study and the finite checks
python checks/run.py                                  # the twelve finite checks that need only Python (about 40 s)
python experiments/purpose-limitation/run.py --check  # study X24 (under a second)
python experiments/fabric-disclosure/run.py --check   # study X25, on the recorded ledgers (under a second)
```

The three finite checks that execute systems, and the cold-chain probe, read an unmodified checkout of
ZTES Minimal 0.1.5:

```bash
git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python checks/run.py --ztes .ztes-minimal             # all fifteen finite checks (about 50 s)
python experiments/cold-chain/check.py --ztes .ztes-minimal
```

## What is here

| Path | Contents |
|---|---|
| [`experiments/order-evidence/`](experiments/order-evidence/README.md) | the study: its registered design, the driver `run.py`, the stored results and their digests |
| [`elaborations/`](elaborations/README.md) | the elaborations of the paper: nine pages with every table and case behind the results, an index of all fourteen, and the three figures with their generator |
| [`checks/`](checks/README.md) | the finite checks of the paper: the twelve programs of its supplement and the three that check the statements added in manuscript 1.26, each unchanged with its results and tables, a driver that runs them again, and one program for the statements added in manuscript 1.31 |
| [`experiments/cold-chain/`](experiments/cold-chain/README.md) | an exploratory probe: a wrong maximum temperature, admitted or refused depending on what the record keeps |
| [`examples/`](examples/README.md) | `payment` and `passage/snapshot`, copied unchanged from ZTES Minimal 0.1.5, with their digests |
| [`fabric/`](fabric/README.md) | the same contract on Hyperledger Fabric (study X23): chaincodes, client, scripts, six cases, the recorded ledgers and an independent verifier; every prediction holds on both recordings (cloud and laptop) |
| [`experiments/purpose-limitation/`](experiments/purpose-limitation/README.md) | study X24: whether a shortest proof of the outcome discloses the history beyond its purpose, and what purpose limitation costs if the history is asked for later |
| [`experiments/fabric-disclosure/`](experiments/fabric-disclosure/README.md) | study X25: positions, pairs, blocks and bytes a verifier receives from the recorded Fabric ledgers with a shortest proof |
| [`systems/`](systems/debit-rule-change/DESIGN.md) | systems of this repository: a debit under a changing rule, executed on ZTES Minimal |
| `tests/` | the copies match their digests, each system meets its expected end and replays, every prediction of the study holds, the finite checks give their stored results, and every table of the elaborations equals the stored numbers |
| [`PAPER.md`](PAPER.md) | the map from the sections and tables of the current manuscript to the repository, and the numbers of earlier versions |

## The results in brief

* **Purpose limitation** (X24, the 170 pairs of [Elaboration 4](elaborations/04-renewal-of-consent.md)). Every shortest proof of the outcome is either
  within its purpose or ready for audit, never both; in 6 pairs every shortest proof discloses the
  consent act, and a proof that does not is one comparison longer. Keeping the first proof within its
  purpose costs 0, 1 or 2 comparisons later (104, 60 and 6 pairs).
* **Disclosure on Fabric** (X25). Each disclosed position costs the whole block that holds it (about
  5 KB here); a proof of the history needs 2–5 blocks, 10–25 KB.
* **The second transfer** (`payment`, 168 orders of the surrounding events). The outcome needs one
  confirmation, the override; the history it rests on needs two or three.
* **A rule of the scheduler** (136 orders). Known to the verifier, it cheapens the direct proof of the
  history from three confirmations to two, but a verifier that first receives the proof of the
  outcome still needs three in all; of the 192 possible pairs of a family and its actual
  intersection, only two force this excess.
* **One passage, ten histories** (`passage/snapshot`, 46 placements of the passage). The outcome
  needs no confirmation; the prefix of rounds it read needs one at the two ends and two in between.

All 16 predictions, registered before the first run, hold. The numbers are in the
[README of the study](experiments/order-evidence/README.md#results).

* **The finite checks.** Of 355 orders of the payment model, 74 admit the order in every completion
  and 81 refuse it in every completion; in 15 of the 74 the version of the rule in force stays
  undetermined. All 182 admissible combinations of least and greatest total costs up to b = 5 are
  realised, the statements added in manuscript 1.26 hold on every case checked, and every program
  gives its stored result again ([the checks](checks/README.md)). Theorems 8 and 9 and Propositions
  12–15 of manuscript 1.31 hold on every small case tried
  ([their checks](checks/review-v1.31/README.md)).
* **A debit under a changing rule.** The system executes the trace of the paper's example event by event:
  three debits admitted, a repeated number and an order without cover refused with no event of their
  own, the change of rule carried by a governing event ([the system](systems/debit-rule-change/DESIGN.md)).
* **The cold-chain probe.** A gateway that reports a wrong maximum temperature leaves a record identical
  to that of a correct report, and both replay; keeping the samples and checking the maximum against
  them refuses the report ([the probe](experiments/cold-chain/README.md)).

## History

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

## Planned

* A system for the renewal of consent on ZTES Minimal ([Elaboration 4](elaborations/04-renewal-of-consent.md);
  executed so far only on Fabric), beside the [debit under a changing rule](systems/debit-rule-change/DESIGN.md).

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
  supplement of *Evolutive consensus for agentic AI*, with the registered studies X5–X17 and X19–X21.
* [The ZTES team](https://github.com/ztes-team): all repositories, the papers and the team.

## Authorship

The [ZTES team](https://github.com/ztes-team). Parts of the code and documentation were prepared with
the help of AI assistants (Claude, ChatGPT); the team reviewed every proposal before accepting it.

## License

Code: MIT, see [LICENSE](LICENSE). Records, results and documentation: CC BY 4.0, see
[LICENSE-DATA.md](LICENSE-DATA.md).

## Notice

This repository is research software, a supplement to scientific papers. It is provided as is, for
research and teaching, with no warranty that it is correct or fit for any purpose. It is not designed
for use where an error could cause harm; whoever uses it does so at their own risk, and the authors
accept no liability for any use of it.
