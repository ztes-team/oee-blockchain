"""X24. Purpose limitation and readiness for audit on the 170 pairs of Table 13.

Writes results.json and pairs.csv next to this file; with --check, computes everything again and
compares it with the stored files. Standard library only; imports nothing from the supplement.
See DESIGN.md for the definitions and the predictions.
"""
import argparse
import csv
import io
import json
import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SUPPLEMENT = ROOT / "checks" / "supplement-v1.25" / "dopune.csv"
LETTERS = "ACGH"                     # bit i of a set is LETTERS[i]
BIT = {x: 1 << i for i, x in enumerate(LETTERS)}
ALL_SETS = range(1 << len(LETTERS))
INF = float("inf")


def orders():
    """The strict partial orders on A, C, G, H, D that contain A < C and G < H."""
    names = LETTERS + "D"
    required = {("A", "C"), ("G", "H")}
    pairs = [p for p in combinations(names, 2) if p not in required]
    for digits in product((-1, 0, 1), repeat=len(pairs)):
        rel = set(required)
        for (u, v), dgt in zip(pairs, digits):
            if dgt == 1:
                rel.add((u, v))
            elif dgt == -1:
                rel.add((v, u))
        if all((a, d) in rel for a, b in rel for c, d in rel if b == c):
            yield rel


def cuts(rel):
    """The sets of events before D that the order allows."""
    out = []
    for j in ALL_SETS:
        ok = True
        for a, b in rel:
            if b == "D":
                ok = ok and bool(j & BIT[a])
            elif a == "D":
                ok = ok and not j & BIT[b]
            else:
                ok = ok and (not j & BIT[b] or bool(j & BIT[a]))
        if ok:
            out.append(j)
    return out


def goals(j):
    g = bin(j & (BIT["G"] | BIT["H"])).count("1")
    s = bin(j & (BIT["A"] | BIT["C"])).count("1")
    B = (g, s if g == 1 else None)
    Q = (g, g == 0 or (g == 1 and s >= 1))
    return Q, B


def proves(val, s, j, pool):
    return all(val[k] == val[j] for k in pool if k & s == j & s)


def size(s):
    return bin(s).count("1")


def encode(s, j):
    return " ".join(sorted(x + "D" if j & BIT[x] else "D" + x for x in LETTERS if s & BIT[x])) or "∅"


def compute():
    pairs, rows, checks = 0, [], Counter()
    for rel in orders():
        checks["orders"] += 1
        pool = cuts(rel)
        Q = {k: goals(k)[0] for k in pool}
        B = {k: goals(k)[1] for k in pool}
        name = " ".join(sorted(a + b for a, b in rel))
        for j in pool:
            pairs += 1
            same = [k for k in pool if Q[k] == Q[j]]
            d = min(size(t) for t in ALL_SETS if proves(B, t, j, same))
            q_proofs = [s for s in ALL_SETS if proves(Q, s, j, pool)]
            b_proofs = {s for s in ALL_SETS if proves(B, s, j, pool)}
            limited = [s for s in q_proofs if s not in b_proofs]
            if d == 0:
                checks["d0_pairs"] += 1
                checks["d0_with_purpose_limited_proof"] += int(bool(limited))
                continue
            a = min(map(size, q_proofs))
            b = min(map(size, b_proofs))
            shortest = [s for s in q_proofs if size(s) == a]

            def supplement(s):
                return min(size(t) for t in ALL_SETS if not t & s and (s | t) in b_proofs)

            r = {s: supplement(s) for s in shortest}
            discloses = {s: s in b_proofs for s in shortest}
            a0 = min(map(size, limited)) if limited else INF
            k_star = a + min(r.values())
            k0 = a0 + min(supplement(s) for s in limited if size(s) == a0) if limited else INF
            kinds = {discloses[s] for s in shortest}
            category = "all" if kinds == {True} else "none" if kinds == {False} else "some"
            checks["complement_violations"] += sum(r[s] != 1 - int(discloses[s]) for s in shortest)
            checks["c_rule_violations"] += sum(discloses[s] != bool(s & BIT["C"]) for s in shortest)
            jname = "".join(x for x in LETTERS if j & BIT[x])
            rows.append({
                "P": name, "J": jname, "a": a, "b": b, "d": d,
                "a0": "inf" if a0 == INF else a0,
                "K_star": k_star, "K0": "inf" if k0 == INF else k0,
                "cost_of_purpose_limitation": "inf" if k0 == INF else k0 - k_star,
                "category": category,
                "shortest_Q": "/".join(sorted(encode(s, j) + ("=B" if discloses[s] else "") for s in shortest)),
                "least_purpose_limited_Q": "/".join(sorted(encode(s, j) for s in limited if size(s) == a0)) or "—",
                "Qmin": "/".join(sorted(encode(s, j) for s in shortest)),
            })
    rows.sort(key=lambda x: (x["P"], x["J"]))
    return pairs, rows, checks


