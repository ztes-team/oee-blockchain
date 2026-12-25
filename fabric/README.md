# Verification on Hyperledger Fabric

**Status: registered, not yet executed. The design with its predictions, study X23, is in
[`DESIGN.md`](DESIGN.md), written before any code of the study and before the first run on Fabric. The
three chaincodes are written, with unit tests on a minimal ledger ([`chaincode/`](chaincode/README.md));
the client, the network scripts and the verifier come next.**

**ZTES Minimal executes the paper's payment contract and tells which evidence of order suffices for the
outcome and for the history it rests on. Here the same contract, fully specified, is written as
chaincode for Hyperledger Fabric and executed on a few characteristic cases. The committed blocks are
kept in the repository, and an independent verifier, which needs no Fabric, checks them against the
results of ZTES and of the finite checks.**

Fabric records exactly the objects of the paper. The ordering service fixes the position of every
transaction, by block and by index within the block, and every valid transaction carries its read set:
the version, by block and index, of each key it read. A judged payment therefore names the version of
the rule and of the consent it read. Section 4.5 of the paper states what a consortium blockchain
gives a verifier: full positions make the cost of additional comparisons zero, two events in one block
are not ordered by the height of the block, and a change of a relevant input between preparation and
recording calls for a new judgment. On Fabric these statements can be checked on a real ledger, and
the agreement of two different executions of one contract shows that the results belong to the problem,
not to one substrate.

## What is checked

| | Check | Agreement means |
|---|---|---|
| V1 | **Outcome.** Each case is executed as a sequence of Fabric transactions. | The validity of the judged payment, its writes and the activation it read equal the outcome and activation that ZTES and the finite checks give for the same order. |
| V2 | **History from the read set.** The verifier resolves the versions in the read set of the judged payment to the transactions that wrote them. | The rule and the consent act they name are the history B of the paper; with all positions confirmed, no further comparison is needed (§4.5). |
| V3 | **A selective extract.** The verifier receives only the local streams of the rule and of the consent, the judged payment, and chosen confirmations of position taken from the ledger. | Which sets of confirmations determine Q and B, and the least numbers a and b, equal those of the finite checks. |
| V4 | **One block, two events.** The change of rule and the payment are committed in the same block. | The verifier orders them by index within the block, not by height. |
| V5 | **A change between endorsement and commit.** The rule changes after the payment was endorsed and before it is committed. | The payment is invalidated by the multiversion check (`MVCC_READ_CONFLICT`) and, submitted again, judged under the new rule: a new judgment, as in §4.5. |
| V6 | **Replay.** The verifier evaluates the rule again from the values its read set names. | The result equals the recorded outcome, without relying on what the chaincode wrote about itself. |

## Characteristic cases

Not every case of the finite checks is executed; each case below stands for one result, and its
expected values are read from files already in this repository.

