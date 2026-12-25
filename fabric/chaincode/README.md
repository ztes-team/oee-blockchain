# The chaincodes of study X23

Three contracts in Go, one per directory, written to the design in [`../DESIGN.md`](../DESIGN.md)
(section 3) before the first run on Fabric. Each is its own Go module and is deployed on its own.

| Chaincode | Model | Cases | Source of the expected values |
|---|---|---|---|
| [`consent`](consent/consent.go) | §§1.1 and 4.7: a rule in force (d1, d2, d3), a consent act, a judged payment | C1, C2, C3, C5 | the manuscript, [`obnova.csv`](../../checks/supplement-v1.25/obnova.csv), [`dopune.csv`](../../checks/supplement-v1.25/dopune.csv) |
| [`payment`](payment/payment.go) | the system `payment` of ZTES Minimal: requests, fraud checks, an override, transfers | C4 | [`payment_168.csv`](../../checks/supplement-v1.25/ztes_podaci/payment_168.csv), [`payment_6.csv`](../../checks/supplement-v1.25/ztes_podaci/payment_6.csv) |
| [`debit`](debit/debit.go) | §4.8, the system [`systems/debit-rule-change`](../../systems/debit-rule-change/DESIGN.md) | C6 | Table 14 and that system's expected end |

## What each contract reads

The ground of a judgment is evidenced only by the read set of its transaction, so each judging function
reads exactly what its rule uses and writes into its record the order and the outcome, never the rule or
the consent it used.

* **`consent.Pay(id, amount, to)`** reads `ORDER_<id>`, `RULE` and `BAL`, and `CONSENT` only under d2.
  It writes `ORDER_<id> = {amount, to, admitted}` and, if admitted, `BAL`. A refused order is a valid
  transaction with `admitted = false`; an order is judged once. `Activate` (only a client of
  `Org2MSP`), `Grant` and `Revoke` read nothing, so a payment endorsed before a change and committed
  after it fails with `MVCC_READ_CONFLICT` (C5).
* **`payment.Transfer(id)`** reads the whole streams `REQ_*`, `CHK_*`, `OVR_*` and `TRF_*` by range
  queries, as the criterion of `transfer` in ZTES Minimal reads the lists of requests, checks and
  overrides; the read set thus names the prefixes of the history B. A refused transfer is recorded
  with `admitted = false` and may be judged again after an override, as the agenda of ZTES evaluates
  `transfer` again.
* **`debit.Debit(no, amount, to, sigOwner, sigRecipient)`** reads `RULE`, `BAL`, `KEY_<no>` and the
  stream `DEB_*`. A refused debit returns an error at endorsement and leaves no transaction, as a
  refusal leaves no event in ZTES and in Table 14. `Report` reads the streams of credits, debits and
  reports, the key and the balance, and admits a report only if it names the present prefix and the
  order lacks cover.

## Unit tests

`go test` in each directory runs the cases on a minimal ledger in [`fake_test.go`](consent/fake_test.go)
(the same file in each directory): every transaction is simulated on the committed state, its reads are
recorded and its writes are committed only if it succeeds. It does not model the endorsement policy,
ordering or the multiversion check of Fabric; C5 and the read sets with versions are checked only on a
Fabric network, by `verify.py`.

| Test | What it checks |
|---|---|
| `consent`: `TestC1SameOrderTwoGrounds` | C1: both orders admitted with equal write sets (`BAL = 10`); `CONSENT` read under d2 and only under d2 |
| `consent`: `TestC2Renewal` | C2: in aDc the payment reads a, in acD it reads c |
| `consent`: `TestC3Table13` | C3: on cut ACG the payment reads d2 and C, on cut AG d2 and A; the record names only the order and its outcome |
| `consent`: `TestC1WithoutConsentAndAuthority`, `TestD3StopsDebits` | d2 without consent or above 50 refuses; only `Org2MSP` changes the rule; d3 refuses without reading the consent; an order is judged once |
| `payment`: `TestC4SixCuts` | C4: the outcome of the second transfer in each of the six orders of the design |
| `payment`: `TestWholeRun`, `TestPaymentRules` | the expected end of `examples/payment`: checks passed, failed, failed; transfer 2 refused, then admitted after the override; transfer 3 refused |
| `debit`: `TestC6Table14` | C6: the committed trace and balances 100, 40, 40, 10, 10, 60, 40; the two refusals write nothing |
| `debit`: `TestChecksOfTheCause` | the checks of the cause of §4.8: d1 admits 60 and d2 does not, d2 admits 50; both admit e6; without the recipient's signature d1 admits and d2 refuses |

## Building

Each module needs Go 1.21 or later and pins `fabric-contract-api-go/v2` v2.2.0. `go.sum` is not
committed: the first `go mod tidy` in a directory, with network access, writes it. Then

```bash
cd fabric/chaincode/consent
go mod tidy
go vet ./... && go test ./...
```

and the same in `payment` and `debit`. To deploy one on the test network of `fabric-samples`:

```bash
./network.sh deployCC -ccn consent -ccp <path to>/fabric/chaincode/consent -ccl go
```

`deployCC` vendors the modules before packaging. For the cases, [`network/x23.sh`](../network/x23.sh)
packages and installs all three, approves and commits the one of a case on its own channel, and runs
the steps of the case through the client in [`client/`](../client/main.go).
