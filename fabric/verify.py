#!/usr/bin/env python3
"""The independent verifier of study X23 (fabric/DESIGN.md, section 6).

    python3 fabric/verify.py fabric/ledgers/<tag> [--cases fabric/cases] [--json report.json]

It reads the recorded ledgers of the cases C1-C6, with the Python standard library only, and decides
the predictions F1-F8 of the design: no Fabric, no protobuf library and no code of the chaincodes or of
ZTES Minimal is used. For every run it

1. decodes the raw blocks from the protobuf wire format and checks the chain of block hashes: the data
   hash over the envelopes and the hash of each header, linked by the previous hash;
2. finds each transaction of the run by its identifier, with its block number, its index, its
   validation code, its read set with versions and its write set, and replays the world state from
   the valid transactions, so that every version read resolves to the transaction that wrote it;
3. evaluates the rule of the contract again on the values its read set names (F7), from its own
   statement of the rules, and checks that the rule reads exactly the keys of the read set;
4. builds the selective extract (the local streams, the judged attempt, the relations known in
   advance) and, by search over the subsets of the confirmations of position, decides whether the
   outcome Q and the history B are determined and finds the least numbers of confirmations and the
   shortest proofs (F2-F4); each confirmation is backed by the positions of two checked transactions;
5. compares every result with the expected value of the case file and stops at nothing: all
   differences are reported, and the exit status is 1 if there is one.
"""
import argparse
import hashlib
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES = {0: "VALID", 1: "NIL_ENVELOPE", 2: "BAD_PAYLOAD", 3: "BAD_COMMON_HEADER", 4: "BAD_CREATOR_SIGNATURE",
         5: "INVALID_ENDORSER_TRANSACTION", 6: "INVALID_CONFIG_TRANSACTION", 7: "UNSUPPORTED_TX_PAYLOAD",
         8: "BAD_PROPOSAL_TXID", 9: "DUPLICATE_TXID", 10: "ENDORSEMENT_POLICY_FAILURE", 11: "MVCC_READ_CONFLICT",
         12: "PHANTOM_READ_CONFLICT", 13: "UNKNOWN_TX_TYPE", 14: "TARGET_CHAIN_NOT_FOUND", 15: "MARSHAL_TX_ERROR",
         16: "NIL_TXACTION", 17: "EXPIRED_CHAINCODE", 18: "CHAINCODE_VERSION_CONFLICT", 19: "BAD_HEADER_EXTENSION",
         20: "BAD_CHANNEL_HEADER", 21: "BAD_RESPONSE_PAYLOAD", 22: "BAD_RWSET", 23: "ILLEGAL_WRITESET",
         24: "INVALID_WRITESET", 25: "INVALID_CHAINCODE", 254: "NOT_VALIDATED", 255: "INVALID_OTHER_REASON"}
ENDORSER_TRANSACTION = 3
TRANSACTIONS_FILTER = 2
LIMIT = 50


class Broken(Exception):
    """A ledger that cannot be decoded or does not hold together."""


# ---------------------------------------------------------------- the protobuf wire format

def _varint(b, i):
    n = shift = 0
    while True:
        if i >= len(b):
            raise Broken("truncated varint")
        c = b[i]
        i += 1
        n |= (c & 0x7F) << shift
        if not c & 0x80:
            return n, i
        shift += 7


def fields(b):
    """Field number -> list of values; a length-delimited value is bytes, with its span in b."""
    out, i = {}, 0
    while i < len(b):
        key, i = _varint(b, i)
        num, wt = key >> 3, key & 7
        if wt == 0:
            v, i = _varint(b, i)
            span = None
        elif wt == 2:
            n, i = _varint(b, i)
            if i + n > len(b):
                raise Broken("truncated field")
            v, span = bytes(b[i:i + n]), (i, i + n)
            i += n
        elif wt == 1:
            v, i, span = int.from_bytes(b[i:i + 8], "little"), i + 8, None
        elif wt == 5:
            v, i, span = int.from_bytes(b[i:i + 4], "little"), i + 4, None
        else:
            raise Broken(f"wire type {wt}")
        out.setdefault(num, []).append((v, span))
    return out


