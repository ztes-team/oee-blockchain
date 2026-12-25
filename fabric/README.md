# Verification on Hyperledger Fabric

*Elaboration 12 of the paper. The paper gives the six cases and what both recordings confirm; this page adds the
chaincodes, the networks, the predictions and the verifier. [All elaborations](../elaborations/README.md).*

**Status: executed twice on 25 December 2026, on Fabric 2.5.17: in the cloud workspace of the authors'
session, without Docker, and on the authors' laptop, on the Docker test network. Every prediction F1–F9
holds on both recordings ([results](#results)). The design with its predictions, study X23, is in
[`DESIGN.md`](DESIGN.md), written before any code of the study and before the first run on Fabric.**

**ZTES Minimal executes the paper's payment contract and tells which evidence of order suffices for the
outcome and for the history it rests on. Here the same contract, fully specified, is written as
chaincode for Hyperledger Fabric and executed on a few characteristic cases. The committed blocks are
kept in the repository, and an independent verifier, which needs no Fabric, checks them against the
results of ZTES and of the finite checks.**

Fabric records exactly the objects of the paper. The ordering service fixes the position of every
transaction, by block and by index within the block, and every valid transaction carries its read set:
the version, by block and index, of each key it read. A judged payment therefore names the version of
the rule and of the consent it read. The paper states, beside Table 4, what a consortium blockchain
gives a verifier: full positions make the cost of additional comparisons zero, two events in one block
are not ordered by the height of the block, and a change of a relevant input between preparation and
recording calls for a new judgment. On Fabric these statements can be checked on a real ledger, and
the agreement of two different executions of one contract shows that the results belong to the problem,
not to one substrate.

## What is checked

| | Check | Agreement means |
|---|---|---|
| V1 | **Outcome.** Each case is executed as a sequence of Fabric transactions. | The validity of the judged payment, its writes and the activation it read equal the outcome and activation that ZTES and the finite checks give for the same order. |
| V2 | **History from the read set.** The verifier resolves the versions in the read set of the judged payment to the transactions that wrote them. | The rule and the consent act they name are the history B of the paper; with all positions confirmed, no further comparison is needed. |
| V3 | **A selective extract.** The verifier receives only the local streams of the rule and of the consent, the judged payment, and chosen confirmations of position taken from the ledger. | Which sets of confirmations determine Q and B, and the least numbers a and b, equal those of the finite checks. |
| V4 | **One block, two events.** The change of rule and the payment are committed in the same block. | The verifier orders them by index within the block, not by height. |
| V5 | **A change between endorsement and commit.** The rule changes after the payment was endorsed and before it is committed. | The payment is invalidated by the multiversion check (`MVCC_READ_CONFLICT`) and, submitted again, judged under the new rule: a new judgment, as the paper requires. |
| V6 | **Replay.** The verifier evaluates the rule again from the values its read set names. | The result equals the recorded outcome, without relying on what the chaincode wrote about itself. |
| V7 | **Signatures.** [`signatures.py`](signatures.py) checks the signatures of the clients, the endorsers and the ordering nodes, and that each signer's certificate comes from its organisation. Added after the first recordings. | The blocks were made by the parties they name, and are not only linked by hashes. |

## Characteristic cases

Not every case of the finite checks is executed; each case below stands for one result, and its
expected values are read from files already in this repository.

| Case | What it shows | Expected values from |
|---|---|---|
| C1. The same order, two grounds | A rule change just before or just after an order of 30: the same debit, a different ground (a recorded consent act required or not). | the manuscript, Figure 1 |
| C2. Renewal of consent ([Elaboration 4](../elaborations/04-renewal-of-consent.md)) | Acts a < c, a < D; only the position of c with respect to D decides which act is in force (orders aDc and acD). | [`obnova.csv`](../checks/supplement-v1.25/obnova.csv), experiment `obnova` |
| C3. The choice of the first proof (Elaboration 4) | Order AC GH, cut ACG: of two equally short proofs of Q, one also proves B and the other needs one more comparison. | [`dopune.csv`](../checks/supplement-v1.25/dopune.csv), [`dokazi_011.csv`](../checks/supplement-v1.25/dokazi_011.csv) |
| C4. The second transfer ([Elaboration 9](../elaborations/09-executed-on-ztes.md)) | One order for each of the six cuts of `payment`: the outcome needs one confirmation, the history two or three. | [`payment_168.csv`](../checks/supplement-v1.25/ztes_podaci/payment_168.csv), [`payment_6.csv`](../checks/supplement-v1.25/ztes_podaci/payment_6.csv) |
| C5. One block and a late change | V4 and V5 on the contract of C1. | the manuscript, beside Table 4; the outcome under each rule from C1 |
| C6. Debit with a change of rule ([Elaboration 11](../systems/debit-rule-change/DESIGN.md)) | The trace e₁–e₉: a repeated number refused, a change of rule, a refusal for lack of cover with its diagnostic report, a new attempt admitted. | [`systems/debit-rule-change`](../systems/debit-rule-change/DESIGN.md) |

## How the verification stays portable

A run on Fabric needs Docker and a Fabric network; checking its result should not. The part has three
layers:

1. **The contract and the scripts** (`chaincode/`, `network/`): the chaincode, the scripts that bring up
   the Fabric test network, deploy the chaincode, execute one case and fetch its blocks. Running them
   again needs the environment described below.
2. **The recorded ledgers** (`ledgers/`): for each case, the committed blocks, raw (`.block`) and decoded
   (`.json`), with their digests, and the versions of Fabric, Go and the images used.
3. **The verifier** (`verify.py`): Python with the standard library only. It reads the recorded
   ledgers, checks V1–V6 against the expected values in `cases/`, and reports every difference. It
   runs in CI on every push, with no Fabric.

The runs are made on the same laptop that runs ZTES Minimal, on the Docker test network of
fabric-samples, and, where there is no Docker, on its nano test network of native processes; the first
recording was made that way. A manual CI workflow can later bring up the same test network on a GitHub
runner and record the ledgers again, so that the run itself does not depend on one machine.

## Layout

```
fabric/
  README.md          this page
  DESIGN.md          the design with its predictions, registered before the first run on Fabric
  VERSIONS.md        Fabric, Go, the network and the operating system of each recording
  chaincode/         the contracts in Go: consent (C1-C3, C5), payment (C4), debit (C6)
  client/            the client in Go (Fabric Gateway): runs the steps of a case and fetches its blocks
  network/x23.sh     up, run one case or all, down; one channel per run
  cases/             one JSON file per case: its runs, the steps of each in order, the expected values
  ledgers/<tag>/     the recorded blocks of each run, raw and decoded, with SHA256SUMS
  verify.py          the independent verifier (standard library only)
  signatures.py      the signatures and certificates in the recorded blocks (standard library only)
```

[`chaincode/README.md`](chaincode/README.md) describes the contracts and their unit tests,
[`VERSIONS.md`](VERSIONS.md) the environments of the recordings.

The design is registered as study X23 in the team's shared numbering: [`DESIGN.md`](DESIGN.md) states
the three chaincodes, the cases, the predictions F1–F9 and how the verifier decides them.

## Setting up Fabric on Windows 11

The same laptop that runs ZTES Minimal. Done once.

1. **WSL 2 with Ubuntu.** In PowerShell as administrator: `wsl --install`, restart, and create the
   Ubuntu user.
2. **Docker Desktop.** Install it with the WSL 2 back end, then in *Settings → Resources → WSL
   Integration* turn on Ubuntu and choose *Apply & Restart*.
3. **Tools in Ubuntu.** `sudo apt update && sudo apt install -y git curl jq build-essential python3 golang-go`;
   the chaincodes need Go 1.21 or newer, the client Go 1.24 or newer.
4. **Fabric at a pinned version.** The long-term support line is 2.5. Install binaries, samples and
   images of one patch release; with Docker Engine 29 or newer it must be 2.5.15 or newer:

   ```bash
   mkdir -p ~/oee-fabric && cd ~/oee-fabric
   curl -sSLO https://raw.githubusercontent.com/hyperledger/fabric/main/scripts/install-fabric.sh
   chmod +x install-fabric.sh
   ./install-fabric.sh --fabric-version 2.5.17 docker samples binary
   ```

   Without `--fabric-version` the script installs the newest release, which can differ from the LTS
   line. Record what `peer version` reports in `VERSIONS.md`.
5. **A first test.** In `fabric-samples/test-network`: `./network.sh up createChannel -c mychannel`,
   then `./network.sh down`.

## Running the cases

Reviewers: [`REVIEWING.md`](REVIEWING.md) lists the local conditions and the steps for checking the
recordings, with Python alone, and for running the cases again.

In Ubuntu, with the repository in the home folder (not on `C:`) and the binaries of fabric-samples on
`PATH`:

```bash
cd ~/oee-blockchain
fabric/network/x23.sh up         # the test network, the client, the three chaincodes on one peer of each organization
fabric/network/x23.sh run all    # C1-C6, one channel per run; about a minute per run
python3 fabric/verify.py fabric/ledgers/testnet-$(date +%Y-%m-%d)
fabric/network/x23.sh down
```

`up` needs network access once, for the Go modules (`go mod tidy`). Without Docker, `X23_NET=nano`
uses the nano test network of fabric-samples, with Fabric as native processes and chaincode built by
its external Go builder. The recording goes to `fabric/ledgers/<network>-<date>/`; the script's header
lists its settings.

## Results

The verifier decides every prediction from the recorded ledgers alone; `tests/test_fabric.py` runs it in
CI and also checks that it rejects altered copies (a changed byte of a block, a wrong expected value, a
client record that disagrees with the ledger).

Two recordings, made independently on different networks ([`VERSIONS.md`](VERSIONS.md)), each 15 runs of
six cases and 313 checks, none failed:

* **`ledgers/cloud-2026-12-25`**: the nano test network, native processes, three Raft ordering nodes;
* **`ledgers/testnet-2026-12-25`**: the Docker test network on the laptop (Windows 11, WSL 2, Docker
  Engine 29.10.2), one ordering node, chaincode built in `fabric-ccenv`.

The block numbers differ between them (the Docker test network adds two configuration blocks for the
anchor peers, so each case starts at block 6 instead of 4); the order of the transactions, their read
and write sets and every result are the same. The table cites the cloud recording.

| | Prediction | Result |
|---|---|---|
| F1 | C1: equal write sets, different read sets | holds: both payments admitted with `BAL = 10` and the same order record; in (i) the payment read `RULE` written by `Activate(d2)` and `CONSENT` written by A, in (ii) `RULE` written by `InitLedger` and no `CONSENT` |
| F2 | C2: renewal | holds: aDc read the act a, acD the act c; Q is determined with no confirmation, B needs the confirmation of c against D, the confirmation of a does not suffice |
| F3 | C3: the choice of the first proof | holds: on cut ACG the shortest proofs of Q are {AD, DH, GD} and {CD, DH, GD}, of B {CD, DH, GD}, d = 1, the supplement costs 1 and 0; on cut AG, {AD, DH, GD} and {AD, DC, DH, GD} |
| F4 | C4: the second transfer | holds for all six orders: the outcomes of the six cuts in [Elaboration 9](../elaborations/09-executed-on-ztes.md), the proof of Q {O}, a, b, d and K as in `payment_6.csv` |
| F5 | C5: one block, a late change | holds: (a) the payment and the change in block 6, the payment at index 0, reading the initial `RULE`; (b) the first submission `MVCC_READ_CONFLICT`, the second valid, reading `RULE` from `Activate(d2)` and judged under d2 |
| F6 | C6: the trace of the debit | holds: seven committed transactions with balances 100, 40, 40, 10, 10, 60, 40; the repeated number 1, number 3 without cover and the change by Org1 refused at endorsement |
| F7 | Replay | holds for all 23 committed judged attempts: the rule evaluated on the values the read set names gives the recorded outcome, and reads exactly the keys of the read set |
| F8 | Negative controls | holds: one altered byte in a block fails the chain check in every run; without any one confirmation of a shortest proof of B, B is undetermined (C2, C3) |
| F9 | Portability | holds: the verifier uses the standard library only and checks the recording in CI |

**Signatures.** `signatures.py` finds 1,166 signatures in the two recordings (322 of clients, 524 endorsements, 320 of
ordering nodes) and all are valid. The root certificates are read from the first block of each channel, so whoever
wants to rely on them must obtain them from the organisations. The program does not evaluate the endorsement policy.

**What a block discloses.** The block of a decision holds its read set, so it already shows most of the history the
decision rests on; study [X28](../experiments/fabric-read-set/README.md) counts the blocks a proof needs.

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
