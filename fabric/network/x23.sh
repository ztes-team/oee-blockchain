#!/usr/bin/env bash
#
# Runs the cases of study X23 (fabric/DESIGN.md) on a Fabric test network and records their ledgers.
#
#   fabric/network/x23.sh up          start the network, build the client, install the three chaincodes
#   fabric/network/x23.sh run C1      run every run of case C1 (or: run all)
#   fabric/network/x23.sh down        stop the network
#
# Each run gets its own channel, on which the chaincode of the case is approved by both organizations
# and committed with the endorsement policy AND('Org1MSP.peer','Org2MSP.peer'). The client then
# executes the steps of the run in order and fetches the blocks of the channel. The result goes to
# fabric/ledgers/<tag>/<case>/<run>/: transactions.json, blocks/<n>.block (raw, as the peer delivers
# them, with validation codes) and, for the blocks that hold the run's transactions, blocks/<n>.json
# (decoded with configtxlator, for reading).
#
# Environment:
#   X23_NET          testnet (default): the Docker test network of fabric-samples
#                    nano: test-network-nano-bash, Fabric as native processes, no Docker
#   FABRIC_SAMPLES   fabric-samples with bin/ and config/ (default: ~/oee-fabric/fabric-samples)
#   X23_TAG          name of the recording (default: <X23_NET>-<date>)
#   X23_CHAINCODE    directory of the chaincodes (default: fabric/chaincode of this repository)
#   X23_CLIENT       a built client (default: built here from fabric/client)
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
FABRIC="${REPO}/fabric"
NET="${X23_NET:-testnet}"
SAMPLES="${FABRIC_SAMPLES:-${HOME}/oee-fabric/fabric-samples}"
TAG="${X23_TAG:-${NET}-$(date +%Y-%m-%d)}"
CCDIR="${X23_CHAINCODE:-${FABRIC}/chaincode}"
WORK="${FABRIC}/network/.work/${NET}"
CLIENT="${X23_CLIENT:-${WORK}/x23client}"
POLICY="AND('Org1MSP.peer','Org2MSP.peer')"
export PATH="${SAMPLES}/bin:${PATH}"

say() { printf '\n== %s\n' "$*"; }

# retry <times> <command...>: a new channel has no Raft leader for its first seconds
retry() {
  local n="$1"; shift
  for _ in $(seq 1 "${n}"); do
    "$@" && return 0
    sleep 3
  done
  "$@"
}

if [ "${NET}" = "testnet" ]; then
  NETDIR="${SAMPLES}/test-network"
  CRYPTO="${NETDIR}/organizations"
  ORDERER_ADDR=localhost:7050
  ORDERER_CA="${CRYPTO}/ordererOrganizations/example.com/tlsca/tlsca.example.com-cert.pem"
  ORG1_ADDR=localhost:7051
  ORG2_ADDR=localhost:9051
  ORG1_TLSCA="${CRYPTO}/peerOrganizations/org1.example.com/tlsca/tlsca.org1.example.com-cert.pem"
  ORG2_TLSCA="${CRYPTO}/peerOrganizations/org2.example.com/tlsca/tlsca.org2.example.com-cert.pem"
elif [ "${NET}" = "nano" ]; then
  NETDIR="${SAMPLES}/test-network-nano-bash"
  CRYPTO="${NETDIR}/crypto-config"
  ORDERER_ADDR=127.0.0.1:6050
  ORDERER_CA="${CRYPTO}/ordererOrganizations/example.com/orderers/orderer.example.com/tls/ca.crt"
  ORG1_ADDR=127.0.0.1:7051
  ORG2_ADDR=127.0.0.1:7055
  ORG1_TLSCA="${CRYPTO}/peerOrganizations/org1.example.com/peers/peer0.org1.example.com/tls/ca.crt"
  ORG2_TLSCA="${CRYPTO}/peerOrganizations/org2.example.com/peers/peer0.org2.example.com/tls/ca.crt"
else
  echo "X23_NET must be testnet or nano" >&2
  exit 2
fi
ORDERER=(-o "${ORDERER_ADDR}" --ordererTLSHostnameOverride orderer.example.com --tls --cafile "${ORDERER_CA}")

# The peer CLI as the administrator of one organization (1 or 2).
as_org() {
  export FABRIC_CFG_PATH="${SAMPLES}/config"
  export CORE_PEER_TLS_ENABLED=true
  if [ "$1" = 1 ]; then
    export CORE_PEER_LOCALMSPID=Org1MSP CORE_PEER_ADDRESS="${ORG1_ADDR}" CORE_PEER_TLS_ROOTCERT_FILE="${ORG1_TLSCA}"
    export CORE_PEER_MSPCONFIGPATH="${CRYPTO}/peerOrganizations/org1.example.com/users/Admin@org1.example.com/msp"
  else
    export CORE_PEER_LOCALMSPID=Org2MSP CORE_PEER_ADDRESS="${ORG2_ADDR}" CORE_PEER_TLS_ROOTCERT_FILE="${ORG2_TLSCA}"
    export CORE_PEER_MSPCONFIGPATH="${CRYPTO}/peerOrganizations/org2.example.com/users/Admin@org2.example.com/msp"
  fi
}

