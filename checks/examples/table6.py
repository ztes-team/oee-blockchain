"""Table 6 of the article: costs in the executions on ZTES Minimal and in the matching runs on Hyperledger Fabric.

    python checks/examples/table6.py            prints the table
    python checks/examples/table6.py --check    compares it with table6.txt

Python 3.10+, standard library only. The ZTES rows come from the stored records of studies X29, X30 and X31 and of the
second transfer (checks/supplement-v1.25), which their own programs execute again. The Fabric rows are computed from the
recorded ledgers with the independent verifier fabric/verify.py; block numbers and read sets come from study X28. A paired row
is accepted only if both platforms give the same a, b, d and totals. K(S) lists the totals of the shortest certificates for Q.
"""
import csv
import json
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'fabric'))
import verify  # noqa: E402


def read(*parts):
    with ROOT.joinpath(*parts).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def cut(text):
    return frozenset(() if text == '∅' else text.split())


# ---- costs from the values of Q and B on the possible cuts

def costs(q, b, j, sources):
    def least(value):
        differ = [k ^ j for k in value if value[k] != value[j]]
        for n in range(len(sources) + 1):
            found = [set(s) for s in combinations(sources, n) if all(x & set(s) for x in differ)]
            if found:
                return n, found, differ
    a, shortest, _ = least(q)
    n_b, _, differ = least(b)
    d = least({k: v for k, v in b.items() if q[k] == q[j]})[0]
    totals = {len(s) + min(n for n in range(len(sources) + 1) for t in combinations(sources, n)
                           if all(x & (s | set(t)) for x in differ)) for s in shortest}
    return a, n_b, d, tuple(sorted(totals))


def consent(variant, position, sources):
    """A row of study X29: one actual cut, the possible cuts being those of the variant."""
    rows = [r for r in read('experiments', 'consent-on-ztes', 'runs.csv') if r['variant'] == variant]
    assert all(r['replayed'] == r['others_admitted'] == 'True' for r in rows)
    q = {cut(r['cut']): (r['activated_by'], r['admitted']) for r in rows}
    b = {cut(r['cut']): (r['activated_by'], r['ground']) for r in rows}
    return f"{sum(cut(r['cut']) in position for r in rows)} of {len(rows)}", {costs(q, b, j, sources) for j in position}


def transfer(middle):
    rows = [r for r in read('checks', 'supplement-v1.25', 'ztes_podaci', 'payment_6.csv')
            if ('R3' in r['cut'].split() and 'F3' not in r['cut'].split()) == middle]
    executed = len(read('checks', 'supplement-v1.25', 'ztes_podaci', 'payment_168.csv'))
    return f"{sum(int(r['orders']) for r in rows)} of {executed}", {(int(r['a']), int(r['b']), int(r['d']), (int(r['K']),)) for r in rows}


def scheduled():
    """The accepted transfers between the last request and its check under the rule of the scheduler."""
    guarded = read('checks', 'supplement-v1.25', 'nove_provere', 'payment_guarded_136.csv')
    assert len(guarded) == 136 and all(r['replay'] == 'OK' for r in guarded)
    r, = [r for r in read('checks', 'supplement-v1.25', 'nove_provere', 'payment_conditional.csv')
          if 'R3' in r['cut'].split() and 'F3' not in r['cut'].split()]
    assert int(r['orders']) == sum(x['cut'] == r['cut'] for x in guarded)
    return f"{r['orders']} of {len(guarded)}", {(int(r['a']), int(r['b']), int(r['d']), tuple(sorted({int(r['K_min']), int(r['K_max'])})))}


def settlement():
    s = json.loads(ROOT.joinpath('experiments', 'settlement-on-ztes', 'results.json').read_text(encoding='utf-8'))
    c = s['all_before_D']
    return f"1 of {s['executions']}", {(c['a'], c['b'], c['d'], tuple(sorted(c['totals'].values())))}


def cited_payment(variant, full=False):
    """One specified cut among realized cuts of this X31 variant."""
    rows = [r for r in read('experiments', 'citations-on-ztes', 'runs.csv')
            if r['variant'] == variant and r['occurs'] == 'True']
    sources = 'G r1 o H r2 g3 r3 n'.split()
    actual = frozenset(sources) if full else cut('G r1 g3 r3 n')
    q = {cut(r['cut']): (r['terms'], r['admitted']) for r in rows}
    b = {cut(r['cut']): (r['terms'], r['required_before_D']) for r in rows}
    assert len(rows) == len(q) == (60 if variant == 'C' else 144)
    assert all(r['replayed'] == 'True' for r in rows)
    answer = costs(q, b, actual, sources)
    match, = [r for r in rows if cut(r['cut']) == actual]
    assert answer[:3] == tuple(int(match[k]) for k in ('a', 'b', 'd'))
    assert answer[3] == tuple(int(x.split(':')[0]) for x in match['totals'].split())
    return f'1 of {len(rows)}', {answer}


