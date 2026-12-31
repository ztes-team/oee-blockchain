# One horizon for a partner and one for an auditor (X34)

*Elaboration 19, behind §6.4 of the article and [companion §S3.9](../../supplement/README.md).
[All elaborations](../../elaborations/README.md).*

A decision is judged on a history. The record keeps this history, but a business partner and an auditor usually see only a
part of it, their event horizon. How much each of them may see is a rule of the system. In this study the partner and two
auditors are abstractions on ZTES Minimal. One auditor examines the consent alone, the other everything that the rule had read.
Each waits until the comparisons it has received suffice for its question.

- [`DESIGN.md`](DESIGN.md): the scenario, the permissions and the expected values W1–W7, registered before the system and the
  program.
- [`systems/two-horizons`](../../systems/two-horizons/DESIGN.md): the system.
- [`run.py`](run.py): the executions and the costs; [`results.json`](results.json), [`runs.csv`](runs.csv): the summary and one
  row for each execution with messages.

```bash
python experiments/two-horizons/run.py --check       # executes everything again and compares (under a minute)
python -m ztes run systems/two-horizons              # one run on the system's own agenda
```

## Results

All seven expected values hold in the 347 executions, and R2 replays every record.

**One payment, three permissions.** The rule changes (G), consent is granted and renewed (A, C), and the account receives two
credits (K₁, K₂). A statement S cites the last entry of each stream. All six events precede the decision. A comparison places
one event before or after it. The totals are listed for the shortest messages to the partner.

| Regime | a | Shortest messages to the partner | Audit of the consent: b, totals | Full audit: b, totals |
|---|---|---|---|---|
| every stream for both | 1 | S | 1: 1 | 1: 1 |
| no comparison with S | 3 | G A K1, G A K2, G C K1, G C K2 | 3: 3, 3, 4, 4 | 3: 3, 4, 4, 5 |
| S for the auditors only | 3 | G A K1, G A K2, G C K1, G C K2 | 1: 3, 3, 4, 4 | 1: 3, 4, 4, 4 |

Here a is the least number of comparisons that certify the decision, b the least number that serve the audit, and a total
counts a message with its cheapest supplement.

* **The least horizon depends on the permission.** The comparison with S settles everything at once. If the partner may not
  receive it, the decision alone costs three comparisons, although the whole audit costs one. The bound 2b on the total,
  which holds when both may receive the same comparisons, then fails.
* **A narrower audit costs less.** After the message G A K1 the full audit needs two more comparisons and the audit of the
  consent one. The message G A K1 reveals neither which consent was the last nor which credits had arrived, and for both
  audits its total is the largest in its row. Proposition 8″(iv) of the article shows that this is no accident.
* **A verifier decides exactly when its horizon suffices.** In 126 executions the partner stays pending until the last
  comparison of the message, and the auditor until the last one of the supplement. Every finding equals the value read from the
  record of the decision.
* **A permission can be too narrow.** Without comparisons on the account the partner stays pending at all eleven cuts, and an
  attempt to send one is refused. After an admitted event widens the permission, one more comparison is enough.

**All permissions.** The program also computes the costs for every pair of permissions, 729 in all, at each of the 19 cuts.

| | Audit of the consent | Full audit |
|---|---:|---:|
| cases | 13,851 | 13,851 |
| partner and auditor can both decide | 1,683 | 1,382 |
| only the auditor can | 4,311 | 3,304 |
| only the partner can | 152 | 453 |
| neither can | 7,705 | 8,712 |
| some total exceeds 2b | 25 | 25 |

In every case a total lies between the larger of a and b and their sum, and the audit of the consent never costs more than the
full audit. The [finite check](../../checks/examples/two_horizons.txt) tests the same statement, Proposition 8″ of the article,
on all orders of up to three events.

## What the study leaves open

The verifiers know the contents of the four streams, and only the order is disclosed step by step. Which events a verifier should
know at all is a second part of the design of its horizon and is not measured here. The numbers describe one synthetic
scenario. They are not an assessment of legal compliance.
