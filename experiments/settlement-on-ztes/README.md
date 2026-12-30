# A settlement whose audit costs three or five comparisons (X30)

*Elaboration 17, behind §§3.6, 7.2 and 9.1 of the article. [All elaborations](../../elaborations/README.md).*

Two metering devices each record a reading and a signed consent for a billing period. The receipt of a device lists its two
records, and the closing of a kind is entered once both devices have delivered that kind. A governing event puts in force the
rule that a settlement needs all four records. This study executes the settlement on ZTES Minimal for every cut
of the nine events and computes the verification costs from the executed records.

- [`DESIGN.md`](DESIGN.md): the question, the executions and the expected values, registered before the system and the program.
- [`systems/settlement`](../../systems/settlement/DESIGN.md): the system.
- [`run.py`](run.py): the executions and the costs; [`results.json`](results.json), [`runs.csv`](runs.csv): the summary and one
  row for each execution.

```bash
python experiments/settlement-on-ztes/run.py --check     # executes everything again and compares (about 2 s)
python -m ztes run systems/settlement                     # one run on the system's own agenda
```

## Results

All five expected values hold in the 94 executions, and R2 replays every record.

| Actual order: all nine events before D | a | b | d | Total for the two closings | Total for the two receipts |
|---|---|---|---|---|---|
| Change of the rule G to be established | 3 | 3 | 2 | 3 | 5 |
| G < D known in advance | 2 | 2 | 2 | 2 | 4 |
| Only the streams that the rule reads may be compared | 3 | 3 | 2 | 3 | — |

* **Two equally short certificates, two audits.** The closings with G and the receipts with G both certify the decision with
  three comparisons. The rule reads the closings, so the first certificate already serves the audit. After the second, the
  audit still has to place both closings. No shortest certificate leads to a total of four.
* **A change of the rule is one event of the record.** G passes the same admission as the readings and adds one comparison to
  both goals. Without it the costs are those of the smallest record with a gap of this kind: eight data events (Theorem 7″(b)).
* **The gap comes from records that the rule does not read.** Without the receipts as evidence, the closings are the only shortest
  certificate.
* **Every cut is realizable.** The data events and G are admitted with the same contents wherever D stands. H2 holds here by
  execution, not by assumption.

The study repeats values that follow from the theorems. It does not measure how often such records occur.