def one(m, num, default=None):
    v = m.get(num)
    return v[0][0] if v else default


def many(m, num):
    return [v for v, _ in m.get(num, [])]


def text(b):
    # keys, values and arguments of the chaincodes are UTF-8; those of the system chaincodes need not be
    return b.decode("utf-8", "surrogateescape") if isinstance(b, bytes) else b


# ---------------------------------------------------------------- blocks and transactions

def der_length(n):
    if n < 128:
        return bytes([n])
    s = n.to_bytes((n.bit_length() + 7) // 8, "big")
    return bytes([0x80 | len(s)]) + s


def der(tag, content):
    return bytes([tag]) + der_length(len(content)) + content


def header_hash(number, previous, data_hash):
    """SHA-256 of the ASN.1 DER sequence (number, previous hash, data hash) of a block header."""
    n = number.to_bytes(max(1, (number.bit_length() + 8) // 8), "big")
    seq = der(0x02, n) + der(0x04, previous) + der(0x04, data_hash)
    return hashlib.sha256(der(0x30, seq)).digest()


def decode_block(raw):
    m = fields(raw)
    h = fields(one(m, 1, b""))
    d = fields(one(m, 2, b""))
    md = fields(one(m, 3, b""))
    data = many(d, 1)
    meta = many(md, 1)
    return {"number": one(h, 1, 0), "previous": one(h, 2, b""), "data_hash": one(h, 3, b""),
            "data": data, "meta": meta}


def decode_rwset(b):
    kv = fields(b)
    reads = {}
    for r in many(kv, 1):
        rm = fields(r)
        ver = one(rm, 2)
        if ver is not None:
            vm = fields(ver)
            ver = (one(vm, 1, 0), one(vm, 2, 0))
        reads[text(one(rm, 1, b""))] = ver
    ranges = []
    for q in many(kv, 2):
        qm = fields(q)
        raw = one(qm, 4)
        items = []
        if raw is not None:
            for r in many(fields(raw), 1):
                rm = fields(r)
                ver = one(rm, 2)
                if ver is not None:
                    vm = fields(ver)
                    ver = (one(vm, 1, 0), one(vm, 2, 0))
                items.append((text(one(rm, 1, b"")), ver))
        ranges.append({"start": text(one(qm, 1, b"")), "end": text(one(qm, 2, b"")),
                       "exhausted": bool(one(qm, 3, 0)), "merkle": one(qm, 5) is not None, "reads": items})
    writes = {}
    for w in many(kv, 3):
        wm = fields(w)
        writes[text(one(wm, 1, b""))] = None if one(wm, 2, 0) else text(one(wm, 3, b""))
    return {"reads": reads, "ranges": ranges, "writes": writes}


def decode_tx(env, number, index, code):
    pm = fields(one(fields(env), 1, b""))
    ch = fields(one(fields(one(pm, 1, b"")), 1, b""))
    tx = {"block": number, "index": index, "pos": (number, index), "code": CODES.get(code, str(code)),
          "valid": code == 0, "type": one(ch, 1, 0), "tx_id": text(one(ch, 5, b"")), "channel": text(one(ch, 4, b"")),
          "chaincode": None, "args": [], "ns": {}, "status": None, "payload": None}
    if tx["type"] != ENDORSER_TRANSACTION:
        return tx
    actions = many(fields(one(pm, 2, b"")), 1)
    if len(actions) != 1:
        raise Broken(f"block {number} tx {index}: {len(actions)} actions")
    cap = fields(one(fields(actions[0]), 2, b""))
    spec = fields(one(fields(one(fields(one(cap, 1, b"")), 1, b"")), 1, b""))
    tx["args"] = [text(a) for a in many(fields(one(spec, 3, b"")), 1)]
    prp = fields(one(fields(one(cap, 2, b"")), 1, b""))
    cca = fields(one(prp, 2, b""))
    resp = fields(one(cca, 3, b""))
    tx["status"] = one(resp, 1, 0)
    tx["payload"] = text(one(resp, 3, b""))
    tx["chaincode"] = text(one(fields(one(cca, 4, b"")), 1, b""))
    for ns in many(fields(one(cca, 1, b"")), 2):
        nm = fields(ns)
        tx["ns"][text(one(nm, 1, b""))] = decode_rwset(one(nm, 2, b""))
    return tx


def load_blocks(directory):
    files = sorted(Path(directory).glob("*.block"), key=lambda p: int(p.stem))
    if not files:
        raise Broken(f"no blocks in {directory}")
    return [f.read_bytes() for f in files]


def check_chain(raws):
    """Problems with the chain of block hashes, from the raw blocks; empty if the chain holds."""
    problems, previous = [], None
    for i, raw in enumerate(raws):
        try:
            b = decode_block(raw)
        except Broken as e:
            problems.append(f"block {i}: cannot be decoded ({e})")
            previous = None
            continue
        if b["number"] != i:
            problems.append(f"block {i} has number {b['number']}")
        if hashlib.sha256(b"".join(b["data"])).digest() != b["data_hash"]:
            problems.append(f"block {i}: the data hash does not match the envelopes")
        if previous is not None and b["previous"] != previous:
            problems.append(f"block {i}: the previous hash does not match block {i - 1}")
        previous = header_hash(b["number"], b["previous"], b["data_hash"])
    return problems


class Ledger:
    """The transactions of one channel in order, with the world state replayed from the valid ones."""

    def __init__(self, raws):
        self.txs, self.by_id, self.at = [], {}, {}
        for raw in raws:
            b = decode_block(raw)
            flags = b["meta"][TRANSACTIONS_FILTER] if len(b["meta"]) > TRANSACTIONS_FILTER else b""
            if len(flags) != len(b["data"]):
                raise Broken(f"block {b['number']}: {len(flags)} validation codes for {len(b['data'])} transactions")
            for i, env in enumerate(b["data"]):
                tx = decode_tx(env, b["number"], i, flags[i])
                self.txs.append(tx)
                self.at[tx["pos"]] = tx
                if tx["tx_id"]:
                    self.by_id[tx["tx_id"]] = tx
        self.problems = []
        self.state = {}       # namespace -> key -> (value, position)
        self.before = {}      # tx position -> namespace -> state before the transaction
        for tx in self.txs:
            if tx["type"] != ENDORSER_TRANSACTION:
                continue
            self.before[tx["pos"]] = {ns: dict(st) for ns, st in self.state.items()}
            self._check_versions(tx)
            if tx["valid"]:
                for ns, rw in tx["ns"].items():
                    st = self.state.setdefault(ns, {})
                    for k, v in rw["writes"].items():
                        if v is None:
                            st.pop(k, None)
                        else:
                            st[k] = (v, tx["pos"])

    def _check_versions(self, tx):
        """A valid transaction read the current versions; an MVCC conflict read a stale one."""
        stale = False
        for ns, rw in tx["ns"].items():
            st = self.state.get(ns, {})
            for k, ver in rw["reads"].items():
                cur = st.get(k, (None, None))[1]
                if ver != cur:
                    stale = True
            for q in rw["ranges"]:
                cur = sorted((k, p) for k, (_, p) in st.items() if q["start"] <= k < q["end"])
                if q["merkle"] or cur != sorted(q["reads"]):
                    stale = True
        if tx["valid"] and stale:
            self.problems.append(f"tx {tx['pos']} is valid but read a version that is not current")
        if tx["code"] in ("MVCC_READ_CONFLICT", "PHANTOM_READ_CONFLICT") and not stale:
            self.problems.append(f"tx {tx['pos']} is {tx['code']} but every version it read is current")

    def writer(self, ns, key, ver):
        """The transaction that wrote version ver of key, and the value it wrote."""
        if ver is None:
            return None, None
        w = self.at.get(tuple(ver))
        if w is None or not w["valid"] or key not in w["ns"].get(ns, {}).get("writes", {}):
            raise Broken(f"version {ver} of {key} was not written by a valid transaction")
        return w, w["ns"][ns]["writes"][key]


# ---------------------------------------------------------------- the rules of the contracts

class View:
    """What a rule may read: point reads and range reads, with a record of what it read."""

    def __init__(self, point, ranges):
        self.point, self.ranges = point, ranges
        self.read, self.read_ranges = set(), set()

    def get(self, key):
        self.read.add(key)
        return self.point(key)

    def range(self, prefix):
        self.read_ranges.add(prefix + "_")
        return self.ranges(prefix + "_", prefix + "_~")


def rule_pay(v, args):
    """consent.Pay: d1 admits an order with cover; d2 also needs a recorded consent act and at most 50;
    d3 admits nothing. Returns the rule in force and the outcome."""
    oid, amount = args[0], int(args[1])
    if v.get("ORDER_" + oid) is not None:
        return None, None
    rule, bal = v.get("RULE"), int(v.get("BAL"))
    if rule == "d1":
        return rule, bal >= amount
    if rule == "d2":
        consent = v.get("CONSENT")
        return rule, bal >= amount and amount <= LIMIT and consent not in (None, "none")
    return rule, False


def rule_transfer(v, args):
    """payment.Transfer: admitted if the check of its request passed or an override is recorded."""
    tid = int(args[0])
    reqs = [json.loads(x) for _, x in v.range("REQ")]
    checks = [json.loads(x) for _, x in v.range("CHK")]
    overrides = [json.loads(x) for _, x in v.range("OVR")]
    transfers = [json.loads(x) for _, x in v.range("TRF")]
    if sum(t["admitted"] for t in transfers) + 1 != tid:
        return None, None
    if not any(r["id"] == tid for r in reqs) or not any(c["id"] == tid for c in checks):
        return None, None
    passed = next(c["passed"] for c in checks if c["id"] == tid)
    return None, passed or any(o["id"] == tid for o in overrides)


def rule_debit(v, args):
    """debit.Debit: d1 needs a positive amount, a free number, cover and the owner's signature; d2 also
    needs at most 50 and the recipient's signature."""
    no, amount = int(args[0]), int(args[1])
    owner, recipient = args[3] == "true", args[4] == "true"
    rule, bal = v.get("RULE"), int(v.get("BAL"))
    free = v.get(f"KEY_{no:03d}") is None
    ok = amount > 0 and free and bal >= amount and owner
    if rule == "d2":
        ok = ok and amount <= LIMIT and recipient
    elif rule != "d1":
        ok = False
    if ok:
        v.range("DEB")
    return rule, ok


RULES = {("consent", "Pay"): rule_pay, ("payment", "Transfer"): rule_transfer, ("debit", "Debit"): rule_debit}


def recorded_outcome(tx, cc):
    """The outcome the chaincode recorded: the admitted flag of its record, or True for a committed debit."""
    w = tx["ns"].get(cc, {}).get("writes", {})
    fn = tx["args"][0] if tx["args"] else ""
    if fn == "Pay":
        return json.loads(w["ORDER_" + tx["args"][1]])["admitted"]
    if fn == "Transfer":
        return json.loads(w[f"TRF_{int(tx['args'][1]):03d}"])["admitted"]
    return True


# ---------------------------------------------------------------- one run

class Run:
    def __init__(self, case, name, directory):
        self.case, self.name, self.dir = case, name, Path(directory)
        self.cc = case["chaincode"]
        self.raws = load_blocks(self.dir / "blocks")
        self.chain = check_chain(self.raws)
        self.ledger = Ledger(self.raws)
        self.record = json.loads((self.dir / "transactions.json").read_text(encoding="utf-8"))
        self.steps = {s["label"]: s for s in self.record["steps"]}
        self.tx = {}
        for s in self.record["steps"]:
            if s.get("submitted"):
                t = self.ledger.by_id.get(s["tx_id"])
                if t is not None:
                    self.tx[s["label"]] = t
        self.label_at = {t["pos"]: lab for lab, t in self.tx.items()}

    def label(self, tx):
        return None if tx is None else self.label_at.get(tx["pos"], f"tx{tx['pos']}")

    def point_view(self, tx):
        rw = tx["ns"].get(self.cc, {"reads": {}, "ranges": []})
        vals = {}
        for k, ver in rw["reads"].items():
            vals[k] = self.ledger.writer(self.cc, k, ver)[1]
        rng = {}
        for q in rw["ranges"]:
            rng[(q["start"], q["end"])] = [(k, self.ledger.writer(self.cc, k, ver)[1]) for k, ver in q["reads"]]

        def point(k):
            if k not in vals:
                raise Broken(f"the rule reads {k}, which is not in the read set")
            return vals[k]

        def ranges(a, b):
            if (a, b) not in rng:
                raise Broken(f"the rule reads the range {a}, which is not in the read set")
            return rng[(a, b)]
        return View(point, ranges), rw

    def replay(self, tx):
        """F7: evaluate the rule again on the values the read set names."""
        fn = tx["args"][0]
        v, rw = self.point_view(tx)
        rule, outcome = RULES[(self.cc, fn)](v, tx["args"][1:])
        problems = []
        if set(rw["reads"]) != v.read:
            problems.append(f"read set {sorted(rw['reads'])}, the rule reads {sorted(v.read)}")
        if {q["start"] for q in rw["ranges"]} != v.read_ranges:
            problems.append(f"ranges {sorted(q['start'] for q in rw['ranges'])}, the rule reads {sorted(v.read_ranges)}")
        rec = recorded_outcome(tx, self.cc)
        if outcome != rec:
            problems.append(f"the rule gives {outcome}, the record says {rec}")
        return rule, outcome, problems


# ---------------------------------------------------------------- the extract

def subsets(items):
    items = sorted(items)
    for n in range(len(items) + 1):
        for c in combinations(items, n):
            yield frozenset(c)


def signed(s, j):
    return " ".join(sorted(x + "D" if x in j else "D" + x for x in s)) or "∅"


def plain(s):
    return " ".join(sorted(s)) or "∅"


def parse_set(t):
    return frozenset() if t in ("∅", "") else frozenset(t.split())


def extract(run):
    """The possible cuts of the judged attempt under the extract, the values of Q and B on each, and the
    least confirmations for the actual cut."""
    ex = run.case["extract"]
    window, judged = ex["window"], ex["judged"]
    pos = {x: run.tx[x]["pos"] for x in window}
    problems = []
    rel = [tuple(p) for p in ex["known"]]
    for stream in ex["streams"].values():
        rel += list(zip(stream, stream[1:]))
    for a, b in rel:
        if not pos[a] < pos[b]:
            problems.append(f"the ledger orders {b} before {a}, against a relation known in advance")
    first = min(pos.values())
    for lab, t in run.tx.items():
        if lab not in window and t["valid"] and t["pos"] > first:
            problems.append(f"{lab} is not in the window but follows its first event")
    signs = [x for x in window if x != judged]
    j = frozenset(x for x in signs if pos[x] < pos[judged])
    cuts = []
    for k in subsets(signs):
        if all((b not in k or a in k) if judged not in (a, b) else (a in k if b == judged else b not in k)
               for a, b in rel):
            cuts.append(k)
    if j not in cuts:
        problems.append("the actual cut is not among the possible cuts")
    pre = {k: v for k, (v, _) in run.ledger.before[first].get(run.cc, {}).items()}
    writes = {x: run.tx[x]["ns"].get(run.cc, {}).get("writes", {}) for x in signs}
    stream_of = {x: s for s, xs in ex["streams"].items() for x in xs}
    keys_of = {s: set().union(*(writes[x] for x in xs if x in writes)) for s, xs in ex["streams"].items()}
    fn = run.tx[judged]["args"]
    rule_fn = RULES[(run.cc, fn[0])]
    Q, B = {}, {}
    for k in cuts:
        st = dict(pre)
        for x in sorted(k, key=lambda y: pos[y]):
            for key, val in writes[x].items():
                if val is None:
                    st.pop(key, None)
                else:
                    st[key] = val
        v = View(st.get, lambda a, b, st=st: sorted((key, val) for key, val in st.items() if a <= key < b))
        rule, outcome = rule_fn(v, fn[1:])
        activation = st.get("RULE") if "RULE" in v.read else None
        read = []
        for s, keys in keys_of.items():
            if keys & v.read or any(any(r <= key < r[:-1] + "_~" for key in keys) for r in v.read_ranges):
                read.append((s, frozenset(x for x in k if stream_of.get(x) == s)))
        Q[k] = (activation, outcome)
        B[k] = (activation, frozenset(read))
    return {"window": window, "judged": judged, "signs": signs, "pos": pos, "cut": j, "cuts": cuts,
            "Q": Q, "B": B, "problems": problems}


def sufficient(val, s, j, pool):
    return all(val[k] == val[j] for k in pool if k & s == j & s)


def proofs(e):
    j, cuts, Q, B, signs = e["cut"], e["cuts"], e["Q"], e["B"], e["signs"]
    all_s = list(subsets(signs))
    qs = [s for s in all_s if sufficient(Q, s, j, cuts)]
    bs = [s for s in all_s if sufficient(B, s, j, cuts)]
    a, b = min(map(len, qs)), min(map(len, bs))
    qmin = [s for s in qs if len(s) == a]
    bmin = [s for s in bs if len(s) == b]
    same = [k for k in cuts if Q[k] == Q[j]]
    d = min(len(t) for t in all_s if sufficient(B, t, j, same))
    supp = {s: min(len(t) for t in all_s if not t & s and sufficient(B, s | t, j, cuts)) for s in qmin}
    return {"a": a, "b": b, "d": d, "qmin": qmin, "bmin": bmin, "supp": supp, "K": a + min(supp.values()),
            "sufficient_Q": lambda s: sufficient(Q, s, j, cuts), "sufficient_B": lambda s: sufficient(B, s, j, cuts)}


# ---------------------------------------------------------------- checks

class Report:
    def __init__(self):
        self.items = []

    def check(self, case, run, pred, what, ok, detail=""):
        self.items.append({"case": case, "run": run, "prediction": pred, "check": what, "ok": bool(ok),
                           "detail": detail})
        return ok

    def failed(self):
        return [i for i in self.items if not i["ok"]]


def verify_run(rep, case, run, exp):
    c, r = case["case"], run.name
    preds = case["predictions"]
    main = preds[0]
    rep.check(c, r, main, "chain of block hashes", not run.chain, "; ".join(run.chain))
    rep.check(c, r, main, "versions read are current, conflicts are stale", not run.ledger.problems,
              "; ".join(run.ledger.problems))
    for s in run.record["steps"]:
        t = run.tx.get(s["label"])
        if s.get("submitted"):
            ok = t is not None and t["code"] == s.get("code") and t["block"] == s.get("block")
            rep.check(c, r, main, f"{s['label']} is in the ledger as recorded", ok,
                      "" if ok else f"ledger {t and (t['code'], t['block'])}, client {s.get('code'), s.get('block')}")
        else:
            rep.check(c, r, main, f"{s['label']} was refused and left no transaction",
                      s["tx_id"] not in run.ledger.by_id and not s["endorsed"])
    # F7: every committed judged attempt
    for lab, t in run.tx.items():
        if t["valid"] and t["args"] and (run.cc, t["args"][0]) in RULES:
            rule, outcome, problems = run.replay(t)
            rep.check(c, r, "F7", f"replay of {lab} ({t['args'][0]}, rule {rule}) gives the recorded outcome",
                      not problems, "; ".join(problems))
    for lab, want in exp.get("outcome", {}).items():
        t = run.tx.get(lab)
        got = t is not None and t["valid"] and recorded_outcome(t, run.cc)
        rep.check(c, r, main, f"{lab} is valid and {'admitted' if want else 'refused'}",
                  t is not None and t["valid"] and got == want, f"got {got}")
    for lab, want in exp.get("reads", {}).items():
        t = run.tx[lab]
        rw = t["ns"].get(run.cc, {"reads": {}})
        got = {k: run.label(run.ledger.writer(run.cc, k, ver)[0]) for k, ver in rw["reads"].items()}
        rep.check(c, r, main, f"read set of {lab}: {want}", got == want, f"got {got}")
    for lab, want in exp.get("writes", {}).items():
        w = run.tx[lab]["ns"][run.cc]["writes"]
        got = {k: (json.loads(v) if k.startswith("ORDER_") else v) for k, v in w.items()}
        rep.check(c, r, main, f"write set of {lab}: {want}", got == want, f"got {got}")
    for lab, code in exp.get("invalid", {}).items():
        t = run.tx.get(lab)
        later = [u for u in run.ledger.txs if t and u["pos"] > t["pos"] and any(
            ver == t["pos"] for rw in u["ns"].values() for ver in rw["reads"].values())]
        rep.check(c, r, main, f"{lab} is {code} and no later read names it",
                  t is not None and t["code"] == code and not later, f"got {t and t['code']}")
    for a, b in exp.get("same_block", []):
        rep.check(c, r, main, f"{a} and {b} are in one block", run.tx[a]["block"] == run.tx[b]["block"],
                  f"blocks {run.tx[a]['block']}, {run.tx[b]['block']}")
    for a, b in exp.get("before", []):
        rep.check(c, r, main, f"{a} precedes {b}", run.tx[a]["pos"] < run.tx[b]["pos"],
                  f"positions {run.tx[a]['pos']}, {run.tx[b]['pos']}")
    if "committed" in exp:
        got = [lab for lab in sorted(run.tx, key=lambda x: run.tx[x]["pos"]) if run.tx[lab]["valid"] and lab != "init"]
        rep.check(c, r, main, "the committed transactions in order", got == exp["committed"], f"got {got}")
    for lab in exp.get("refused", []):
        s = run.steps[lab]
        rep.check(c, r, main, f"{lab} was refused at endorsement", not s["endorsed"] and lab not in run.tx, s.get("error", ""))
    for lab, want in exp.get("balance_after", {}).items():
        t = run.tx[lab]
        st = run.ledger.before[t["pos"]].get(run.cc, {})
        w = t["ns"][run.cc]["writes"]
        got = int(w["BAL"]) if "BAL" in w else int(st["BAL"][0])
        rep.check(c, r, main, f"balance after {lab} is {want}", got == want, f"got {got}")
    if "extract" in exp:
        e = extract(run)
        rep.check(c, r, main, "the ledger agrees with the extract", not e["problems"], "; ".join(e["problems"]))
        p = proofs(e)
        x = exp["extract"]
        j = e["cut"]
        got = {"Q_cost": p["a"], "B_cost": p["b"], "d": p["d"], "K": p["K"],
               "Q_proofs": sorted(signed(s, j) for s in p["qmin"]), "B_proofs": sorted(signed(s, j) for s in p["bmin"]),
               "Q_proofs_events": sorted(plain(s) for s in p["qmin"]),
               "B_proofs_events": sorted(plain(s) for s in p["bmin"]),
               "supplements": {signed(s, j): v for s, v in p["supp"].items()}}
        for k, want in x.items():
            if k in got:
                g = got[k]
                if isinstance(want, list):
                    want = sorted(want)
                rep.check(c, r, main, f"{k} = {want}", g == want, f"got {g}")
            elif k in ("Q_sufficient", "B_sufficient", "B_not_sufficient"):
                f = p["sufficient_Q" if k[0] == "Q" else "sufficient_B"]
                for t in want:
                    ok = f(parse_set(t)) == (k != "B_not_sufficient")
                    rep.check(c, r, main, f"{t} is {'not ' if k == 'B_not_sufficient' else ''}sufficient for {k[0]}", ok)
        # each confirmation of a shortest proof is backed by two checked positions
        for y in sorted(set().union(*p["qmin"], *p["bmin"])):
            ok = e["pos"][y] in run.ledger.at and e["pos"][e["judged"]] in run.ledger.at
            rep.check(c, r, main, f"confirmation {signed({y}, j)} is backed by positions "
                      f"{e['pos'][y]} and {e['pos'][e['judged']]}", ok)
        if "F8" in preds:
            for s in p["bmin"]:
                for y in s:
                    rep.check(c, r, "F8", f"without {signed({y}, j)} the proof {signed(s, j)} leaves B undetermined",
                              not p["sufficient_B"](s - {y}))
    # F8: one altered byte in a recorded block
    t = max((u for u in run.tx.values()), key=lambda u: u["pos"])
    raw = bytearray(run.raws[t["block"]])
    span = fields(fields(bytes(raw))[2][0][0])
    lo = fields(bytes(raw))[2][0][1][0] + span[1][0][1][0]
    i = lo + (span[1][0][1][1] - span[1][0][1][0]) // 2
    raw[i] ^= 0x01
    tampered = list(run.raws)
    tampered[t["block"]] = bytes(raw)
    rep.check(c, r, "F8", f"one altered byte in block {t['block']} fails the chain check", bool(check_chain(tampered)))


def verify_case(rep, case, runs):
    for name, run in runs.items():
        verify_run(rep, case, run, case["runs"][name].get("expect", {}))
    eq = case.get("expect", {}).get("equal_writes")
    if eq:
        ws = [runs[r].tx[eq["label"]]["ns"][case["chaincode"]]["writes"] for r in eq["runs"]]
        rep.check(case["case"], ",".join(eq["runs"]), case["predictions"][0],
                  f"{eq['label']} has equal write sets in runs {eq['runs']}", all(w == ws[0] for w in ws))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("ledgers", type=Path, help="fabric/ledgers/<tag>")
    ap.add_argument("--cases", type=Path, default=HERE / "cases")
    ap.add_argument("--json", type=Path, help="write the full report as JSON")
    ap.add_argument("--quiet", action="store_true", help="print only the summary and failures")
    a = ap.parse_args(argv)
    rep = Report()
    for cf in sorted(a.cases.glob("C*.json")):
        case = json.loads(cf.read_text(encoding="utf-8"))
        runs = {}
        for name in case["runs"]:
            d = a.ledgers / case["case"] / name
            try:
                runs[name] = Run(case, name, d)
            except (Broken, OSError, KeyError, ValueError) as e:
                rep.check(case["case"], name, case["predictions"][0], "the run can be read", False, str(e))
        if len(runs) == len(case["runs"]):
            try:
                verify_case(rep, case, runs)
            except (Broken, KeyError, ValueError) as e:
                rep.check(case["case"], "-", case["predictions"][0], "the case can be checked", False, repr(e))
    by = {}
    for i in rep.items:
        by.setdefault(i["prediction"], [0, 0])[0 if i["ok"] else 1] += 1
    if not a.quiet:
        for i in rep.items:
            print(f"{'ok  ' if i['ok'] else 'FAIL'} {i['case']} {i['run']:<6} {i['prediction']:<3} {i['check']}"
                  + (f"  [{i['detail']}]" if i["detail"] and not i["ok"] else ""))
    else:
        for i in rep.failed():
            print(f"FAIL {i['case']} {i['run']} {i['prediction']} {i['check']}  [{i['detail']}]")
    print("\n" + "  ".join(f"{p}: {n[0]} ok, {n[1]} failed" for p, n in sorted(by.items())))
    if a.json:
        a.json.write_text(json.dumps(rep.items, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if rep.failed() else 0


if __name__ == "__main__":
    sys.exit(main())
