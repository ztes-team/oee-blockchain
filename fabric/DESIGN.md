# X23. Verification on Hyperledger Fabric: design and predictions

*Registered study X23 in the team's shared numbering. This design and its predictions are written
before any code of the study and before the first run on Fabric. Later changes are listed under
[Changes](#changes); failed predictions will be reported as they fail. Paper: §§1.1, 4.5, 4.7.7–4.7.9,
4.8, 4.9 and Tables 13–16 of manuscript 1.26.*

## 1. Question

When the payment contract of the paper is written as chaincode for Hyperledger Fabric and executed
on characteristic orders:

1. are the outcome and the activation of each judged payment those that ZTES Minimal and the finite
   checks give for the same order;
2. does the read set of a committed payment name exactly the history B of the paper, the activation and
   the prefixes the contract requires;
3. does a verifier that receives only a selective extract of the ledger need the numbers of
   confirmations a, b and d that the finite checks compute, and the same shortest proofs;
4. do two events in one block, and a change of the rule between endorsement and commit, behave as §4.5
   of the paper states?

The study verifies the results on a second, independent execution of a fully specified problem. It
does not test Fabric's performance or fault tolerance, and it does not replace the proofs.

## 2. Environment

* Hyperledger Fabric, long-term support line 2.5, at one patch release installed with
  `install-fabric.sh --fabric-version`; the test network of `fabric-samples` (two organizations, one
  ordering node, default endorsement policy: both organizations).
* The laptop that runs ZTES Minimal: Windows 11, WSL 2 with Ubuntu 22.04, Docker Desktop.
* Chaincode in Go with `fabric-contract-api-go`; a client in Go with `fabric-gateway`, which can endorse
  a transaction and submit it later (needed in C5).
* Blocks fetched one by one (`peer channel fetch <n>`), kept raw and decoded with `configtxlator`.
* `VERSIONS.md` records the versions of Fabric, Fabric CA, Go, the images and the operating system of
  each run.

## 3. The contracts

Three chaincodes, each the direct transcription of one model of the paper. No chaincode writes the rule
or the consent it used into its own records: the ground of a judgment is evidenced only by the read set.

**`consent`** (C1, C2, C3, C5): the model of §§1.1 and 4.7.

| Function | Event of the paper | Reads | Writes |
|---|---|---|---|
| `Init(balance)` | the initial state, rule d1 | — | `RULE = d1`, `CONSENT = none`, `BAL` |
| `Activate(rule)` | G (d2) or H (d3); only a client of the governing organization | — | `RULE` |
| `Grant(act)` | A, or a renewal C | — | `CONSENT = act` |
| `Revoke()` | B | — | `CONSENT = none` |
| `Pay(id, amount, to)` | the judged attempt D | `RULE`, `BAL`, `ORDER_id`; `CONSENT` only under d2 | `ORDER_id = {amount, to, admitted}`; `BAL` if admitted |

Rules: d1 admits an order with cover; d2 also requires a recorded consent act and an amount of at most
50; d3 stops debits. A refused attempt is a valid transaction with `admitted = false` and no change of
`BAL`: in this model the judged attempt D is an observed event, as in the finite checks.

**`payment`** (C4): the system `payment` of ZTES Minimal (examples/payment): requests R1–R3, fraud
checks F1–F3, an override O of request 2, the first transfer T and the judged second transfer D, with
the same criteria: a transfer is admitted if the check of its request passed or an override is recorded. As in
`consent`, a refused attempt D is a valid transaction with `admitted = false`, the attempt that the
finite checks of §4.9 take as observed.

**`debit`** (C6): the system `systems/debit-rule-change` (§4.8): credits, a governing change d1 → d2 by
the governing organization, debits with a key per number, cover and signatures, and a diagnostic report.
Here a refused attempt returns an error at endorsement and leaves no transaction, as a refusal leaves no
event in ZTES and in Table 14.

## 4. Cases and expected values

Every expected value is read from a file already in the repository or from the manuscript.

**C1. The same order, two grounds (§1.1).** `consent`, balance 40, consent act A granted. Order (i):
`Activate(d2)`, `Pay(w1, 30, c)`; order (ii): `Pay(w1, 30, c)`, `Activate(d2)`.

**C2. Renewal of consent (experiment `obnova` of [`obnova.csv`](../checks/supplement-v1.25/obnova.csv)).**
`consent` with d2 active before the window; acts a and c (a renewal), the attempt D. Orders aDc and acD;
known to the verifier: a < c, a < D.

**C3. The choice of the first proof (Table 13; [`dopune.csv`](../checks/supplement-v1.25/dopune.csv)).**
`consent` with the rule of experiment 011: A the first act, C its renewal, G activates d2, H activates
d3; known: A < C, G < H. Order A C G D H (cut ACG) and order A G D C H (cut AG).

**C4. The second transfer (Table 15; [`payment_168.csv`](../checks/supplement-v1.25/ztes_podaci/payment_168.csv),
[`payment_6.csv`](../checks/supplement-v1.25/ztes_podaci/payment_6.csv)).** `payment`, one order for each of the six
cuts, the first of each cut in `payment_168.csv`:

| Cut (events before D) | Order executed | Outcome | a | b | d | K |
|---|---|---|---|---|---|---|
| F1 F2 R1 R2 T | R1 R2 F1 F2 T D R3 F3 O | refused | 1 | 2 | 1 | 2 |
| F1 F2 O R1 R2 T | R1 R2 F1 F2 O T D R3 F3 | admitted | 1 | 2 | 1 | 2 |
| F1 F2 R1 R2 R3 T | R1 R2 R3 F1 F2 T D F3 O | refused | 1 | 3 | 2 | 3 |
| F1 F2 F3 R1 R2 R3 T | R1 R2 R3 F1 F2 F3 T D O | refused | 1 | 2 | 1 | 2 |
| F1 F2 O R1 R2 R3 T | R1 R2 R3 F1 F2 O T D F3 | admitted | 1 | 3 | 2 | 3 |
| F1 F2 F3 O R1 R2 R3 T | R1 R2 R3 F1 F2 F3 O T D | admitted | 1 | 2 | 1 | 2 |

**C5. One block and a late change (§4.5).** `consent` as in C1. (a) `Pay` and `Activate(d2)` are
submitted together so that both are ordered into one block with `Pay` first. (b) `Pay` is endorsed,
`Activate(d2)` is submitted and committed, and only then is the endorsed `Pay` submitted; afterwards
`Pay` is endorsed and submitted again.

**C6. Debit with a change of rule (§4.8, Table 14).** `debit`, the trace of
[`systems/debit-rule-change`](../systems/debit-rule-change/DESIGN.md): credit 100, number 1 for 60, number
1 again for 30, the change to d2, number 2 for 30, number 3 for 20 without cover, the report, credit 50,
number 3 again.

## 5. Predictions

| | Prediction |
|---|---|
| **F1** | C1: both payments are valid and admitted, with equal write sets (`BAL = 10`, the same `ORDER_w1`). Their read sets differ: in (i) the version of `RULE` is the one written by `Activate(d2)` and the read set contains `CONSENT`; in (ii) it is the initial version and `CONSENT` is not read. |
| **F2** | C2: in both orders the payment is valid and admitted; the version of `CONSENT` it read is written by a in aDc and by c in acD. On the extract with the local streams and no confirmation, Q is determined (a = 0) and B is not; the confirmation of c against D determines B (b = 1), the confirmation of a against D does not. |
| **F3** | C3: on cut ACG the payment is admitted and reads the versions written by G and by C. From the ledger the verifier finds the shortest proofs of Q, {AD, DH, GD} and {CD, DH, GD}, and of B, {CD, DH, GD}; with Q known one more confirmation is needed (d = 1); the supplement costs 1 after {AD, DH, GD} and 0 after {CD, DH, GD}. On cut AG the payment reads A's version; the shortest proof of Q is {AD, DH, GD} and of B {AD, DC, DH, GD}. |
| **F4** | C4: for each of the six orders the outcome of D is the one in the table above, and from the ledger the verifier finds a, b, d and K as in the table, with the proof of Q {O} and the proofs of B as in `payment_6.csv`. |
| **F5** | C5(a): both transactions are valid and have the same block number; the payment precedes the change by its index in the block, and its read set names the initial version of `RULE`. C5(b): the first submission of the payment is invalid with `MVCC_READ_CONFLICT` and changes nothing; the second is valid, reads the version written by `Activate(d2)` and is judged under d2. |
| **F6** | C6: the committed transactions of the trace are, in order, credit 100, number 1 for 60, the change to d2, number 2 for 30, the report on number 3, credit 50, number 3 for 20, with balances 100, 40, 40, 10, 10, 60, 40; the repeated number 1 and number 3 without cover are refused at endorsement and leave no transaction; `Activate` called by a client of the paying organization is refused. |
| **F7** | Replay: for every committed payment of C1–C6 the verifier resolves each version in its read set to the transaction that wrote it, evaluates the rule on those values and obtains the recorded outcome. |
| **F8** | Negative controls: a recorded block with one altered byte fails the check of the chain of block hashes; an extract of C2 or C3 without one confirmation of the shortest proof of B leaves B undetermined. |
| **F9** | Portability: the verifier, with the standard library of Python only, confirms F1–F8 from the recorded ledgers in CI, without Fabric. |

## 6. The verifier

`verify.py` reads, for each case, the recorded blocks and a JSON file in `cases/` with the order of
transactions and the expected values with their source. It

1. checks the chain of block hashes (the data hash over the envelopes and the header hash of each
   block, linked by the previous hash), from the raw blocks;
2. finds each transaction of the case by its identifier, its block number and its index, its validation
   code, its read set with versions and its write set;
3. evaluates the rule again from the values named by the read set (F7);
4. builds the selective extract the paper describes: the complete local streams, the judged attempt,
   the relations known in advance, and chosen confirmations of position, each confirmation backed by
   the block numbers and indices of the two transactions in the checked chain;
5. enumerates the orders consistent with the extract and decides whether Q and B are determined; it
   computes the least numbers of confirmations and the shortest proofs by search over the subsets of
   available confirmations, as the finite checks do;
6. compares every result with the expected value and stops at the first difference.

## 7. What counts as agreement

A prediction holds when every value it names is equal; there is no tolerance. A prediction that fails is
reported with the case, the value found and the value expected. Block hashes, signatures and
timestamps differ between runs and are not predicted; only the content named above is.

## 8. Plan

1. Register this design (this commit), before any code of the study.
2. Write the chaincodes, the client, the network scripts and the verifier; check the verifier on
   hand-made ledgers without Fabric.
3. Install Fabric on the laptop and run C1–C6; record the ledgers and `VERSIONS.md`.
4. Run the verifier; report every prediction, failed ones included, in the README of this part.
5. Optionally, add a manual CI workflow that brings up the test network and records the ledgers again.

## 9. Limits

One implementation of each contract, a test network with one ordering node, a few orders chosen to
stand for the results. The extract is built by the verifier from a complete ledger; in a real exchange its
completeness and the authenticity of the confirmations rest on the protocol that delivers it.

## Changes

Made while writing the chaincodes, before any run on Fabric. No case, expected value or prediction
changes.

1. **`Init` is named `InitLedger`** in `consent` and `debit`, as in the samples of Fabric, so that it is
   not taken for the initialization of the chaincode's lifecycle; a second call is refused.
2. **`payment`: a refused transfer may be judged again.** After an override it is evaluated again and
   admitted, as the agenda of ZTES Minimal evaluates `transfer` again; the earlier refusal stays in the
   ledger as a valid transaction. In C4 the attempt D is judged once, so its expected values are those
   of section 4.
3. **`debit`: the list of orders stays with the client.** In the ZTES system the constant `O` fixes the
   current order of P; on Fabric the client submits the orders. `Report` admits a report that names the
   present prefix (the numbers of credits and debits, read by range queries), whose number is free, whose
   amount the balance does not cover and that no earlier report names. The balance is kept in the key
   `BAL`, as in `consent`.
4. **Unit tests.** Each chaincode has tests that run its cases on a minimal ledger without Fabric (no
   endorsement policy, ordering or multiversion check). They check the contracts, not the predictions:
   C5, the read sets with versions and F1-F9 are decided only on Fabric, by `verify.py`.

Made while writing the client, the scripts and the verifier, and with the first run, on 25 December
2026. No case, expected value or prediction changes.

5. **The first recording was made in the cloud workspace of the authors' session**, before the run on
   the laptop: Fabric 2.5.17 from the official release binaries (the commit of the laptop's
   installation), on the nano test network of fabric-samples, as native processes, because the
   workspace has no Docker. That network has three Raft ordering nodes, not one (section 9); one peer of
   each organization joins the channel of a run. The laptop run, on the Docker test network, stays
   planned, with the same cases and predictions. [`VERSIONS.md`](VERSIONS.md) records both
   environments.
6. **One channel per run.** Each run starts from an empty ledger on its own channel, on which the
   chaincode of the case is approved by both organizations and committed with the endorsement policy
   `AND('Org1MSP.peer','Org2MSP.peer')`, the same definition on both networks. The blocks of the
   channel before the first step of the case (its genesis block, the approvals and the commit of the
   definition) are recorded with it.
7. **The client** (`client/`) uses the Fabric Gateway (fabric-gateway v1.10.0). C5(a) endorses both
   transactions and then submits them without waiting, so that they are ordered into one block; C5(b)
   endorses the payment, commits the change and then submits the endorsed payment. The blocks are
   fetched from a peer, with its validation codes.
8. **The check of the verifier on hand-made ledgers (section 8, step 2)** is made on the recorded
   ledgers and on altered copies of them (`tests/test_fabric.py`): a changed byte in a block, a changed
   expected value and a client record that disagrees with the ledger each make it fail. It also checks
   that every valid transaction read the current versions and that the invalid payment of C5(b) read a
   stale one.
9. **The extract.** Hypothetical cuts take the writes of the window's events as the ledger recorded
   them, which holds for these contracts: each event of a local stream writes the same value whatever
   its position relative to the judged attempt. B is the activation with the prefixes of the streams
   whose keys the rule reads; for C2 and C3 this is the history of `obnova.csv` and `dopune.csv`, for C4
   the whole cut, as in `payment_6.csv`.
10. **Values checked beyond the predictions:** for cut AG of C3, d = 1 and the supplement 1 after
    {AD, DH, GD}, from `dopune.csv`; in C6 the refused change by Org1 is placed before the change by
    Org2.

11. **The laptop run** was made by the authors on 25 December 2026, on the Docker test network with
    Fabric 2.5.17 (`ledgers/testnet-2026-12-25`), with the committed scripts, client and chaincodes.

## Results

All predictions F1-F9 hold on both recordings, `ledgers/cloud-2026-12-25` and
`ledgers/testnet-2026-12-25` (313 checks each, none failed); the table is in the
[README](README.md#results).