profile() {
  local u1="${CRYPTO}/peerOrganizations/org1.example.com/users/User1@org1.example.com/msp"
  local u2="${CRYPTO}/peerOrganizations/org2.example.com/users/User1@org2.example.com/msp"
  cat > "${WORK}/connection.json" <<EOF
{"orgs": {
  "Org1": {"mspid": "Org1MSP", "peer": "${ORG1_ADDR}", "host": "peer0.org1.example.com", "tlsca": "${ORG1_TLSCA}",
           "certdir": "${u1}/signcerts", "keydir": "${u1}/keystore"},
  "Org2": {"mspid": "Org2MSP", "peer": "${ORG2_ADDR}", "host": "peer0.org2.example.com", "tlsca": "${ORG2_TLSCA}",
           "certdir": "${u2}/signcerts", "keydir": "${u2}/keystore"}}}
EOF
}

# Stops the nano network: its start script (which may still be waiting for its nodes), its nodes
# and the chaincode processes that the peers started.
stop_nano() {
  pkill -f "network.sh start" || true
  sleep 3
  pkill -9 -f "network.sh start" || true
  pkill -f "peer node start" || true
  pkill -x orderer || true
  pkill -f "chaincode -peer.address" || true
  sleep 2
}

start_network() {
  if [ "${NET}" = "testnet" ]; then
    (cd "${NETDIR}" && ./network.sh down && ./network.sh up)
  else
    stop_nano
    (cd "${NETDIR}" && ./network.sh clean >/dev/null 2>&1 || true)
    if [ ! -d "${NETDIR}/config" ]; then (cd "${NETDIR}" && ./configureExternalBuilders.sh); fi
    # no Docker: the peers build Go chaincode with the external builder of the nano network
    sed -i 's#endpoint: unix:///var/run/docker.sock#endpoint: ""#' "${NETDIR}/config/core.yaml"
    # network.sh takes the peers' Docker endpoint from the docker CLI if there is one; a stub that
    # answers nothing leaves it unset, so that no peer checks for a Docker daemon
    mkdir -p "${WORK}/nodocker"
    printf '#!/bin/sh\nexit 0\n' > "${WORK}/nodocker/docker"
    chmod +x "${WORK}/nodocker/docker"
    (cd "${NETDIR}" && PATH="${WORK}/nodocker:${PATH}" setsid nohup ./network.sh start > "${WORK}/network.log" 2>&1 &)
    for _ in $(seq 1 60); do
      grep -q "Fabric network running" "${WORK}/network.log" && return 0
      sleep 5
    done
    echo "the nano network did not start; see ${WORK}/network.log" >&2
    exit 1
  fi
}

cmd_up() {
  mkdir -p "${WORK}"
  say "network (${NET})"
  start_network
  profile
  if [ -z "${X23_CLIENT:-}" ]; then
    say "client"
    (cd "${FABRIC}/client" && go mod tidy && go build -o "${CLIENT}" .)
  fi
  for cc in consent payment debit; do
    say "chaincode ${cc}"
    (cd "${CCDIR}/${cc}" && go mod tidy && go mod vendor)
    as_org 1
    peer lifecycle chaincode package "${WORK}/${cc}.tar.gz" --path "${CCDIR}/${cc}" --lang golang --label "${cc}_1.0"
    peer lifecycle chaincode install "${WORK}/${cc}.tar.gz"
    as_org 2
    peer lifecycle chaincode install "${WORK}/${cc}.tar.gz"
    peer lifecycle chaincode calculatepackageid "${WORK}/${cc}.tar.gz" > "${WORK}/${cc}.id"
  done
  say "ready: fabric/network/x23.sh run all"
}

new_channel() {
  local ch="$1"
  if [ "${NET}" = "testnet" ]; then
    (cd "${NETDIR}" && ./network.sh createChannel -c "${ch}")
  else
    (cd "${NETDIR}" && FABRIC_CFG_PATH="${NETDIR}" configtxgen -profile ChannelUsingRaft \
      -outputBlock "channel-artifacts/${ch}.block" -channelID "${ch}")
    for port in 9443 9444 9445; do
      osnadmin channel join --channelID "${ch}" --config-block "${NETDIR}/channel-artifacts/${ch}.block" -o "localhost:${port}"
    done
    for org in 1 2; do
      as_org "${org}"
      for _ in $(seq 1 10); do
        peer channel join -b "${NETDIR}/channel-artifacts/${ch}.block" && break
        sleep 2
      done
    done
  fi
}

