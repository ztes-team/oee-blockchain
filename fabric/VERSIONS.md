# Versions of the runs on Fabric

Each recording in [`ledgers/`](ledgers/) has the output of `peer version`, `go version` and the kernel
in its `ENVIRONMENT.txt`. This page adds what those commands do not show.

## `ledgers/cloud-2026-12-25`: the cloud workspace, 25 December 2026

| | |
|---|---|
| Fabric | 2.5.17, the official Linux release binaries (`hyperledger-fabric-linux-amd64-2.5.17.tar.gz`); `peer` and `orderer` commit `432ca1e`, built with Go 1.27.5 |
| Network | `test-network-nano-bash` of fabric-samples, commit `5789681b4f4d24e58fa40f19a69f5496892374b6` (18 September 2026): orderers and peers as native processes, no Docker; three Raft orderers, two organizations with two peers each; one peer of each organization (`peer0.org1`, `peer0.org2`) joins the channel of a run |
| Chaincode | built by the network's external Go builder with Go 1.24.7; `fabric-contract-api-go/v2` v2.2.0, `fabric-chaincode-go/v2` v2.0.0, `fabric-protos-go-apiv2` v0.3.4, gRPC 1.67.0, protobuf-go 1.36.1 |
| Client | `fabric/client` built with Go 1.24.7; `fabric-gateway` v1.10.0, `fabric-protos-go-apiv2` v0.3.7, gRPC 1.76.0, protobuf-go 1.36.10 |
| System | Linux 6.18.44, x86_64, two cores |

The workspace reaches GitHub but not the module hosts `golang.org`, `google.golang.org` and `gopkg.in`.
The Go modules were therefore taken, at the same versions, from their official GitHub repositories
(`golang/net`, `golang/sys`, `golang/text`, `golang/sync`, `grpc/grpc-go`, `protocolbuffers/protobuf-go`,
`googleapis/go-genproto`, `go-yaml/yaml`, `go-check/check`) through `replace` directives in a working copy
of the `go.mod` files, which is not committed. The source of the chaincodes and of the client is the
committed one.

## `ledgers/testnet-2026-12-25`: the authors' laptop, 25 December 2026

| | |
|---|---|
| System | Windows 11; WSL 3.0.5.0 (kernel 6.18.58.1-1, WSLg 1.0.79); Ubuntu 26.04.1 LTS |
| Docker | Docker Desktop, Docker Engine 29.10.2 |
| Fabric | 2.5.17, `peer` commit `432ca1e`, built with Go 1.27.5; images `fabric-peer`, `fabric-orderer`, `fabric-ccenv`, `fabric-baseos` 2.5.17; `fabric-ca` 1.5.17, which the test network does not use |
| Network | `test-network` of fabric-samples (Docker), commit `5789681b4f4d24e58fa40f19a69f5496892374b6`, the same as in the cloud recording: one ordering node, `peer0.org1` and `peer0.org2`, which join the channel of each run |
| Chaincode | built in `fabric-ccenv` 2.5.17 with Go 1.27.5 |
| Client | Go 1.26.8; `fabric-gateway` v1.10.0 |

Fabric 2.5.15 or newer is needed with Docker Engine 29 or newer: 2.5.15 fixed working with Docker
Engine v29+.
