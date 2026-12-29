# Checking the Fabric results: a guide for reviewers

Section S4 of the [companion](../supplement/README.md), on the verification on Hyperledger Fabric (study X23), rests on two recordings
in [`ledgers/`](ledgers/). A reviewer can check them at two levels. The first needs only Python and
takes a few seconds. The second runs the cases again on a Fabric network and needs the local conditions
listed below.

| | Level 1: the recorded ledgers | Level 2: a new run on Fabric |
|---|---|---|
| What it shows | the recorded blocks hold together and meet every prediction F1–F8 | the same cases give the same results on the reviewer's own network |
| Needs | Python 3.9 or newer, standard library only; any operating system | Linux (x86_64) or Windows 11 with WSL 2; Docker; Fabric 2.5.15 or newer; Go 1.24 or newer; network access once |
| Takes | seconds | about eight minutes for the cases, after installing Fabric and building the chaincodes once |

## Level 1: check the recorded ledgers

Nothing but Python 3.9 or newer is needed (checked with 3.9 to 3.13); no Fabric, Docker, Go or
package is installed.

```bash
git clone https://github.com/ztes-team/oee-blockchain
cd oee-blockchain
python3 fabric/verify.py fabric/ledgers/cloud-2026-12-25
python3 fabric/verify.py fabric/ledgers/testnet-2026-12-25
```

Each command prints one line per check and ends with

```
F1: 19 ok, 0 failed  F2: 36 ok, 0 failed  F3: 38 ok, 0 failed  F4: 128 ok, 0 failed  F5: 21 ok, 0 failed  F6: 24 ok, 0 failed  F7: 23 ok, 0 failed  F8: 24 ok, 0 failed
```

that is, 313 checks; the exit status is 0 when none fails and 1 otherwise. `--quiet` prints only the
summary and the failures, `--json report.json` writes every check. On Windows without WSL, use `py`
in place of `python3`.

**Signatures.** `verify.py` checks how the blocks are linked, not who signed them. The signatures of clients, endorsers
and ordering nodes, and the certificates of the signers, are checked by

```bash
python3 fabric/signatures.py fabric/ledgers/cloud-2026-12-25 fabric/ledgers/testnet-2026-12-25
```

which takes about three seconds and reports 553 and 613 valid signatures and no problem.

**What the verifier does.** It decodes the raw blocks (`*.block`) from the protobuf wire format and
checks the chain of block hashes; it resolves every version in a read set to the transaction that
wrote it and evaluates the rule of the contract again on those values; it builds the selective extract
of each case and finds, by search over the subsets of the confirmations of position, whether Q and B
are determined and the minimum certificates. The expected values are in [`cases/`](cases/), each with
its source in the manuscript of the time or in the supplement. The design, registered before the first run, is in
[`DESIGN.md`](DESIGN.md); the predictions F1–F9 are in its section 5.

**Is it really checking?** The digests in each recording's `SHA256SUMS` can be checked with
`sha256sum -c SHA256SUMS` in that directory. `python3 -m pytest tests/test_fabric.py` (needs pytest)
also alters copies of the recordings, a byte of a block, an expected value, a client record, and
checks that the verifier rejects each. The same can be done by hand: change one byte in the middle of
any `.block` file of a copy and run the verifier on the copy.

## Level 2: run the cases again

### Local conditions

| | Requirement | Notes |
|---|---|---|
| System | Linux x86_64, or Windows 11 with WSL 2 (Ubuntu) | recorded on Windows 11 with WSL 3.0.5.0 and Ubuntu 26.04.1 |
| Docker | Docker Engine; on Windows, Docker Desktop with the WSL 2 back end and *WSL Integration* on for Ubuntu | recorded with Docker Engine 29.10.2 |
| Fabric | 2.5.15 or newer; the recordings used 2.5.17 | Docker Engine 29 or newer needs Fabric 2.5.15 or newer |
| Go | 1.24 or newer for the client; 1.21 or newer for the chaincodes | the chaincodes are built in `fabric-ccenv`, the client on the host |
| Tools | git, curl, jq, Python 3, build-essential | `sudo apt install -y git curl jq build-essential python3 golang-go` |
| Network | access to GitHub, the Docker image registries and the Go module proxy during installation and `up` | none is needed for running the cases |
| Ports | 7050, 7051, 7053, 9051 and 9443–9445 free | the ports of the Fabric test network |
| Disk | about 3–4 GB in the Linux environment, plus the Docker images of Fabric | the repository should be in the Linux file system (for example `~`), not under `/mnt/c` |
| Memory, processors | about 8 GB of memory was enough for both recordings, the cloud one with two cores | |

### Steps

```bash
# 1. Fabric 2.5.17: binaries, samples and Docker images
mkdir -p ~/oee-fabric && cd ~/oee-fabric
curl -sSLO https://raw.githubusercontent.com/hyperledger/fabric/main/scripts/install-fabric.sh
chmod +x install-fabric.sh
./install-fabric.sh --fabric-version 2.5.17 docker samples binary
export PATH=$HOME/oee-fabric/fabric-samples/bin:$PATH
peer version                                   # v2.5.17

# 2. the repository, in the Linux file system
cd ~ && git clone https://github.com/ztes-team/oee-blockchain && cd oee-blockchain

# 3. the network, the client and the three chaincodes; all cases; the check; stop
fabric/network/x23.sh up
fabric/network/x23.sh run all
python3 fabric/verify.py fabric/ledgers/testnet-$(date +%Y-%m-%d)
fabric/network/x23.sh down
```

On the authors' laptop `run all` took about eight minutes. `x23.sh` reads `FABRIC_SAMPLES` if
fabric-samples is elsewhere; its header lists all settings. A single case is run with
`fabric/network/x23.sh run C3`.

**Without Docker.** `X23_NET=nano fabric/network/x23.sh up` (and the same prefix for `run` and
`down`) uses the nano test network of fabric-samples: orderers and peers as native processes, three Raft
ordering nodes, chaincode built by its external Go builder. The first recording was made this way.

### What must agree with the recordings, and what may not

A new run creates new identities, signatures and timestamps, so the transaction identifiers, the
signatures and the block hashes differ from the recorded ones, and so can the block numbers: the Docker
test network adds two configuration blocks for its anchor peers, so its cases start at block 6, those
of the nano network at block 4. The verifier does not compare these. What must agree, and what it
checks, is the order of the transactions of each run, which keys each evaluated attempt read and wrote
and from which transaction each version came, every verdict and the minimum certificates:
all 313 checks must pass.

### If something goes wrong

| Symptom | Cause and remedy |
|---|---|
| `up` fails when the peers build the chaincodes, with errors from Docker | Fabric older than 2.5.15 with Docker Engine 29 or newer: install 2.5.17 |
| `docker: command not found` in Ubuntu | Docker Desktop is not running, or *WSL Integration* is off for Ubuntu |
| `go mod tidy` fails in `up` | no access to the Go module proxy during installation |
| a port is in use | a network from an earlier run is still up: `fabric/network/x23.sh down` |
| `up` or `run` is very slow | the repository is under `/mnt/c`; clone it into the Linux home folder |
| one case fails in the middle | run it again alone, `fabric/network/x23.sh run C4`; each run gets a new channel |

The recordings were made on 25 December 2026; [`VERSIONS.md`](VERSIONS.md) records both environments.