# ---- Fabric

def fabric():
    """(case, run) -> costs on both recordings."""
    out = {}
    for tag in ('cloud-2026-12-25', 'testnet-2026-12-25'):
        for path in sorted((ROOT / 'fabric' / 'cases').glob('*.json')):
            case = json.loads(path.read_text(encoding='utf-8'))
            if case['case'] not in ('C2', 'C3', 'C4'):
                continue
            for folder in sorted((ROOT / 'fabric' / 'ledgers' / tag / case['case']).iterdir()):
                if folder.is_dir():
                    p = verify.proofs(verify.extract(verify.Run(case, folder.name, folder)))
                    totals = tuple(sorted({p['a'] + r for r in p['supp'].values()}))
                    out.setdefault((case['case'], folder.name), []).append((p['a'], p['b'], p['d'], totals))
    return out


def spread(values):
    low, high = min(values), max(values)
    return f'{low}' if low == high else f'{low}–{high}'


def lines():
    ledgers = fabric()
    sets = read('experiments', 'fabric-read-set', 'runs.csv')
    assert len(sets) == 40 and all(r['model_cost'] == r['sides_only'] for r in sets)
    middle = [r for (c, r), v in ledgers.items() if c == 'C4' and v[0][1] == 3]
    f = lambda *x: frozenset(x)
    chosen = [
        ('Consent renewed under a fixed rule, grant known to precede the decision', consent('d2: renewal', [f('G', 'a'), f('G', 'a', 'c')], ['c']),
         'C2', ['aDc', 'acD']),
        ('Rule changed, consent renewed before the decision', consent('renewal', [f('G', 'A', 'C')], list('GHAC')), 'C3', ['ACGDH']),
        ('Rule changed, consent renewed after the decision', consent('renewal', [f('G', 'A')], list('GHAC')), 'C3', ['AGDCH']),
        ('Second transfer, decision between the last request and its check', transfer(True), 'C4', middle),
        ('Second transfer, other positions of the decision', transfer(False), 'C4', [r for c, r in ledgers if c == 'C4' and r not in middle]),
        ('Second transfer, decision between the two under the scheduling rule', scheduled(), None, []),
        ('Settlement for two devices, all nine events before the decision', settlement(), None, []),
        ('Metered payment, cut J, with citations', cited_payment('C'), None, []),
        ('Metered payment, cut J, without citations', cited_payment('N'), None, []),
        ('Metered payment, full cut, with citations', cited_payment('C', full=True), None, []),
        ('Metered payment, full cut, without citations', cited_payment('N', full=True), None, []),
    ]
    yield 'Scenario and position of the decision | ZTES executions | Fabric runs | a | b | d | K(S) | Block numbers (Q, B) | Read sets (Q, B)'
    for name, (executions, ztes), case, runs in chosen:
        (a, b, d, totals), = ztes
        found = [c for r in runs for c in ledgers[case, r]]
        assert all(c == (a, b, d, totals) for c in found), (name, ztes, found)
        part = [r for r in sets if r['case'] == case and r['run'] in runs]
        column = lambda key: ', '.join(spread([int(r[key]) for r in part if r['goal'] == g]) for g in 'QB') if part else '—'
        yield ' | '.join([name, str(executions), str(len(found) or '—'), str(a), str(b), str(d),
                          ', '.join(map(str, totals)), column('with_block_numbers'), column('with_read_sets')])
    fewer = sum(int(r['with_block_numbers']) < int(r['sides_only']) for r in sets if r['goal'] == 'B')
    yield 'The metered payment (study X31) uses J = {G, r1, g3, r3, n} or the full cut. Denominators count realized cuts in each variant.'
    yield 'Other ZTES counts give executions at the stated position out of all executions of the scenario.'
    yield f'Block numbers lower the cost of B in {fewer} of the {len(sets) // 2} runs on Fabric.'
    size = spread([round(int(r['bytes']) / 1000) for r in sets])
    share = spread([round(100 * int(r['bytes']) / int(r['bytes_ledger_without_config'])) for r in sets])
    yield f'With read sets the evidence has {size} kB, {share}% of a channel; the channels have {spread([int(r["blocks_ledger"]) for r in sets])} blocks.'


if __name__ == '__main__':
    if not __debug__:
        sys.exit('The checks are assertions, and this Python runs without them (-O or PYTHONOPTIMIZE).')
    sys.stdout.reconfigure(encoding='utf8')
    text = '\n'.join(lines()) + '\n'
    stored = Path(__file__).with_name('table6.txt')
    if '--check' in sys.argv:
        if text != stored.read_text(encoding='utf8'):
            sys.exit('the table differs from table6.txt')
        print('table6.txt reproduced')
    else:
        print(text, end='')
