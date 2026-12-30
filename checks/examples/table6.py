"""Table 6 of the article, derived from the stored results of study X28. Python 3.10+, standard library only.

    python checks/examples/table6.py            prints the table
    python checks/examples/table6.py --check    compares it with table6.txt

The results are in experiments/fabric-read-set/runs.csv, which that study's own program recomputes from the recorded
ledgers. The counts are comparisons or blocks needed besides the block of the decision. The size and the share refer to the
least evidence with read sets and include that block; the share leaves out the configuration blocks of the channel.
"""
import csv
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parents[2] / 'experiments' / 'fabric-read-set' / 'runs.csv'
SCENARIOS = {'C2': 'Renewal of consent', 'C3': 'Renewal of consent and change of the rule',
             'C4': 'Second transfer between the same accounts'}


def spread(values):
    low, high = min(values), max(values)
    return f'{low}' if low == high else f'{low}–{high}'


def lines():
    with RUNS.open(encoding='utf8', newline='') as f:
        runs = list(csv.DictReader(f))
    assert len(runs) == 40
    assert all(r['model_cost'] == r['sides_only'] and r['sides_only_sets_agree'] == 'True' for r in runs)
    yield 'Scenario | Runs | Goal | Comparisons only | Block numbers | Read sets | Evidence (kB) | Share of channel'
    for case, name in SCENARIOS.items():
        for goal in 'QB':
            part = [r for r in runs if (r['case'], r['goal']) == (case, goal)]
            counts = [spread([int(r[k]) for r in part]) for k in ('sides_only', 'with_block_numbers', 'with_read_sets')]
            size = spread([f"{int(r['bytes']) / 1000:.1f}".rjust(5) for r in part]).replace(' ', '')
            share = spread([round(100 * int(r['bytes']) / int(r['bytes_ledger_without_config'])) for r in part])
            yield ' | '.join([name, str(len(part)), goal, *counts, size, share + '%'])
    fewer = sum(int(r['with_block_numbers']) < int(r['sides_only']) for r in runs if r['goal'] == 'B')
    yield f'Block numbers lower the cost of B in {fewer} of {len(runs) // 2} executions.'
    blocks = [int(r['blocks_ledger']) for r in runs]
    yield f'The channels have {spread(blocks)} blocks. The model gives the same costs and least certificates in every execution.'


if __name__ == '__main__':
    text = '\n'.join(lines()) + '\n'
    stored = Path(__file__).with_name('table6.txt')
    if '--check' in sys.argv:
        assert text == stored.read_text(encoding='utf8'), 'the table differs from table6.txt'
        print('table6.txt reproduced')
    else:
        sys.stdout.reconfigure(encoding='utf8')
        print(text, end='')
