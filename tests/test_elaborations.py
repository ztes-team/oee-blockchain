"""The elaborations of the article and its companion (elaborations/*.md): every marked table equals, cell by cell, the numbers
computed here from the stored results of the finite checks; the numbers quoted in the text are found there
too; the figures show the stored numbers; and the index lists every page."""
import csv
import json
import re
import subprocess
import sys
from collections import Counter, defaultdict

import pytest

from conftest import ROOT

PAGES = ROOT / "elaborations"
SUPPLEMENT = ROOT / "checks" / "supplement-v1.25"
REVIEW = ROOT / "checks" / "review-v1.25" / "test"


def load(name):
    return json.loads((SUPPLEMENT / f"{name}.json").read_text(encoding="utf-8"))


def rows(name, base=SUPPLEMENT):
    with open(base / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def n(x):
    return f"{int(x):,}"


def tables(page):
    """name -> rows of the marked tables of a page, without the header."""
    text = (PAGES / page).read_text(encoding="utf-8")
    out = {}
    for name, block in re.findall(r"<!-- table: ([\w-]+) -->\n((?:\|.*\n)+)", text):
        lines = [[c.strip() for c in line.strip().strip("|").split("|")] for line in block.splitlines()]
        out[name] = lines[2:]
    return out


ACCEPT = {"da": "accepted", "ne": "rejected"}


def act(s):
    """The labels of the article for those of the payment data: the revocation B is Ā."""
    return s.replace("B", "Ā")


def add_total(table, label="Total"):
    sums = [sum(int(r[i].replace(",", "")) for r in table) for i in range(1, len(table[0]))]
    return table + [[label] + [n(s) for s in sums]]


# ---------------------------------------------------------------- the expected tables
def payment():
    s = load("results")["summary"]
    label = {"both": "Are d2 and consent both in force at D?",
             "admit": "Is the instruction for 30 accepted under the governing rule?"}
    answers = [[label[k]] + [n(s["labels"][k][c]) for c in ("all", "none", "mixed")] for k in ("both", "admit")]
    names = (("cut", "the cut"), ("basis", "the basis B"), ("version", "the version of the rule"), ("admit", "the verdict F"),
             ("both", "d2 and consent in force"))
    return {"answers": answers, "varies": [[t, n(s["swaps"][k])] for k, t in names]}


def outcome():
    p = load("criteria-results")["payments"]
    h = p["histograms"]
    costs = [[str(k)] + [n(h[g].get(str(k), 0)) for g in ("F", "g", "Q", "B")] for k in range(5)]
    keys = ("n", "B_gt_F", "B_gt_g", "B_gt_Q", "F_zero_B_positive")
    groups = [[t] + [n(p["groups"][g][k]) for k in keys]
              for g, t in (("accepted", "Accepted"), ("refused", "Rejected"), ("total", "Total"))]
    control = [[act(r["presek"]) or "∅", r["verzija"], ACCEPT[r["ishod"]], r["minimum_F"], act(r["direktne_potvrde"]),
                r["minimum_B"], act(r["optimalni_skupovi_B"]).replace(" | ", ", ")] for r in rows("kontrolni_tok.csv")]
    return {"costs": costs, "by-verdict": groups, "control-stream": control}


def knowledge():
    r = load("results")["summary"]
    adm = [[str(k), n(r["accepted_unfiltered"].get(str(k), 0)), n(r["accepted_filtered"].get(str(k), 0))] for k in range(5)]
    w = r["witness_checks"]
    names = ("H2 holds, hence also H2′(V)", "H2 fails, H2′(V) holds", "H2′(V) fails, the cost by covering is still right",
             "Covering overestimates the cost")
    pick = (lambda c: c["complete"], lambda c: c["exact"] - c["complete"], lambda c: c["equal_price_only"], lambda c: c["over"])
    weak = add_total([[t, n(f(w["given"])), n(f(w["common"]))] for t, f in zip(names, pick)])
    both = {c: sum(" " in x[c] for x in rows("vreme.csv")) for c in ("odgovor_tacan", "odgovori_par", "odgovori_sve", "odgovor_predikat")}
    time = [["the exact time t", n(both["odgovor_tacan"])],
            ["the pair {98, 99}, {100, 101} or {102, 103}", n(both["odgovori_par"])],
            ["no time at all", n(both["odgovori_sve"])], ["only whether t ≤ 100", n(both["odgovor_predikat"])]]
    return {"admission": adm, "weaker-condition": weak, "time": time}


def renewal():
    v = load("evidence-results")["renewal"]
    names = {"obnova": "Renewal", "opoziv": "Revocation", "potvrda": "Revocation, admission confirmed", "jednake_cene": "Equal costs"}
    label = {"a": "A", "b": "Ā", "c": "A′", "e": "Ā", "D": "D"}
    variants = [[t, " ".join(label[x] for x in o), "accepted" if f else "rejected", str(q), str(b),
                 "; ".join(" ".join(label[x] for x in s) for s in proofs)]
                for k, t in names.items() for o, f, q, b, proofs in v[k]]
    b = load("bounds-results")["table13"]
    sup = [["A, before the renewal", n(b["none_AG"]), n(b["some_AG"]), "0", n(b["none_AG"] + b["some_AG"])],
           ["A′, after the renewal", n(b["none_ACG"]), n(b["some_ACG"]), n(b["all_ACG"]), n(b["none_ACG"] + b["some_ACG"] + b["all_ACG"])]]
    return {"variants": variants, "supplement": add_total(sup)}


def rule():
    counts = defaultdict(Counter)
    for r in rows("zamene.csv"):
        key = "same" if r["isti_dovoljni"] == "1" else "costs" if r["isti_minimumi"] == "1" else "differ"
        assert r["uslov_zamene"] == r["isti_dovoljni"] == r["paritet"]
        counts[r["F_d2"].replace(",", "")][key] += 1
    groups = (("010", "101"), ("001", "011", "100", "110"), ("000", "111"))
    rules = [[", ".join(g)] + [n(sum(sum(counts[f].values()) for f in g))]
             + [n(sum(counts[f][k] for f in g)) for k in ("same", "costs", "differ")] for g in groups]
    m, passed, mono = Counter(), Counter(), defaultdict(Counter)
    for r in rows("politike.csv"):
        k, f, ok = int(r["broj_dostiznih_duzina"]), r["F_d2"].replace(",", ""), int(r["isti_dovoljni"])
        m[k] += 1
        passed[k] += ok
        if f in ("000", "001", "011", "111"):
            mono[k]["pairs"] += 1
            mono[k]["pass"] += ok
    orders = {k: m[k] // 8 for k in m}
    lengths = [[str(k), n(orders[k]), n(passed[k] // orders[k]), n(passed[k])] for k in range(4)]
    lengths.append(["Total", n(sum(orders.values())), "", n(sum(passed.values()))])
    return {"rules": add_total(rules), "lengths": lengths,
            "monotone": add_total([[str(k), n(mono[k]["pairs"]), n(mono[k]["pass"])] for k in range(4)])}


def histogram(cell):
    return [pair.split(":") for pair in cell.split()]


def two_steps():
    c = rows("konstrukcije.csv")
    chains = [[r["b"], n(r["ideals"]), n(r["nQ"]), r["K_min"], r["K_max"]] for r in c if r["case"] == "chains"][:5]
    a1 = [[r["a"], r["n"], n(r["ideals"]), r["a"], r["b"], r["r_min"], r["K_min"]] for r in c if r["case"] == "eq6"]
    local = load("sharpness-results")["local"]["by_b"]
    freq = [[b] + [n(local[b][k]) for k in ("positive_B", "attains_best_bound", "attains_arbitrary_bound", "miss_b")] for b in "123"]
    changed = [[r["a"], r["change"].replace("-", "–").replace(",", ", "), n(r["ideals"]), r["r_min"], r["K_min"]]
               for r in c if r["case"] == "changed" and r["a"] in "23"]
    six = sorted((r for r in rows("nove_provere/parovi_granica.csv") if (r["a"], r["b"], r["d"]) == ("3", "5", "4")),
                 key=lambda r: (r["L"], r["U"]))
    six = [[r["L"], r["U"], r["nQ"], r["K_min"], r["K_max"], ", ".join(f"{k}: {v}" for k, v in histogram(r["histogram"]))] for r in six]
    four = {(r["a"], r["b"], r["d"]): r for r in rows("trojke.csv")}
    four = [[f"({', '.join(k)})", n(four[k]["ideals"]), four[k]["nQ"], four[k]["K_min"], four[k]["K_max"]]
            for k in (("2", "4", "2"), ("2", "4", "3"), ("2", "4", "4"), ("4", "4", "4"))]
    adm = {(r["mode"], r["b"]): r for r in rows("prihvaceni.csv")}
    adm = [[str(b), adm["arbitrary", str(b)]["a"], adm["arbitrary", str(b)]["K_max"], adm["best", str(b)]["a"],
            adm["best", str(b)]["K_min"]] for b in range(1, 9)]
    gov = {(r["G_allowed"], r["d"]): r for r in rows("nove_provere/upravljanje.csv")}
    gov = [[str(b)] + [gov[g, str(b)][k] for g in "01" for k in ("nQ", "K_min", "K_max")] for b in range(1, 7)]
    return {"chains": chains, "a1": a1, "local": freq, "added-relations": changed, "six-pairs": six, "four-orders": four,
            "admitted": adm, "governing-comparison": gov}


def sets():
    b = [[r[k] for k in ("b", "triples", "endpoints", "sets", "gaps", "choices")] for r in rows("skupovi/brojevi.csv")]
    un = [[r["b"], n(r["before"]), n(r["accepted"]), r["K_min"], r["G_K_min"]] for r in rows("skupovi/monotono_primer.csv")]
    assert all(r["K_min"] == r["K_max"] and r["G_K_min"] == r["G_K_max"] for r in rows("skupovi/monotono_primer.csv"))
    chains = [[r["U"], ", ".join(v for _, v in histogram(r["histogram"])), r["nQ"]] for r in rows("skupovi/lanci.csv")]
    return {"sets": add_total(b), "unavoidable": un, "chains": chains}


def executed():
    six = {r["cut"]: r for r in rows("ztes_podaci/payment_6.csv")}
    place = (("D < z₃", "F1 F2 {}R1 R2 T"), ("z₃ < D < p₃", "F1 F2 {}R1 R2 R3 T"), ("p₃ < D", "F1 F2 F3 {}R1 R2 R3 T"))
    order, sub = ("O", "R3", "F3"), {"O": "O", "R3": "z₃", "F3": "p₃"}
    cuts = []
    for t, pattern in place:
        yes, no = six[pattern.format("O ")], six[pattern.format("")]
        assert all(yes[k] == no[k] for k in ("Q_evidence", "B_evidence", "a", "b", "d", "r", "K")) and yes["Q_evidence"] == "O"
        cuts.append([t, yes["orders"], no["orders"], ", ".join(sub[e] for e in order if e in yes["B_evidence"].split()),
                     yes["b"], yes["d"], yes["K"]])
    seen = {(r["cut"], r["view"]): f"({r['a']}, {r['b']})" for r in rows("nove_provere/payment_views.csv")}
    views = [[t] + [seen[pattern.format("O "), v] for v in ("base", "length", "rank", "both")] for t, pattern in place]
    fam = defaultdict(Counter)
    names = defaultdict(set)
    for r in rows("porodice/sve_potporodice.csv"):
        k = len(r["family"].split())
        names[k].add(r["family"])
        fam[k]["none" if r["K_max"] == r["b"] else "every" if r["K_min"] != r["b"] else "some"] += 1
    subs = [[str(k), str(len(names[k])), str(sum(fam[k].values()))] + [str(fam[k][c]) for c in ("none", "some", "every")]
            for k in range(1, 7)]
    pos = defaultdict(Counter)
    for r in rows("T10_counts.csv", REVIEW):
        for k in ("pairs", "avoidable", "unavoidable"):
            pos[int(r["positions"])][k] += int(r[k])
    pos = [[str(k), n(c["pairs"]), n(c["avoidable"] + c["unavoidable"]), n(c["unavoidable"])] for k, c in sorted(pos.items())]
    return {"six-cuts": cuts, "views": views, "subfamilies": add_total(subs), "positions": pos}


EXPECTED = {"01-payment-model.md": payment, "02-outcome-and-history.md": outcome, "03-additional-knowledge.md": knowledge,
            "04-renewal-of-consent.md": renewal, "05-change-of-rule.md": rule, "07-two-step-cost.md": two_steps,
            "08-sets-of-costs.md": sets, "09-executed-on-ztes.md": executed}


@pytest.mark.parametrize("page", sorted(EXPECTED))
def test_the_tables_equal_the_stored_results(page):
    found, expected = tables(page), EXPECTED[page]()
    assert set(found) == set(expected)
    for name in expected:
        assert found[name] == expected[name], f"{page}: {name}"


# ---------------------------------------------------------------- numbers quoted in the text
def quoted():
    a, c, e, x, b = (load(f"{k}-results") for k in ("audit", "criteria", "evidence", "extensions", "bounds"))
    s = load("results")["summary"]
    out = {
        "01-payment-model.md": [s["orders"], s["partial_orders"], s["poset_cut_pairs"], s["subsets_tested"], 3 ** 8,
                                s["accept_all_multiple_versions"]],
        "02-outcome-and-history.md": [s["more_for_basis"], c["payments"]["groups"]["total"]["B_gt_g"], s["subsets_tested"],
                                      s["with_markers"]["extensions"], s["with_markers"]["cuts"], s["with_markers"]["subsets"]],
        "03-additional-knowledge.md": [s["saved_when_known"], c["payments"]["groups"]["accepted"]["choices"], s["time"]["comparisons"],
                                       a["time"]["underdetermined"], a["common"]["exact"], a["witness"]["accepted"], a["witness"]["ordered"]],
        "04-renewal-of-consent.md": [e["mixed"]["counts"]["known_Q_g_unknown_initially"], e["mixed"]["counts"]["order_diff"],
                                     b["table13"]["orders_with_choice"], x["table13"]["counts"]["unique"]],
        "05-change-of-rule.md": [c["payments"]["policy_order_pairs"], e["ledger"]["policies"]["equal_sets"]],
        "06-least-proof-and-criteria.md": [
            a["count"]["posets"], a["count"]["poset_cut_pairs"], a["count"]["poset_cut_target_triples"], a["count"]["tests_3a_S"],
            a["count"]["unreachable_targets_with_Z"], a["count"]["multiple_minimum_sets_with_Z"], a["filtered"]["exact"],
            a["filtered"]["checks"], a["filtered"]["posets"], c["payments"]["policy_cut_subset_triples"], c["boolean_controls"]["maps"],
            c["boolean_controls"]["subset_tests"], c["boolean_controls"]["uniform_equal"], e["switching"]["P_R"],
            e["switching"]["partitions"], e["switching"]["multiclass"], e["switching"]["T1_true"], e["switching"]["boolean_maps"],
            e["switching"]["T2_true"], e["filtered"]["partitions"], e["filtered"]["Y_pass"], e["filtered"]["maps"],
            e["three_fixed"]["truth_tables"], e["three_fixed"]["bipartite"], e["three_fixed"]["nonbipartite"],
            x["monotonicity"]["functions"], x["monotonicity"]["equal"], b["posledica2"]["monotone_rules"], b["posledica2"]["monotone_equal"],
            x["local_and_cost"]["instances"], x["local_and_cost"]["same_families"], x["local_and_cost"]["both_empty"],
            x["local_and_cost"]["same_and_attainable"], x["local_and_cost"]["excluded_infinite"], x["local_and_cost"]["finite"],
            x["local_and_cost"]["shortest_Q_checked"], x["local_and_cost"]["different_supplements"], x["local_and_cost"]["best_more_than_delta"],
            x["nested"]["actual_cases"], x["nested"]["has_nonextendable_optimum"], x["weak_direct"]["cases"], x["weak_direct"]["H2prime"],
            x["weak_direct"]["proper_H2prime"], x["weak_direct"]["functions"], b["proper_H2prime"]["tested"],
            b["proper_H2prime"]["proper_weak_cases"], b["proper_H2prime"]["Q_functions_by_case"], x["auxiliary_example"]["cuts"]],
        "07-two-step-cost.md": [b["lema4_tvr6"]["positive_B"], b["lema4_tvr6"]["shortest"], len(rows("nove_provere/parovi_granica.csv")),
                                len(rows("skupovi/petorke.csv")), len(rows("trojke.csv"))],
        "08-sets-of-costs.md": [sum(int(r["direct_tests"]) for r in rows("skupovi/pomocni.csv")), len(rows("T7.csv", REVIEW)),
                                sum(int(r["before"]) for r in rows("T7.csv", REVIEW)), len(rows("T7_ideals.csv", REVIEW)),
                                sum(int(r["ideals"]) for r in rows("T7_ideals.csv", REVIEW)),
                                sum(int(r["masks"]) for r in rows("T7_ideals.csv", REVIEW)), len(rows("skupovi/praznina.csv")),
                                sum(int(r["tests"]) for r in rows("skupovi/neposredni.csv"))],
        "09-executed-on-ztes.md": [len(rows("ztes_podaci/payment_168.csv")), len(rows("nove_provere/payment_guarded_136.csv")),
                                   len(rows("nove_provere/snapshot_positions.csv")), len(rows("porodice/vracanje.csv"))],
    }
    return [(page, n(v)) for page, values in out.items() for v in values]


@pytest.mark.parametrize("page,number", quoted())
def test_the_quoted_number_is_in_the_text(page, number):
    text = (PAGES / page).read_text(encoding="utf-8")
    assert re.search(rf"(?<![\d,]){number}(?![\d]|,\d)", text), f"{number} is not in {page}"


def test_the_witnesses_change_only_the_rule():
    w = rows("svedoci.csv")
    assert len(w) == 15 and {(r["prva_verzija"], r["druga_verzija"], r["ishod_u_oba_reda"]) for r in w} == {("d1", "d2", "prihvatanje")}
    assert all(r["prvi_red"].replace("DG", "GD") == r["drugi_red"] for r in w)


def test_two_shortest_first_proofs_and_the_undisclosed_act():
    t = {(r["P"], r["J"]): r for r in rows("dopune.csv")}
    assert t["AC GH", "ACG"]["Q_costs"].count("=") == 2 and t["AC GH", "ACG"]["r_min"] == "0" and t["AC GH", "ACG"]["r_max"] == "1"
    assert sum(r["category"] == "all" for r in t.values()) == 6


# ---------------------------------------------------------------- figures and index
def test_the_figures_show_the_stored_numbers():
    r = subprocess.run([sys.executable, "-B", str(PAGES / "figures" / "figures.py"), "--data"], capture_output=True, text=True,
                       encoding="utf-8")
    assert r.returncode == 0, r.stderr
    d = json.loads(r.stdout)
    assert d["figure 2"] == {"M": ["A", "G"], "N": ["H", "Ā"], "direct": [4, ["AGHĀ"]], "all": [2, ["XY"]]}
    direct, every, gaps = d["figure 3"]
    assert list(direct.values()) == [1, 5, 10, 10, 5, 1] and set(every.values()) == {1} and len(every) == 6
    assert gaps == {"5": 1, "7": 1, "10": 1}
    cycles = d["figure 4"]
    assert cycles["data events"] == 21 and cycles["excesses"] == [0, 2, 5]
    assert {k: v["excess"] for k, v in cycles["pairs"].items()} == {"YY": 0, "XY": 2, "YX": 3, "XX": 5}
    assert [k for k, v in cycles["pairs"].items() if v["e forced by"] == [0, 0]] == ["YX"]


def test_the_index_lists_every_page_and_the_paper_can_find_it():
    index = (PAGES / "README.md").read_text(encoding="utf-8")
    listed = re.findall(r"^\| (\d+) \| \[[^\]]+\]\(([^)]+)\)", index, re.M)
    assert [int(k) for k, _ in listed] == list(range(1, 19))
    assert {p.name for p in PAGES.glob("[0-9]*.md")} == {p for _, p in listed if "/" not in p}
    for number, page in listed:
        if "/" not in page:
            assert (PAGES / page).read_text(encoding="utf-8").startswith(f"# Elaboration {number}. ")
