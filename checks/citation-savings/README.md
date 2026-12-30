# What checked citations save an audit

These checks accompany §§7.3, 9.1 and 9.2 of the article and study [X31](../../experiments/citations-on-ztes/README.md).
[Companion §S3.8](../../supplement/README.md) gives the exact savings at
each matched cut. From the repository root run

```sh
python checks/citation-savings/check_X31_orders.py
```

The program uses the Python 3.10+ standard library with assertions enabled.
It reads [the registered rows](../../experiments/citations-on-ztes/runs.csv)
and prints the [reference output](X31_orders.txt). It does not import the
experiment or the earlier check. It verifies schedule outcomes and refusals,
enumerates linear extensions with the decision D inserted in every position,
compares the resulting cuts with the realized cuts and checks the minimum
audit cost from the boundary at each of the 312 realized cuts. It also tests
the following identities on all 60 pairs. The [check of the records](../linked-rules-and-cycles/verify_X31.py)
independently computes both certificate minima, the conditional cost and the
multiplicities. To execute the systems again use the [study instructions](../../experiments/citations-on-ztes/README.md).

## Why the number of comparisons changes

Within each variant a comparison with D and both targets depend only on
the cut I. The distribution of linear extensions over cuts is immaterial.
The 396 schedules do not constitute an execution of every linear extension.
Completing the modeled histories to all extensions preserves the set of
triples (cut, decision, basis) because every ideal occurs. This is the scope
of H2 for the argument in §7.3.

Let an indicator [P] equal one when P is true and zero otherwise.
We count each cut once and compare b in N with b in C, using the feasible
cuts of each variant separately.

| Position | b(N) − b(C) | Paired cuts | Savings and counts |
|---|---|---:|---|
| Before G | 0 | 12 | 0 at 12 |
| Between G and H | 1 + [r₁ ∈ I] + [o ∉ I] | 24 | 1 at 6, 2 at 12, 3 at 6 |
| After H | 1 + [r₂ ∈ I] | 24 | 1 at 12, 2 at 12 |

Before G only the first governance boundary and the third party's stream
are needed. Between changes the absence of H implies that of r₂, a present
r₁ places G and an absent o places H after D. After H, confirming H also
places o, and a present r₂ places H. The remaining signs are the boundary.
These savings concern the number of comparisons, excluding the disclosure
and validation costs of references.

A realized cut may yield a refused payment. In 168 of the 312 realized cases
the order was admitted. The 84 other schedules in variant C involve 120
refused surrounding proposals. Only the log of attempts records those refusals.
Stored replay flags are checked here. Replay itself is performed by the experiment.
