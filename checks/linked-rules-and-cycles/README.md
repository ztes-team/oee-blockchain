# Linked rule changes, cycle constructions and two successive minima

These finite checks accompany Lemma 8, Theorems 7D and 7E (§§7.3 and 7.5, companion §S5.5) and [study X31](../../experiments/citations-on-ztes/README.md). They use Python 3.10 or later and its standard library. Run from the repository root with assertions enabled.

```sh
python checks/linked-rules-and-cycles/verify.py
python checks/linked-rules-and-cycles/verify.py --show
```

The first command runs all six programs in fresh Python processes and compares their output with [expected.txt](expected.txt). It prints two `PASS` lines on success. The second runs the same assertions and prints the computed rows in place of the comparison. A failed assertion, missing input or mismatch gives a nonzero exit status. The comparison accepts both LF and CRLF line endings and preserves the order of rows. Running with `-O` or `-OO` would disable assertions and is rejected. No command writes to the reference files.

## Related rule changes

[check_lemma8.py](check_lemma8.py) reconstructs the examples in Lemma 8(c) for every admissible choice of a, b, d and E with 1 ≤ a < b ≤ 5. Each instance has a single unresolved governance event. The program enumerates the cuts and finds all shortest decision messages by covering the differences from the actual cut. It checks the event count, all three costs and the set of excesses. The 158 instances yield 77,639 cuts and 387 shortest messages. These calculations test the constructions. The general lower bound is a separate argument in the article.

## Cycle constructions

[check_7d.py](check_7d.py) computes minimum covers, allowing direct confirmation of lower events. It checks all 32 prescribed sets at U = 8 that omit 1 and 7 on the same 34-event construction, the 56 four-cost cases through U = 10 and 256 detour configurations through U = 9. For 4 ≤ U ≤ 4096 it also checks the arithmetic of the logarithmic bounds, including the subset sums and the lengths of the reserved arcs. The arithmetic check does not enumerate the corresponding graphs.

## Successive minima at a = b and d = U = 8

Theorem 7E first minimizes the number of data events and then the number of shortest messages among the instances attaining that minimum. The finite witnesses use b = 8. The proof adds b − 8 isolated required events for larger b.

| Case | Prescribed excesses | Data events in the witness | Shortest messages | Counts in order of excess |
|---|---|---:|---:|---|
| I | {0, 2, 4, 5, 8} | 33 | 6 | 1, 1, 1, 2, 1 |
| I-five | {0, 2, 4, 5, 8} | 34 | 5 | 1, 1, 1, 1, 1 |
| II | {0, 3, 4, 6, 8} | 33 | 6 | 1, 1, 2, 1, 1 |
| II-five | {0, 3, 4, 6, 8} | 33 | 5 | 1, 1, 1, 1, 1 |

[u8_witnesses.py](u8_witnesses.py) compares two searches for every alternative. One chooses upper signs and adds the uncovered lower signs. The other branches on each unmet requirement. The searches must return exactly the same minimum covers. The union over alternatives counts a shared message only once.

The proof of Theorem 7E reduces one part of the exclusion in case I to a system of 17 positions. Two programs test necessary conditions for that system. They use 67 ordinary incidence patterns and 255² assignments of the two nonempty supports per pattern. The 4,356,675 assignments include isomorphic copies.

- [incidence_check.py](incidence_check.py) represents assignments by bits and tests both excess sets. No assignment survives for I. The 112 survivors for II form a positive control. They count assignments satisfying the filters, not distinct realizations.
- [incidence_independent.py](incidence_independent.py) groups supports by the components they meet and tests the remaining assignments individually. For I, the successive counts are 181,152 after the component test and 24,729, 1,322 and 0 as excesses 2, 4 and 5 are imposed.

The filters alone cannot establish existence. The explicit construction II-five supplies the five messages at 33 events. In case I the extra event in I-five matters.

## An independent audit of X31

[verify_X31.py](verify_X31.py) reads [runs.csv](../../experiments/citations-on-ztes/runs.csv) and reconstructs the costs by grouping cuts that agree on each disclosed set of signs. Of 396 attempted placements of D, 84 violate citations. The program compares the other 312 profiles with the table. It checks the recorded replay flags and evaluates the variant with terms as data for both the pair of terms and verdict (Q*) and the verdict alone under a fixed criterion (Q). The decision cost for Q is lower on 36 of 60 cuts, including 32 of the 48 after G.

To inspect a separate copy of the records, pass its path as `--runs PATH` to the runner or as the sole argument to `verify_X31.py`. To execute the systems and replay the records on ZTES Minimal, follow the [experiment instructions](../../experiments/citations-on-ztes/README.md) and run `python experiments/citations-on-ztes/run.py --check` from the repository root. This is a separate test of the execution mechanism.