| Case | What it shows | Expected values from |
|---|---|---|
| C1. The same order, two grounds (§1.1) | A rule change just before or just after an order of 30: the same debit, a different ground (the recipient's signature required or not). | the manuscript, §1.1 |
| C2. Renewal of consent (§§4.5, 4.7.7) | Acts a < c, a < D; only the position of c with respect to D decides which act is in force (orders aDc and acD). | [`obnova.csv`](../checks/supplement-v1.25/obnova.csv), experiment `obnova` |
| C3. The choice of the first proof (Table 13) | Order AC GH, cut ACG: of two equally short proofs of Q, one also proves B and the other needs one more comparison. | [`dopune.csv`](../checks/supplement-v1.25/dopune.csv), [`dokazi_011.csv`](../checks/supplement-v1.25/dokazi_011.csv) |
| C4. The second transfer (§4.9.1, Table 15) | One order for each of the six cuts of `payment`: the outcome needs one confirmation, the history two or three. | [`payment_168.csv`](../checks/supplement-v1.25/ztes_podaci/payment_168.csv), [`payment_6.csv`](../checks/supplement-v1.25/ztes_podaci/payment_6.csv) |
| C5. One block and a late change (§4.5) | V4 and V5 on the contract of C1. | §4.5; the outcome under each rule from C1 |
| C6. Debit with a change of rule (§4.8, Table 14) | The trace e₁–e₉: a repeated number refused, a change of rule, a refusal for lack of cover with its diagnostic report, a new attempt admitted. | [`systems/debit-rule-change`](../systems/debit-rule-change/DESIGN.md) |

## How the verification stays portable

A run on Fabric needs Docker and a Fabric network; checking its result should not. The part has three
layers:

1. **The contract and the scripts** (`chaincode/`, `network/`): the chaincode, the scripts that bring up
   the Fabric test network, deploy the chaincode, execute one case and fetch its blocks. Running them
   again needs the environment described below.
2. **The recorded ledgers** (`ledgers/`): for each case, the committed blocks, raw (`.block`) and decoded
   (`.json`), with their digests, and the versions of Fabric, Go and the images used.
3. **The verifier** (`verify.py`): Python with the standard library only. It reads the recorded
   ledgers, checks V1–V6 against the expected values in `cases/`, and stops at the first difference. It
   runs in CI on every push, with no Fabric.

The runs are made on the same laptop that runs ZTES Minimal. A manual CI workflow can later bring up the
same test network on a GitHub runner and record the ledgers again, so that the run itself does not
depend on one machine.

## Layout

Written so far: `DESIGN.md` and `chaincode/`. The rest is planned.

```
fabric/
  README.md          this page
  DESIGN.md          the design with its predictions, registered before the first run on Fabric
  VERSIONS.md        Fabric, Fabric CA, Go, Docker images and the operating system of each run
  chaincode/         the contracts in Go: consent (C1-C3, C5), payment (C4), debit (C6)
  network/           up, deploy, run one case, fetch and decode its blocks, down
  cases/             one JSON file per case: its transactions in order, and the expected values with their source
  ledgers/           the recorded blocks of each case, raw and decoded, with SHA256SUMS
  verify.py          the independent verifier (standard library only)
```

The design is registered as study X23 in the team's shared numbering: [`DESIGN.md`](DESIGN.md) states
the three chaincodes, the cases, the predictions F1–F9 and how the verifier decides them.

## Setting up Fabric on Windows 11

The same laptop that runs ZTES Minimal. Done once.

1. **WSL 2 with Ubuntu.** In PowerShell as administrator: `wsl --install -d Ubuntu-22.04`, restart,
   and create the Ubuntu user.
2. **Docker Desktop.** Install it, then in *Settings → Resources → WSL Integration* turn on
   Ubuntu-22.04 and choose *Apply & Restart*.
3. **Tools in Ubuntu.** `sudo apt update && sudo apt install -y git curl jq build-essential python3`,
   and Go in the version the Fabric prerequisites name.
4. **Fabric at a pinned version.** The long-term support line is 2.5. Install binaries, samples and
   images of one patch release, for example:

   ```bash
   mkdir -p ~/oee-fabric && cd ~/oee-fabric
   curl -sSLO https://raw.githubusercontent.com/hyperledger/fabric/main/scripts/install-fabric.sh
   chmod +x install-fabric.sh
   ./install-fabric.sh --fabric-version 2.5.14 docker samples binary
   ```

   Without `--fabric-version` the script installs the newest release, which can differ from the LTS
   line. Record what `peer version` reports in `VERSIONS.md`.
5. **A first test.** In `fabric-samples/test-network`: `./network.sh up createChannel -c mychannel`,
   then `./network.sh down`.

## Notes on the first draft

The authors' first draft (a chaincode `SimpleM2M` with `SetRule`, `SetConsent` and `Pay`, and a Python
auditor of the read and write sets) is the starting point of `chaincode/` and `verify.py`. Before it
becomes the verification:

* **The auditor must fail loudly.** Its checks sit inside `try … except Exception: pass`, which also
  swallows a failed assertion: a wrong ledger would pass in silence.
* **Independence.** The auditor reads the rule and the consent act from the payment record that the
  chaincode itself writes. The verifier should take them from the read set, resolve each version to
  the transaction that wrote it, and evaluate the rule again (V2, V6).
* **Fetching the blocks.** `peer channel fetch all` is not an option of the command; each block is
  fetched by number, from 0 to the newest, and decoded on its own (one decoded file is one block).
* **Waiting for commit.** `sleep 2` between invocations does not guarantee that a transaction is
  committed before the next is endorsed. Use `--waitForEvent` where order must be sequential, and
  leave it out on purpose only in C5.
* **The cases.** In the draft every event precedes the payment, so the order is total and the paper's
  question does not arise. The cases above include the orders where it does (c after D, a selective
  extract, one block).

## Limits

The verification checks one implementation of the contract on a real ordering service, on a few cases.
It does not measure throughput or latency, does not test Byzantine fault tolerance or faults of the
network, and does not replace the proofs: the statements for every finite order rest on the manuscript.
