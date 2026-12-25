"""X28. What the block of the decision itself discloses, on the two Fabric recordings of study X23.

Every disclosed block shows the position of its transaction and the keys it read with their versions.
The program enumerates the possible orders of the window, keeps those that agree with the disclosed
blocks, and finds the least number of blocks, besides the block of the decision, that determine the
outcome Q and the history B. What a block shows is taken in three steps: only the side of D on which the
event lies (the comparison of the model), the block numbers, and the block numbers with the read sets.
The first step must give the costs of the model.

Writes results.json and runs.csv next to this file; with --check, computes everything again and
compares it with the stored files. Standard library only. See DESIGN.md.
"""
import argparse
import csv
import importlib.util
import io
import json
import sys
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FABRIC = ROOT / "fabric"
spec = importlib.util.spec_from_file_location("x23_verify", FABRIC / "verify.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
CASES = ("C2", "C3", "C4")


def orders(events, rel):
    """All orders of the events that keep the relation."""
    before = {x: {a for a, b in rel if b == x} for x in events}

    def grow(prefix, left):
        if not left:
            yield tuple(prefix)
            return
        done = set(prefix)
        for x in left:
            if before[x] <= done:
                yield from grow(prefix + [x], [y for y in left if y != x])
    yield from grow([], list(events))


def fits(order, fixed, room=True):
    """Can increasing positions be given to the order, with the given ones fixed? Other transactions
    may stand between two window events, so only the numbers of events between fixed ones matter: with
    room, the block numbers must leave place for them. Two consecutive blocks leave none."""
    last_i, last_p = -1, -1
    for i, x in enumerate(order):
        if x in fixed:
            if fixed[x] - last_p < (i - last_i if room else 1):
                return False
            last_i, last_p = i, fixed[x]
    return True


class Model:
    """One run: the extract, the disclosed facts of each block and the possible orders."""

    def __init__(self, case, name, directory):
        run = V.Run(case, name, directory)
        ex = case["extract"]
        self.run, self.window, self.judged = run, ex["window"], ex["judged"]
        cc = run.cc
        for b in run.raws:
            n = len(V.decode_block(b)["data"])
            assert n == 1, "one transaction in each block"
        self.pos = {x: run.tx[x]["pos"][0] for x in self.window}
        self.first = min(self.pos.values())
        rel = [tuple(p) for p in ex["known"]]
        for stream in ex["streams"].values():
            rel += list(zip(stream, stream[1:]))
        self.orders = list(orders(self.window, rel))
        self.writes = {x: run.tx[x]["ns"].get(cc, {}).get("writes", {}) for x in self.window}
        self.rw = {x: run.tx[x]["ns"].get(cc, {"reads": {}, "ranges": []}) for x in self.window}
        e = V.extract(run)
        assert not e["problems"], e["problems"]
        self.Q, self.B = e["Q"], e["B"]
        self.model = V.proofs(e)
        self.pre = {k: v for k, (v, _) in run.ledger.before[run.tx[min(self.window, key=self.pos.get)]["pos"]]
                    .get(cc, {}).items()}
        self.recorded = V.recorded_outcome(run.tx[self.judged], cc)
        fn = run.tx[self.judged]["args"]
        self.rule = lambda st: self._evaluate(V.RULES[(cc, fn[0])], fn[1:], st)
        self.true = tuple(sorted(self.window, key=self.pos.get))
        assert self.true in self.orders

    @staticmethod
    def _evaluate(rule, args, st):
        v = V.View(st.get, lambda a, b: sorted((k, x) for k, x in st.items() if a <= k < b))
        _, outcome = rule(v, args)
        return outcome, frozenset(v.read), frozenset(v.read_ranges)

    def state(self, order, x):
        st, by = dict(self.pre), {}
        for y in order[:order.index(x)]:
            if y == self.judged:
                pass                      # what D wrote is part of the extract: its record
            for k, val in self.writes[y].items():
                if val is None:
                    st.pop(k, None)
                    by.pop(k, None)
                else:
                    st[k] = val
                    by[k] = y
        return st, by

    def agrees(self, order, blocks, step):
        """Does the order agree with what the disclosed blocks show? The steps: "sides", "numbers",
        "reads", and "reads without room", which leaves out that consecutive blocks have none between."""
        if step == "sides":
            d, true = order.index(self.judged), self.true.index(self.judged)
            return all((order.index(x) < d) == (self.true.index(x) < true) for x in blocks if x != self.judged)
        fixed = {x: self.pos[x] for x in blocks}
        if step.startswith("reads"):
            for x in blocks:
                st, by = self.state(order, x)
                seen = dict(self.rw[x]["reads"])
                for q in self.rw[x]["ranges"]:
                    present = {k for k in st if q["start"] <= k < q["end"]}
                    if present != {k for k, _ in q["reads"]}:
                        return False
                    seen.update(dict(q["reads"]))
                for k, ver in seen.items():
                    if (k in st) != (ver is not None):
                        return False
                    if ver is None:
                        continue
                    w = by.get(k)
                    if w is None:
                        if ver[0] >= self.first:
                            return False
                    elif fixed.setdefault(w, ver[0]) != ver[0]:
                        return False
            st, _ = self.state(order, self.judged)
            outcome, read, ranges = self.rule(st)
            rw = self.rw[self.judged]
            if (outcome != self.recorded or read != set(rw["reads"])
                    or ranges != {q["start"] for q in rw["ranges"]}):
                return False
        return fits(order, fixed, room=step != "reads without room")

    def cut(self, order):
        return frozenset(order[:order.index(self.judged)])

    def least(self, goal, step):
        """The least number of blocks besides the block of D that determine the goal, and all such sets."""
        value = self.Q if goal == "Q" else self.B
        others = [x for x in self.window if x != self.judged]
        for n in range(len(others) + 1):
            found = []
            for s in combinations(others, n):
                blocks = (self.judged,) + s
                left = {self.cut(o) for o in self.orders if self.agrees(o, blocks, step)}
                assert self.cut(self.true) in left
                if len({value[k] for k in left}) == 1:
                    found.append(frozenset(s))
            if found:
                return n, found
        raise AssertionError("the blocks of the whole window do not determine the goal")


def header_bytes(raw):
    b = V.decode_block(raw)
    n = b["number"].to_bytes(max(1, (b["number"].bit_length() + 8) // 8), "big")
    return len(V.der(0x30, V.der(0x02, n) + V.der(0x04, b["previous"]) + V.der(0x04, b["data_hash"])))


def measure(tag, case, name):
    m = Model(case, name, FABRIC / "ledgers" / tag / case["case"] / name)
    raws = m.run.raws
    config = [i for i, r in enumerate(raws)
              if all(t["type"] != V.ENDORSER_TRANSACTION for t in m.run.ledger.txs if t["block"] == i)]
    total = sum(map(len, raws))
    bare = sum(len(r) for i, r in enumerate(raws) if i not in config)

    def cost(s):
        needed = sorted({m.pos[x] for x in s} | {m.pos[m.judged]})
        between = [i for i in range(needed[0], needed[-1] + 1) if i not in needed]
        return sum(len(raws[i]) for i in needed) + sum(header_bytes(raws[i]) for i in between)

    out = []
    for goal in ("Q", "B"):
        n0, sets0 = m.least(goal, "sides")
        n1, _ = m.least(goal, "numbers")
        n2, sets2 = m.least(goal, "reads")
        n3, _ = m.least(goal, "reads without room")
        shortest = m.model["qmin" if goal == "Q" else "bmin"]
        old = min(cost(s) for s in shortest)
        best = min(sets2, key=lambda s: (cost(s), sorted(s)))
        out.append({
            "recording": tag, "case": case["case"], "run": name, "goal": goal,
            "model_cost": len(shortest[0]), "sides_only": n0,
            "sides_only_sets_agree": set(sets0) == set(shortest),
            "with_block_numbers": n1, "with_read_sets": n2, "with_read_sets_without_adjacency": n3,
            "least_sets": "; ".join(sorted(" ".join(sorted(s)) or "∅" for s in sets2)),
            "blocks": n2 + 1, "blocks_x25": len(shortest[0]) + 1,
            "bytes": cost(best), "bytes_x25": old, "blocks_ledger": len(raws), "bytes_ledger": total,
            "bytes_ledger_without_config": bare,
        })
    return out


def compute():
    rows = []
    for tag in sorted(p.name for p in (FABRIC / "ledgers").iterdir() if p.is_dir()):
        for c in CASES:
            case = json.loads((FABRIC / "cases" / f"{c}.json").read_text(encoding="utf-8"))
            for name in case["runs"]:
                rows += measure(tag, case, name)
    return rows


def summarise(rows):
    def pick(**kw):
        return [r for r in rows if all(r[k] == v for k, v in kw.items())]

    def share(goal, base):
        v = [r["bytes"] / r[base] for r in pick(goal=goal)]
        return {"min": round(min(v), 4), "max": round(max(v), 4)}

    s = {
        "runs": len(rows) // 2,
        "further_blocks": {c: {g: {k: sorted({r[k] for r in pick(case=c, goal=g)})
                                   for k in ("sides_only", "with_block_numbers", "with_read_sets")} for g in "QB"}
                           for c in CASES},
        "bytes": {g: [min(r["bytes"] for r in pick(goal=g)), max(r["bytes"] for r in pick(goal=g))] for g in "QB"},
        "share_of_ledger_bytes": {g: share(g, "bytes_ledger") for g in "QB"},
        "share_of_ledger_bytes_without_config": {g: share(g, "bytes_ledger_without_config") for g in "QB"},
        "runs_where_B_needs_fewer_blocks_than_in_X25": sum(r["blocks"] < r["blocks_x25"] for r in pick(goal="B")),
        "runs_where_Q_needs_fewer_blocks_than_in_X25": sum(r["blocks"] < r["blocks_x25"] for r in pick(goal="Q")),
    }
    want = {("C4", "Q"): 0, ("C4", "B"): 0, ("C2", "Q"): 0, ("C2", "B"): 1, ("C3", "Q"): 0, ("C3", "B"): 1}
    ok = {k: all(r["with_read_sets"] == v for r in pick(case=k[0], goal=k[1])) for k, v in want.items()}
    s["expected"] = {
        "V1": all(r["with_block_numbers"] == r["model_cost"] for r in rows),
        "V1 corrected": all(r["sides_only"] == r["model_cost"] and r["sides_only_sets_agree"] for r in rows),
        "V2": ok["C4", "Q"] and ok["C4", "B"],
        "V3": ok["C2", "Q"] and ok["C2", "B"],
        "V4": ok["C3", "Q"] and ok["C3", "B"],
        "V5": all(r["blocks"] <= r["blocks_x25"] for r in rows),
    }
    return s


def render(rows):
    summary = summarise(rows)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return json.dumps(summary, indent=2, ensure_ascii=False) + "\n", out.getvalue(), summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the stored results")
    args = ap.parse_args(argv)
    res, table, summary = render(compute())
    if args.check:
        same = (res == (HERE / "results.json").read_text(encoding="utf-8")
                and table == (HERE / "runs.csv").read_text(encoding="utf-8"))
        print("results agree" if same else "results DIFFER")
        return 0 if same else 1
    (HERE / "results.json").write_text(res, encoding="utf-8")
    (HERE / "runs.csv").write_text(table, encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
