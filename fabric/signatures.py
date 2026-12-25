#!/usr/bin/env python3
"""Checks of the signatures in the recorded ledgers of study X23.

    python3 fabric/signatures.py fabric/ledgers/<tag> [more recordings]

`verify.py` checks the chain of block hashes, which shows that the blocks belong together, but not who
made them. This program checks that they were signed, with the Python standard library only (its own
ECDSA on the curve P-256 and its own reader of certificates). For every block of every run:

* the client's signature over each transaction, and that the transaction identifier is the SHA-256 of
  the nonce and the creator;
* every endorsement: the signature over the proposal response and the endorser's identity, and that the
  response names the hash of the very proposal in the transaction;
* the signature of the ordering node over the block header (every block but the first);
* that every signer's certificate is signed by a root or intermediate certificate that the
  configuration in the first block of the channel gives for the signer's organisation.

It does not evaluate the endorsement policy, revocation lists or the validity period of certificates.
The root certificates come from the ledger itself: whoever wants to rely on them must obtain them from
the organisations. Exit status 1 if anything fails.
"""
import argparse
import base64
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("x23_verify", HERE / "verify.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
fields, one, many = V.fields, V.one, V.many

# ---------------------------------------------------------------- ECDSA on P-256

P = 0xffffffff00000001000000000000000000000000ffffffffffffffffffffffff
N = 0xffffffff00000000ffffffffffffffffbce6faada7179e84f3b9cac2fc632551
B = 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b
G = (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
     0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5)


def _double(p):
    x, y, z = p
    if not y:
        return (0, 1, 0)
    d = z * z % P
    g = y * y % P
    b = x * g % P
    a = 3 * (x - d) * (x + d) % P
    x3 = (a * a - 8 * b) % P
    z3 = ((y + z) ** 2 - g - d) % P
    return x3, (a * (4 * b - x3) - 8 * g * g) % P, z3


def _add(p, q):
    if not p[2]:
        return q
    if not q[2]:
        return p
    x1, y1, z1 = p
    x2, y2, z2 = q
    z11, z22 = z1 * z1 % P, z2 * z2 % P
    u1, u2 = x1 * z22 % P, x2 * z11 % P
    s1, s2 = y1 * z2 * z22 % P, y2 * z1 * z11 % P
    if u1 == u2:
        return _double(p) if s1 == s2 else (0, 1, 0)
    h, r = u2 - u1, s2 - s1
    hh = h * h % P
    hhh = h * hh % P
    v = u1 * hh % P
    x3 = (r * r - hhh - 2 * v) % P
    return x3, (r * (v - x3) - s1 * hhh) % P, h * z1 * z2 % P


def ecdsa_ok(point, digest, signature):
    """Is the DER signature valid for the SHA-256 digest and the public point?"""
    try:
        (r, s), = [tuple(int.from_bytes(c, "big") for _, c in der_items(body))
                   for _, body in der_items(signature)][:1]
    except (ValueError, IndexError, V.Broken):
        return False
    if not (0 < r < N and 0 < s < N):
        return False
    w = pow(s, -1, N)
    u, v = int.from_bytes(digest, "big") * w % N, r * w % N
    g, q = (*G, 1), (*point, 1)
    table = {(1, 0): g, (0, 1): q, (1, 1): _add(g, q)}
    acc = (0, 1, 0)
    for i in range(255, -1, -1):
        acc = _double(acc)
        bits = (u >> i & 1, v >> i & 1)
        if bits != (0, 0):
            acc = _add(acc, table[bits])
    if not acc[2]:
        return False
    zi = pow(acc[2], -1, P)
    return acc[0] * zi * zi % P % N == r


# ---------------------------------------------------------------- DER and certificates

def der_items(b):
    """The (tag, content) pairs of a DER string."""
    out, i = [], 0
    while i < len(b):
        tag, n, i = b[i], b[i + 1], i + 2
        if n & 0x80:
            k = n & 0x7F
            n, i = int.from_bytes(b[i:i + k], "big"), i + k
        if i + n > len(b):
            raise V.Broken("truncated DER")
        out.append((tag, b[i:i + n]))
        i += n
    return out


def der_first(b):
    """The first element of b with its header, as raw bytes."""
    n, i = b[1], 2
    if n & 0x80:
        k = n & 0x7F
        n, i = int.from_bytes(b[2:2 + k], "big"), 2 + k
    return b[:i + n]


EC_P256 = bytes.fromhex("2a8648ce3d0201"), bytes.fromhex("2a8648ce3d030107")
ECDSA_SHA256 = bytes.fromhex("2a8648ce3d040302")


class Certificate:
    def __init__(self, pem):
        body = re.search(rb"-----BEGIN CERTIFICATE-----(.*?)-----END CERTIFICATE-----", pem, re.S).group(1)
        whole = der_items(base64.b64decode(body))[0][1]
        self.tbs = der_first(whole)
        (_, tbs), (_, algorithm), (_, signature) = der_items(whole)
        if der_items(algorithm)[0][1] != ECDSA_SHA256:
            raise V.Broken("a certificate is not signed with ECDSA and SHA-256")
        self.signature = signature[1:]
        items = [c for t, c in der_items(tbs) if t != 0xA0]          # without the version
        self.issuer, self.subject, key = items[2], items[4], der_items(items[5])
        if tuple(c for _, c in der_items(key[0][1])) != EC_P256 or key[1][1][:2] != b"\x00\x04":
            raise V.Broken("a certificate does not hold an uncompressed P-256 key")
        raw = key[1][1][2:]
        self.point = int.from_bytes(raw[:32], "big"), int.from_bytes(raw[32:], "big")
        x, y = self.point
        if (y * y - x * x * x + 3 * x - B) % P:
            raise V.Broken("a public key is not on the curve")

    def signed_by(self, other):
        return self.issuer == other.subject and ecdsa_ok(other.point, hashlib.sha256(self.tbs).digest(),
                                                         self.signature)


def organisations(raw):
    """MSP identifier -> root and intermediate certificates, from the configuration in the first block."""
    env = V.decode_block(raw)["data"][0]
    data = one(fields(one(fields(env), 1, b"")), 2, b"")
    group = one(fields(one(fields(data), 1, b"")), 2, b"")
    found = {}

    def walk(g):
        m = fields(g)
        for entry in many(m, 3):
            e = fields(entry)
            if V.text(one(e, 1, b"")) == "MSP":
                msp = fields(one(fields(one(fields(one(e, 2, b"")), 2, b"")), 2, b""))
                found[V.text(one(msp, 1, b""))] = [Certificate(c) for c in many(msp, 2) + many(msp, 3)]
        for entry in many(m, 2):
            walk(one(fields(entry), 2, b""))
    walk(group)
    return found


# ---------------------------------------------------------------- one ledger

class Signers:
    """Signer identities of one channel, each certificate checked once."""

    def __init__(self, orgs):
        self.orgs, self.known = orgs, {}

    def key(self, identity):
        if identity not in self.known:
            m = fields(identity)
            cert = Certificate(one(m, 2, b""))
            if not any(cert.signed_by(ca) for ca in self.orgs.get(V.text(one(m, 1, b"")), [])):
                raise V.Broken("a certificate is not signed by its organisation")
            self.known[identity] = cert.point
        return self.known[identity]

    def check(self, identity, message, signature):
        return ecdsa_ok(self.key(identity), hashlib.sha256(message).digest(), signature)


def header_bytes(b):
    n = b["number"].to_bytes(max(1, (b["number"].bit_length() + 8) // 8), "big")
    return V.der(0x30, V.der(0x02, n) + V.der(0x04, b["previous"]) + V.der(0x04, b["data_hash"]))


def check_ledger(raws):
    """(problems, counts) for the raw blocks of one channel."""
    problems, counts = [], {"client": 0, "endorsement": 0, "ordering": 0}
    signers = Signers(organisations(raws[0]))

    def verify(kind, where, identity, message, signature):
        try:
            ok = signers.check(identity, message, signature)
        except (V.Broken, ValueError, AttributeError, IndexError) as e:
            problems.append(f"{where}: {kind} signer: {e}")
            return
        counts[kind] += ok
        if not ok:
            problems.append(f"{where}: the {kind} signature is not valid")

    for raw in raws:
        b = V.decode_block(raw)
        where = f"block {b['number']}"
        if b["number"]:
            meta = fields(b["meta"][0])
            value, signatures = one(meta, 1, b""), many(meta, 2)
            if not signatures:
                problems.append(f"{where}: no signature of an ordering node")
            for s in signatures:
                sm = fields(s)
                head = one(sm, 1, b"")
                verify("ordering", where, one(fields(head), 1, b""), value + head + header_bytes(b), one(sm, 2, b""))
        for i, env in enumerate(b["data"]):
            em = fields(env)
            payload = one(em, 1, b"")
            pm = fields(payload)
            header = fields(one(pm, 1, b""))
            channel, signature_header = one(header, 1, b""), one(header, 2, b"")
            sh = fields(signature_header)
            creator, nonce = one(sh, 1, b""), one(sh, 2, b"")
            kind = one(fields(channel), 1, 0)
            if b["number"] == 0:
                continue                                              # the first block is not signed
            at = f"{where} tx {i}"
            verify("client", at, creator, payload, one(em, 2, b""))
            if kind != V.ENDORSER_TRANSACTION:
                continue
            tx_id = V.text(one(fields(channel), 5, b""))
            if hashlib.sha256(nonce + creator).hexdigest() != tx_id:
                problems.append(f"{at}: the identifier does not follow from the nonce and the creator")
            for action in many(fields(one(pm, 2, b"")), 1):
                cap = fields(one(fields(action), 2, b""))
                proposal, act = one(cap, 1, b""), fields(one(cap, 2, b""))
                response = one(act, 1, b"")
                want = hashlib.sha256(channel + signature_header + proposal).digest()
                if one(fields(response), 1, b"") != want:
                    problems.append(f"{at}: the endorsed response names another proposal")
                endorsements = many(act, 2)
                if not endorsements:
                    problems.append(f"{at}: no endorsement")
                for en in endorsements:
                    m = fields(en)
                    endorser = one(m, 1, b"")
                    verify("endorsement", at, endorser, response + endorser, one(m, 2, b""))
    return problems, counts


def check_recording(directory):
    total, problems, ledgers = {"client": 0, "endorsement": 0, "ordering": 0}, [], 0
    for blocks in sorted(Path(directory).glob("*/*/blocks")):
        name = "/".join(blocks.parts[-3:-1])
        found, counts = check_ledger(V.load_blocks(blocks))
        ledgers += 1
        problems += [f"{name}: {p}" for p in found]
        for k, v in counts.items():
            total[k] += v
    return ledgers, total, problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("recording", nargs="+", type=Path)
    failed = False
    for directory in ap.parse_args(argv).recording:
        ledgers, total, problems = check_recording(directory)
        print(f"{directory.name}: {ledgers} ledgers, valid signatures: {total['client']} of clients, "
              f"{total['endorsement']} endorsements, {total['ordering']} of ordering nodes; "
              f"{len(problems)} problems")
        for p in problems[:20]:
            print("  " + p)
        failed |= bool(problems) or not ledgers
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
