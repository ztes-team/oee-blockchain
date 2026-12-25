"""X25. What a verifier receives from a Fabric ledger, on the two recordings of study X23.

Writes results.json and runs.csv next to this file; with --check, computes everything again and
compares it with the stored files. Standard library only; uses the decoding, extract and proofs of the
independent verifier fabric/verify.py. See DESIGN.md for the definitions and the predictions.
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


def header_bytes(raw):
    b = V.decode_block(raw)
    n = b["number"].to_bytes(max(1, (b["number"].bit_length() + 8) // 8), "big")
    return len(V.der(0x30, V.der(0x02, n) + V.der(0x04, b["previous"]) + V.der(0x04, b["data_hash"])))


def closure(rel, items):
    lt = set(rel)
    changed = True
    while changed:
        changed = False
        for a, b in list(lt):
            for c, d in list(lt):
                if b == c and (a, d) not in lt:
                    lt.add((a, d))
                    changed = True
    return {frozenset(p) for p in lt if p[0] in items and p[1] in items}


def expected_sizes(case, name):
    ex = case["runs"][name]["expect"]["extract"]
    a = ex.get("Q_cost")
    b = ex.get("B_cost")
    if a is None and "Q_proofs" in ex:
        a = len(ex["Q_proofs"][0].split())
    if b is None and "B_proofs" in ex:
        b = len(ex["B_proofs"][0].split())
    return a, b


def measure(tag, case, name):
    run = V.Run(case, name, FABRIC / "ledgers" / tag / case["case"] / name)
    e = V.extract(run)
    pr = V.proofs(e)
    raws = run.raws
    blocks = [V.decode_block(r) for r in raws]
    config = [i for i, b in enumerate(blocks)
              if all(V.decode_tx(env, b["number"], k, 0)["type"] != V.ENDORSER_TRANSACTION
                     for k, env in enumerate(b["data"]))]
    window, judged, cut = e["window"], e["judged"], e["cut"]
    pos = {x: run.tx[x]["pos"] for x in window}
    envelope = {x: len(blocks[p[0]]["data"][p[1]]) for x, p in pos.items()}
    ex = case["extract"]
    rel = [tuple(p) for p in ex["known"]]
    for stream in ex["streams"].values():
        rel += list(zip(stream, stream[1:]))
    items = set(window)
    pairs_all = len(items) * (len(items) - 1) // 2
    known = closure(rel, items)

    def cost(s):
        needed = sorted({pos[x][0] for x in set(s) | {judged}})
        between = [i for i in range(needed[0], needed[-1] + 1) if i not in needed]
        return (sum(len(raws[i]) for i in needed) + sum(header_bytes(raws[i]) for i in between),
                needed, between)

    def fixed_after(s):
        extra = [(x, judged) if x in cut else (judged, x) for x in s]
        return closure(rel + extra, items)

    rows = []
    stream_events = {}
    for st, _prefix in e["B"][cut][1]:
        stream_events[st] = set(ex["streams"][st])
    for goal, shortest in (("Q", pr["qmin"]), ("B", pr["bmin"])):
        best = min(shortest, key=lambda s: (cost(s)[0], sorted(s)))
        nbytes, needed, between = cost(best)
        fixed = fixed_after(best)
        open_after_every_shortest = min(pairs_all - len(fixed_after(s)) for s in shortest)
        named = (set().union(*stream_events.values()) if stream_events else set()) - {judged}
        d_fixed_with_named = all(frozenset((x, judged)) in fixed for x in named)
        row = {
            "recording": tag, "case": case["case"], "run": name, "goal": goal,
            "size": len(best), "proof": V.signed(best, cut),
            "window_transactions": len(window), "positions_disclosed": len(best) + 1,
            "pairs": pairs_all, "pairs_known": len(known), "pairs_fixed_after_proof": len(fixed),
            "pairs_open_after_proof": pairs_all - len(fixed),
            "pairs_open_after_every_shortest": open_after_every_shortest,
            "D_fixed_with_every_event_of_B_streams": d_fixed_with_named,
            "blocks_needed": len(needed), "headers_between": len(between),
            "blocks_ledger": len(raws), "blocks_config": len(config),
            "bytes_proof": nbytes, "bytes_window_envelopes": sum(envelope.values()),
            "bytes_ledger": sum(len(r) for r in raws),
            "bytes_ledger_without_config": sum(len(r) for i, r in enumerate(raws) if i not in config),
            "proves_B": pr["sufficient_B"](best),
            "shortest_Q_not_proving_B_exists": (any(not pr["sufficient_B"](s) for s in pr["qmin"])
                                                if goal == "Q" else None),
        }
        rows.append(row)
    exp_a, exp_b = expected_sizes(case, name)
    return rows, (pr["a"], pr["b"], exp_a, exp_b)


def compute():
    rows, sizes = [], []
    tags = sorted(p.name for p in (FABRIC / "ledgers").iterdir() if p.is_dir())
    for tag in tags:
        for c in CASES:
            case = json.loads((FABRIC / "cases" / f"{c}.json").read_text(encoding="utf-8"))
            for name in case["runs"]:
                r, s = measure(tag, case, name)
                rows += r
                sizes.append((tag, c, name) + s)
    return tags, rows, sizes


def summarise(tags, rows, sizes):
    def share(goal, key, base):
        vals = [r[key] / r[base] for r in rows if r["goal"] == goal]
        return {"min": round(min(vals), 4), "max": round(max(vals), 4)}

    s = {
        "recordings": tags,
        "runs": len(sizes),
        "share_of_ledger_bytes": {g: share(g, "bytes_proof", "bytes_ledger") for g in ("Q", "B")},
        "share_of_ledger_bytes_without_config": {g: share(g, "bytes_proof", "bytes_ledger_without_config")
                                                 for g in ("Q", "B")},
        "share_of_blocks": {g: share(g, "blocks_needed", "blocks_ledger") for g in ("Q", "B")},
        "share_of_window_positions": {g: share(g, "positions_disclosed", "window_transactions") for g in ("Q", "B")},
        "share_of_pairs_fixed": {g: share(g, "pairs_fixed_after_proof", "pairs") for g in ("Q", "B")},
        "Q_proof_chosen_proves_B": sum(1 for r in rows if r["goal"] == "Q" and r["proves_B"]),
        "runs_with_a_shortest_Q_proof_not_proving_B": sum(1 for r in rows if r["goal"] == "Q"
                                                           and r["shortest_Q_not_proving_B_exists"]),
    }
    s["predictions"] = {
        "M1": all(a == ea and b == eb and a <= b for _, _, _, a, b, ea, eb in sizes),
        "M2": all(r["blocks_needed"] < r["blocks_ledger"] for r in rows),
        "M3": (all(r["D_fixed_with_every_event_of_B_streams"] for r in rows if r["goal"] == "B")
               and all(r["pairs_open_after_every_shortest"] >= 1 for r in rows
                       if r["goal"] == "B" and r["case"] == "C4")),
    }
    return s


def render(tags, rows, sizes):
    summary = summarise(tags, rows, sizes)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return json.dumps(summary, indent=2, ensure_ascii=False) + "\n", out.getvalue(), summary


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--check", action="store_true", help="compare with the stored results")
    args = ap.parse_args(argv)
    res, table, summary = render(*compute())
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
