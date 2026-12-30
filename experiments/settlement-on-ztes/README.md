# A settlement whose audit costs three or five comparisons (X30)

*Elaboration 17, behind §§3.5, 7.2 and 9.1 of the article. [All elaborations](../../elaborations/README.md).*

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

**What the equality measures.** The verifier receives a reduct of the execution
record. A full actual cut places all nine events before D, but the verifier must
still establish the required positions from the extract. Thus a = b = 3 in the
first row concerns the minimum numbers of comparisons needed to certify Q and B.
With D located in the complete order, neither task requires another comparison.
Execution time and replay time are outside this cost model.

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
* **Every cut is represented.** ZTES executes one order for each of the 94 possible cuts.
  The other events retain the same contents wherever the decision D occurs.

## Why these executions determine the costs

H2 requires that **every linear extension** be realizable. The [driver](run.py) calls
each event once, including one attempt at D. Under this schedule H2 follows from the
[system design](../../systems/settlement/DESIGN.md). Each reading or consent is independent.
Each receipt or closing requires its two underlying records. No other event reads the
settlement stream, and the change G is independent of the data events. Thus the driver can
invoke D at any position in any order respecting the prerequisites, whether the rule accepts
or rejects the instruction. The run log locates D even for a rejected attempt.

The eight data events admit 1,088 linear extensions. Inserting G and then D gives
1,088 × 9 × 10 = 97,920 orders. Only the events before D matter for its activation,
verdict, required prefixes and the signs of comparisons with D. All orders with the
same cut therefore give the same certificate tests. The 94 executions cover these
tests. The [independent check](../../checks/realizability/README.md) counts both orders
and cuts and compares the cuts with [the recorded runs](runs.csv).
[Appendix A.4](../../checks/local-witnesses/README.md) gives a separate example in which
every cut is realizable but some adjacent swaps cannot occur within the permitted
histories. Its certificate costs survive that restriction.

The study repeats values that follow from the theorems. It does not measure how often such records occur.