deploy() {
  local ch="$1" cc="$2"
  local id
  id="$(cat "${WORK}/${cc}.id")"
  for org in 1 2; do
    as_org "${org}"
    retry 20 peer lifecycle chaincode approveformyorg "${ORDERER[@]}" --channelID "${ch}" --name "${cc}" --version 1.0 \
      --package-id "${id}" --sequence 1 --signature-policy "${POLICY}" --waitForEvent
  done
  as_org 1
  retry 20 peer lifecycle chaincode commit "${ORDERER[@]}" --channelID "${ch}" --name "${cc}" --version 1.0 --sequence 1 \
    --signature-policy "${POLICY}" --peerAddresses "${ORG1_ADDR}" --tlsRootCertFiles "${ORG1_TLSCA}" \
    --peerAddresses "${ORG2_ADDR}" --tlsRootCertFiles "${ORG2_TLSCA}" --waitForEvent
  # wait until the chaincode answers on both peers
  for org in 1 2; do
    as_org "${org}"
    for _ in $(seq 1 30); do
      peer chaincode query -C "${ch}" -n "${cc}" -c '{"Args":["org.hyperledger.fabric:GetMetadata"]}' >/dev/null 2>&1 && break
      sleep 2
    done
  done
}

run_case() {
  local case="$1"
  local file="${FABRIC}/cases/${case}.json"
  [ -f "${file}" ] || { echo "no case ${file}" >&2; exit 2; }
  local cc runs
  cc="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["chaincode"])' "${file}")"
  runs="$(python3 -c 'import json,sys; print(" ".join(json.load(open(sys.argv[1]))["runs"]))' "${file}")"
  for run in ${runs}; do
    local ch out
    ch="x23-$(echo "${case}-${run}" | tr '[:upper:]' '[:lower:]')-$(date +%H%M%S)"
    out="${FABRIC}/ledgers/${TAG}/${case}/${run}"
    say "${case} run ${run} on channel ${ch}"
    rm -rf "${out}"
    mkdir -p "${out}"
    python3 -c 'import json,sys; c=json.load(open(sys.argv[1])); json.dump({"chaincode":c["chaincode"],"steps":c["runs"][sys.argv[2]]["steps"]},open(sys.argv[3],"w"),indent=2)' \
      "${file}" "${run}" "${WORK}/run.json"
    new_channel "${ch}"
    deploy "${ch}" "${cc}"
    "${CLIENT}" -profile "${WORK}/connection.json" -channel "${ch}" -run "${WORK}/run.json" -out "${out}"
    # a readable copy of the blocks that hold the transactions of the run
    for n in $(python3 -c 'import json,sys; print(" ".join(sorted({str(s["block"]) for s in json.load(open(sys.argv[1]))["steps"] if s.get("block") is not None})))' "${out}/transactions.json"); do
      configtxlator proto_decode --type common.Block --input "${out}/blocks/${n}.block" --output "${out}/blocks/${n}.json"
    done
  done
}

cmd_run() {
  [ -f "${WORK}/connection.json" ] || { echo "run 'x23.sh up' first" >&2; exit 2; }
  if [ "$1" = "all" ]; then
    for c in C1 C2 C3 C4 C5 C6; do run_case "${c}"; done
  else
    run_case "$1"
  fi
  (cd "${FABRIC}/ledgers/${TAG}" && find . -type f \( -name '*.block' -o -name 'transactions.json' \) | sort \
    | xargs sha256sum > SHA256SUMS)
  {
    echo "network: ${NET}"
    peer version
    echo "go (client and chaincode): $(go version)"
    if [ "${NET}" = "testnet" ]; then docker version --format 'docker engine: {{.Server.Version}}'; fi
    uname -srm
  } > "${FABRIC}/ledgers/${TAG}/ENVIRONMENT.txt" 2>&1 || true
  say "recorded in fabric/ledgers/${TAG}; check with: python3 fabric/verify.py fabric/ledgers/${TAG}"
}

cmd_down() {
  if [ "${NET}" = "testnet" ]; then
    (cd "${NETDIR}" && ./network.sh down)
  else
    stop_nano
    (cd "${NETDIR}" && ./network.sh clean) || true
  fi
}

case "${1:-}" in
  up) cmd_up ;;
  run) cmd_run "${2:?case or all}" ;;
  down) cmd_down ;;
  *) sed -n '3,22p' "$0"; exit 2 ;;
esac
