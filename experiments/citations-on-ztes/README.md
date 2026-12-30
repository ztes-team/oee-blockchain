# What a citation of the rule is worth to an auditor (X31)

*Elaboration 18, article §§3.5, 7.3, 9.1 and 9.2, Table 6 and [companion §S3.8](../../supplement/README.md).
[All elaborations](../../elaborations/README.md).*

A payment uses data of three parties, and the terms change twice. The second party objects to a use of its readings, the
rule is changed in answer, and the party accepts the changed terms. In one variant the entries cite each other: a consent
names the terms it accepts, and the change of the rule names the objection. In another they do not. This study executes the
payment on ZTES Minimal for every position of the decision D and computes the verification costs from the executed records.

- [`DESIGN.md`](DESIGN.md): the question, the variants and the expected values, registered before the systems and the program.
- [`systems/terms`](../../systems/terms/DESIGN.md) and [`systems/terms-as-data`](../../systems/terms-as-data/DESIGN.md): the systems.
- [`run.py`](run.py): the executions and the costs; [`results.json`](results.json), [`runs.csv`](runs.csv): the summary and one
  row for each execution.

```bash
python experiments/citations-on-ztes/run.py --check      # executes everything again and compares (about 15 s)
python -m ztes run systems/terms                          # one run on the system's own agenda
```

## Results

We scheduled one run per candidate cut in each variant, fixing the order on each
side of D. In N (no citations) all 144 cuts occurred. In C (checked citations)
60 of 144 occurred. In the other 84 runs a proposal preceded its cited entry
and was refused. We used only the 60 matched cuts to compare C with N.
Variants T (terms as data) and S (shorter payment) contributed 60 and 48 runs.
R2 replayed the resulting records in all 396 runs. The execution log also
records refusals, which cannot be recovered from the admitted events alone.

The table gives the three selected cuts of W3 with the control T added.
Before both changes the cut is {g₃, r₃, n}. Between changes it is
J = {G, r₁, g₃, r₃, n}. The last cut includes all payment events.
Each row describes one cut. T uses the goal Q* defined below.

| Position of D | Variant | a | b | d | Total costs (number of shortest messages) |
|---|---|---|---|---|---|
| before both changes | with citations | 2 | 2 | 1 | 2 (1), 3 (1) |
| before both changes | without citations | 2 | 2 | 1 | 2 (1), 3 (1) |
| before both changes | terms as data | 2 | 4 | 3 | 4 (1), 5 (1) |
| between the changes | with citations | 3 | 4 | 4 | 4 (1), 5 (3), 6 (3), 7 (1) |
| between the changes | without citations | 3 | 7 | 5 | 7 (1), 8 (1) |
| between the changes | terms as data | 3 | 4 | 4 | 4 (1), 5 (3), 6 (3), 7 (1) |
| after all events | with citations | 2 | 4 | 3 | 4 (1), 5 (1) |
| after all events | without citations | 3 | 6 | 4 | 6 (1), 7 (1) |
| after all events | terms as data | 2 | 4 | 3 | 4 (1), 5 (1) |

Here a is the minimum cost of establishing the stated goal, b is the minimum
audit cost, and d is the minimum cost of establishing the basis given the goal.
A total cost includes a shortest message and its cheapest completion to an audit.

* **One to three comparisons saved.** With citations the least audit is cheaper at every position of D after the first change of
  the rule: by one comparison in 18 cuts, by two in 24 and by three in 6. In the 12 cuts before it nothing is saved, because the
  first rule reads only a stream without citations.
* **One comparison can settle a whole chain.** After all events, r₂ < D also places the change H that the consent cites, the objection o that H
  cites, and the earlier change G. Without citations H and o need comparisons of their own.
* **Completion totals.** At J there are eight shortest messages with citations
  and two without. The number of distinct totals increases at 22 of the 60
  matched cuts. At all 48 cuts after G the largest total with citations is at
  most the smallest total without them.

## W6. Which goal is being certified?

For T the registered comparison uses Q* = (version of the terms, verdict).
With this goal the costs a, b, d and the distribution of totals agree with C
at all 48 cuts after G. Before G a fixed criterion declares all the streams
that any later version may need. This increases b by two.

Under the article’s goal Q the activation in T is constant. Only the verdict
needs to be established. This reduces a on 36 of 60 cuts, including 32 of the
48 after G. At J the triple changes from (3, 4, 4) to (2, 4, 4) and the totals
from 4, 5, 5, 5, 6, 6, 6, 7 to 4, 5, 5, 6. The stored T rows use Q*.

## W7. Which cuts attain the minimum?

S omits the last consent r₂ from C. Of the 24 cuts between G and H, exactly
J and J ∖ {n} have (a, b, d) = (3, 4, 4) with totals 4 through 7
and multiplicities 1, 3, 3 and 1. The cut {G}, for example, gives (3, 5, 3)
with totals 5 and 6. The result in W7 concerns a particular placement of D.

The observed cuts in S exhaust the ideals of its stream and citation order.
In the reduct, the comparisons and both targets factor through the cut, so
adding linear extensions within each cut preserves every certificate. This
use of H2 does not assume that the experiment executed every extension.
See [the audit-boundary calculation](../../checks/citation-savings/README.md) for
the extension counts and the savings in the paired comparison.

By Theorem 7′ the stated costs and totals at fixed activation require seven
data events. Lemma 8(b) allows two open governance boundaries to contribute
two of these seven events. S thus attains the lower bound of five data events.
The checked citations constrain the positions of the changes relative to the
data, so the independence assumption of Lemma 7 does not apply.

The [independent check](../../checks/linked-rules-and-cycles/verify_X31.py) reconstructs all
312 cost profiles from the stored rows and compares Q with Q* in T. Run
`python checks/linked-rules-and-cycles/verify_X31.py` from the repository root.

The numbers belong to this scenario. A known relation never raises a or b, but in other records it can raise the largest total, because it can
create new shortest messages. A citation is itself a disclosure, and neither what it reveals nor the cost of checking it is
measured here.
