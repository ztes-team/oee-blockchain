"""X31. Check the cut model against scheduled attempts, including the 84 negative controls.

Run with Python 3.10+ from the repository root. An optional argument gives the path
to runs.csv. This program enumerates abstract linear extensions, not ZTES executions.
It neither imports the study code nor assumes that every ordering ran on ZTES.
"""
from collections import Counter
import csv
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run with assertions enabled.")

EVENTS = "G r1 o H r2 g3 r3 n".split()
STREAM = (("G", "H"), ("g3", "r3"))
CHECKED = (("G", "r1"), ("o", "H"), ("H", "r2"))
J = frozenset("G r1 g3 r3 n".split())


def parse(text):
    return frozenset(text.split()) - {"∅"}


def extensions(events, pairs):
    """For every linear extension count each slot of D by its preceding set."""
    count = Counter()
    blocks = {x: {s for s, t in pairs if t == x} for x in events}

    def visit(chosen, prefixes):
        if len(chosen) == len(events):
            count.update(prefixes)
            return
        for x in events:
            if x not in chosen and blocks[x] <= chosen:
                cut = chosen | {x}
                visit(cut, prefixes + [cut])
    visit(frozenset(), [frozenset()])
    return count


def boundary(events, pairs, cut):
    """Maximal events before D and minimal events after D in an ideal."""
    return set(events) - {s if t in cut else t for s, t in pairs if s not in cut or t in cut}


def attempt(row, v, events, pairs, cuts):
    intended = parse(row['cut'])
    present, refused = set(), []
    for side in (True, False):
        for x in events:
            if (x in intended) == side:
                if all(s in present for s, t in pairs if t == x):
                    present.add(x)
                else:
                    refused.append(x)
        if side:
            actual = frozenset(present)
    version = 1 + len(actual & {"G", "H"})
    verdict = 'g3' in actual and (version != 3 or 'r2' in actual)
    required = actual if version > 1 or v == 'T' else actual & {'g3', 'r3'}
    assert row['replayed'] == 'True'
    assert row['refused'].split() == refused
    assert int(row['terms']) == version and str(verdict) == row['admitted']
    assert parse(row['required_before_D']) == required
    assert (intended in cuts) == (not refused) == (actual == intended)
    assert row['occurs'] == str(intended in cuts)
    if refused:
        assert v == "C" and all(not row[k] for k in ("a", "b", "d", "totals"))
    else:
        if version == 1 and v != 'T':
            # Only the governor and consent_3 are required. G must be excluded.
            audit = {"G"} | boundary({"g3", "r3"}, [("g3", "r3")], actual)
        else:
            audit = boundary(events, pairs, actual)
        assert int(row['b']) == len(audit)
    return refused


def main(filename):
    with Path(filename).open(encoding="utf-8-sig", newline="") as source:
        records = list(csv.DictReader(source))
    assert len(records) == 396
    rows, denied = {}, Counter()
    for v in "CNTS":
        events = [x for x in EVENTS if v != "S" or x != "r2"]
        pairs = [(s, t) for s, t in (STREAM if v == "N" else STREAM + CHECKED) if t in events]
        cuts = extensions(events, pairs)
        group = [r for r in records if r['variant'] == v]
        for row in group:
            denied.update(attempt(row, v, events, pairs, cuts))
        rows[v] = {parse(r["cut"]): r for r in group if r["occurs"] == "True"}
        assert set(rows[v]) == set(cuts)
        assert sum(cuts.values()) == {"C":10584, "N":90720, "T":10584, "S":4200}[v]
        assert sum(r['admitted']=="True" for r in rows[v].values()) == {"C":32, "N":80, "T":32, "S":24}[v]
        assert len(group) == len(set(parse(r["cut"]) for r in group))
        assert len(group) == {"C":144, "N":144, "T":60, "S":48}[v]
        print(v, "abstract orders incl. D", sum(cuts.values()), "cuts", len(cuts),
              "decisions admitted at realized cuts", sum(r['admitted']=="True" for r in rows[v].values()))
    assert denied == {"r1":24, "H":24, "r2":72}
    print("Refused surrounding proposals in C", sum(denied.values()), "across 84 attempts")
    c, n = rows["C"], rows["N"]
    assert set(c) <= set(n)
    for j, row in c.items():
        assert all(row[k] == n[j][k] for k in ("terms", "admitted", "required_before_D"))
        # At the governing boundary one sign can witness other positions.
        if "G" not in j:
            saving = 0
        elif "H" not in j:
            saving = 1 + ("r1" in j) + ("o" not in j)
        else:
            saving = 1 + ("r2" in j)
        assert int(n[j]["b"]) - int(row["b"]) == saving
    print("C and N agree in terms, verdict and required event labels on all 60 common cuts.")
    # These are counts of cuts, not frequencies under a scheduling distribution.
    for phase in [1, 2, 3]:
        subset = [j for j in c if int(c[j]["terms"]) == phase]
        saved = Counter(int(n[j]["b"])-int(c[j]["b"]) for j in subset)
        assert saved == {1:{0:12}, 2:{1:6,2:12,3:6}, 3:{1:12,2:12}}[phase]
        print("Terms", phase, "matched cuts", len(subset), "audit savings", sorted(saved.items()))
    assert J in c and J in rows["S"]
    print("PASS. All 396 schedules, all cut families and all 312 audit boundaries checked.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv)>1 else "experiments/citations-on-ztes/runs.csv")
