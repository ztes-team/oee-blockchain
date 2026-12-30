# Realizability, event counts and disclosure

These checks accompany §§3.5, 7.3 and 9.1 of the article and companion §S9.4. They show what the bounds of Theorem 7′(i) owe to H2.
They relate the costs of evidence for a machine-to-machine payment to the event order available to a
blockchain auditor. The two-device settlement uses recorded executions on ZTES Minimal.

From the repository root, with Python 3.10 or later, run

```sh
python checks/realizability/verify.py
```

The program uses the standard library, reads the local X30 data and the settlement row of Table 6, and
compares its output with [expected.txt](expected.txt). Success produces two `PASS` lines. A failed check
returns a nonzero exit status. Add `--show` to print the computed table without comparing it with
`expected.txt`. Neither command writes files. To execute the settlement again, follow the
[ZTES Minimal instructions for X30](../../experiments/settlement-on-ztes/README.md).

## From cuts to costs

A cut lists the events before the decision D. A message S gives the actual side of D for each event in S.
For each goal, the program takes all cuts that change its value. A message certifies the goal exactly when
it intersects the symmetric difference of the actual cut with each of these alternatives. All comparisons
are available. Each costs one unit.

The program enumerates all messages in order of size. It computes the minima for the decision Q and
its basis B separately (a and b) and for B given Q (d). For each shortest message S for Q, the first
superset certifying B gives the total K(S). Entry j of a profile counts messages with excess K(S) − b = j,
starting at j = 0. The calculations test particular realizations and counterexamples. The universal
lower bounds require the proofs in Appendix A.

## Two realizations under H2 (§7.3)

H2 requires every linear extension of the known order P to be realizable. In both examples the
activation is constant and every data event precedes D in the actual history. The individual costs
are (3, 4, 4).

* **Seven data events.** Three grants each precede a renewal. An independent notice is also required
  for the audit. All three grants must precede D for acceptance. A shortest message selects a grant or
  its renewal on each chain. Only selected grants require a later sign for the corresponding renewal.
  The 54 cuts give the profile (1, 3, 3, 1).
* **Thirteen data events.** Appendix A.7.3 uses six required lower events in three pairs, four required
  upper events and three auxiliary events. Pair i lies below its auxiliary event. The two members lie
  respectively below upper events i and i + 1. Acceptance requires all six lower events or at least
  three upper events. The 610 cuts give the profile (4, 0, 0, 1).

Why change the rule? Keep the conjunction of three grants, a = 3 and all grants before D.
Under H2, each grant must be forced by a single sign in a certificate, since the smallest consistent
cut contains only forced predecessors and the downward closure of the confirmed predecessors.
No grant can already be known, and no sign can force two grants, since either would allow a message
of size at most two. Each audit certificate also forces the grants. Fix a cheapest one. Replace the three
signs of a shortest message one by one by signs from this audit certificate forcing the corresponding
grants. Every intermediate message is still shortest. Adding the new sign to an audit extending the old
message increases the total by at most one, and the reverse exchange gives the opposite bound.
The final message has excess zero. A starting excess of three therefore forces both intermediate values.

**Changing the activation.** For each construction the program adds an independent governance event G,
with the same rule under two distinct activations. In the actual history G precedes D. The program
checks the entire correspondence S ↦ S ∪ {G} and K ↦ K + 1. The costs become (4, 5, 4), and
both profiles stay unchanged (Lemma 7). See also the [broader tests of Lemma 7](../examples/changing_rule.py).

## A seven-event restriction without H2

Take seven one-event streams A, B, C, T, X, Y, Z, all required. The known order has no strict relations.
The actual cut is full. Exclude just the seven proper cuts that contain A, B, C and T together. This
leaves 121 of the 128 cuts. In the following formulas a letter means that the event precedes D.

| Verdict | Shortest messages | Total costs | Profile |
|---|---|---|---|
| F1 = (A ∧ B ∧ C) ∨ (X ∧ Y ∧ Z) | ABC, XYZ | 4, 7 | (1, 0, 0, 1) |
| F2 = X ∧ Y ∧ Z | XYZ | 7 | (0, 0, 0, 1) |

For either verdict, removing any one member of {A, B, C, T} from the full cut preserves acceptance
and changes B. Each of those signs is therefore necessary even given Q. Together they force the full cut,
so b = d = 4. A message of at most three signs that contains no complete term of the verdict is itself
an admissible rejected cut. Thus a = 3 and the table lists
all shortest messages. F1 attains the gap {0, 3} on seven events. For F2 the unavoidable excess is L = 3,
yet 7 < b + 3L = 13. The restriction removes the hypothesis used for the event bounds of Theorem 7′(i).
The missing-witness example on Proposition 6(b) in companion §S9.4 gives the smaller instance b = d = 2 and L = 1 on three events.

## Choosing comparisons (§§5.1 and 10.3)

With two required one-event streams, known x < y, actual x < y < D and verdict x < D, each event
ends its own stream. Only y is maximal among the required predecessors. Confirming y costs one in total,
while confirming x costs two after the audit.

For x < z and y < z with all three events before D, suppose the verdict requires both x and y.
Confirming z also settles x and y. Disclosing x and y directly leaves z open. This example distinguishes
the number of explicit comparisons from the facts that can be inferred.

## Settlement on ZTES Minimal (§§3.5, 7.2 and 9.1)

The [settlement design](../../systems/settlement/DESIGN.md) explains why each linear extension
is executable. A recursion that removes a minimal event at each step gives 1,088 orders on the eight
data events. Inserting the independent G and D gives 1,088 × 9 × 10 = 97,920 linear extensions.

Study X30 executes one representative of each of the 94 possible cuts. The program checks the
[recorded cuts](../../experiments/settlement-on-ztes/runs.csv), activation, verdict, basis and replay
flags. It recomputes costs from the recorded Q and B, compares their distribution with
[results.json](../../experiments/settlement-on-ztes/results.json), and checks the last row of
[Table 6](../examples/table6.txt). With all nine events before D, confirming G and the two closings
costs three in total. Confirming G and the two receipts costs five.

One representative per cut suffices for these costs because the signs and both goals depend only on the
cut. Observing every cut alone does not establish H2. Appendix A.4 explains why adjacency statements
can still depend on which linear extensions are realized.