def summarise(pairs, rows, checks):
    cat = Counter(r["category"] for r in rows)
    by_cut = Counter((r["J"], r["category"]) for r in rows)
    gap = Counter((r["category"], r["a0"] if r["a0"] == "inf" else r["a0"] - r["a"]) for r in rows)
    cost = Counter((r["category"], r["cost_of_purpose_limitation"]) for r in rows)
    return {
        "orders": checks["orders"],
        "pairs": pairs,
        "pairs_d1": len(rows),
        "categories": dict(sorted(cat.items())),
        "categories_by_cut": {f"{j} {c}": n for (j, c), n in sorted(by_cut.items())},
        "a0_minus_a": {f"{c} {g}": n for (c, g), n in sorted(gap.items(), key=str)},
        "cost_of_purpose_limitation": {f"{c} {k}": n for (c, k), n in sorted(cost.items(), key=str)},
        "complement_violations": checks["complement_violations"],
        "C_rule_violations": checks["c_rule_violations"],
        "pairs_d0": checks["d0_pairs"],
        "pairs_d0_with_purpose_limited_proof": checks["d0_with_purpose_limited_proof"],
    }


def predictions(s, rows):
    cats = s["categories"]
    byc = s["categories_by_cut"]
    p = {}
    p["P1"] = (s["orders"] == 355 and s["pairs"] == 997 and s["pairs_d1"] == 170 and cats == {"all": 6, "none": 104, "some": 60}
               and byc.get("AG none") == 68 and byc.get("AG some") == 17 and byc.get("AG all", 0) == 0
               and byc.get("ACG none") == 36 and byc.get("ACG some") == 43 and byc.get("ACG all") == 6)
    p["P2"] = s["complement_violations"] == 0 and s["C_rule_violations"] == 0
    p["P3"] = all((r["a0"] == r["a"]) if r["category"] in ("none", "some") else (r["a0"] == r["a"] + 1)
                  for r in rows)
    want = {"none": 0, "some": 1, "all": 2}
    p["P4"] = all(r["cost_of_purpose_limitation"] == want[r["category"]] for r in rows)
    p["P5"] = s["pairs_d0"] == 827 and s["pairs_d0_with_purpose_limited_proof"] == 0
    return p


def supplement_agrees(rows):
    """The shortest proofs of Q and the categories agree with dopune.csv of the supplement, row by row."""
    with open(SUPPLEMENT, encoding="utf-8-sig", newline="") as f:
        theirs = {(r["P"], r["J"]): (r["Qmin"], r["category"]) for r in csv.DictReader(f)}
    ours = {(r["P"], r["J"]): (r["Qmin"], r["category"]) for r in rows}
    return ours == theirs


def render(pairs, rows, checks):
    summary = summarise(pairs, rows, checks)
    summary["predictions"] = predictions(summary, rows)
    summary["agrees_with_supplement_dopune_csv"] = supplement_agrees(rows)
    out = io.StringIO()
    fields = ["P", "J", "a", "b", "d", "a0", "K_star", "K0", "cost_of_purpose_limitation", "category",
              "shortest_Q", "least_purpose_limited_Q"]
    w = csv.DictWriter(out, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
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
                and table == (HERE / "pairs.csv").read_text(encoding="utf-8"))
        print("results agree" if same else "results DIFFER")
        return 0 if same else 1
    (HERE / "results.json").write_text(res, encoding="utf-8")
    (HERE / "pairs.csv").write_text(table, encoding="utf-8")
    print(json.dumps({k: summary[k] for k in ("categories", "a0_minus_a", "cost_of_purpose_limitation",
                                               "predictions", "agrees_with_supplement_dopune_csv")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
