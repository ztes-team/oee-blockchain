# OEE Blockchain: admission and evidence of event order for machine-to-machine payments

**A payment is admitted by the rule in force and recorded once. A machine that receives the complete
local streams of a record, but not their order, may know the outcome of the judgment and still not
know the history it rests on. This repository measures how much evidence of order such a machine
needs, on systems executed by the OEE calculus.**

It is the executable supplement of a paper in preparation, *Deterministic Admission and Minimal
Evidence of Event Order for M2M Payments on Blockchains with Evolving Rules*, and runs on
[ZTES Minimal](#related-repositories), the substrate of the calculus, at a pinned release.

## Start here

| What would you like to do? | Where to start |
|---|---|
| See the question, the results and what they show | [The order-evidence study](experiments/order-evidence/README.md) |
| See the design, registered before the first run | [`DESIGN.md`](experiments/order-evidence/DESIGN.md) |
| See the systems the study executes | [Systems](examples/README.md) |
| Run everything again | [Run it](#run-it) |
| Find the substrate and the other applications | [Related repositories](#related-repositories) |
| See what changed | [Changelog](CHANGELOG.md) |

## Run it

```bash
pip install -r requirements.txt                       # Python 3.12 or later; installs ZTES Minimal 0.1.5
python experiments/order-evidence/run.py --check      # computes every result again and compares (a few seconds)
python -m pytest -q                                   # the checks of the systems and of the study
```

## What is here

| Path | Contents |
|---|---|
| [`experiments/order-evidence/`](experiments/order-evidence/README.md) | the study: its registered design, the driver `run.py`, the stored results and their digests |
| [`examples/`](examples/README.md) | `payment` and `passage/snapshot`, copied unchanged from ZTES Minimal 0.1.5, with their digests |
| `tests/` | the copies match their digests, each system meets its expected end and replays, every prediction of the study holds |

## The results in brief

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

## History

The study was registered and first run in ZTES Minimal on 24 December 2026, as its study X4, and
moved here the same day with its history: the commit that registered the design comes first. Its
results are the same, computed again on ZTES Minimal 0.1.5 with the copied systems.

## Planned

* The finite checks of the paper's results on orders and costs, when its authors add them.
* Systems for the payment contract with a change of rule and a renewal of consent (§4.8 of the
  paper).

## Related repositories

This section holds the links to the other repositories of the ZTES team.

* [ZTES Minimal](https://github.com/ztes-team/ztes-minimal): the substrate, with Axiom 0, the record,
  R1 and R2, the examples of the base paper and its registered studies (release 0.1.5,
  https://doi.org/10.5281/zenodo.25577484).
* [OEE Heuristic Agents](https://github.com/ztes-team/oee-heuristic-agents): heuristic agents and
  their experiments on the same substrate.
* [OEE History and Creation](https://github.com/ztes-team/oee-history-creation): Seobe, the
  executable instance of the ontology of history and creation; its circle dance draws on this study.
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
