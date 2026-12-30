# What a citation of the rule is worth to an auditor (X31)

*Elaboration 18, behind §7.3 (Lemma 7) and §9.1 of the article, which does not refer to it yet.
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

All seven expected values hold in the 396 executions, and R2 replays every record.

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

Here a is the least number of comparisons that establish the decision and the rule in force, b the least number that establish the
historical basis, and d the least number for the basis once the decision is known. A total cost is that of a shortest message and
its cheapest completion to an audit.

* **One to three comparisons saved.** With citations the least audit is cheaper at every position of D after the first change of
  the rule: by one comparison in 18 cuts, by two in 24 and by three in 6. In the 12 cuts before it nothing is saved, because the
  first rule reads only a stream without citations.
* **One comparison can settle a whole chain.** After all events, r₂ < D also places the change H that the consent cites, the objection o that H
  cites, and the earlier change G. Without citations H and o need comparisons of their own.
* **More ways to choose, none of them dearer.** Between the changes there are eight shortest messages with citations and two without. Their
  totals spread from 4 to 7, so the choice of the message matters more. Still, at all 48 positions after the first change even
  the dearest choice with citations costs no more than the cheapest one without.
* **The order between rules and data is enforced, not assumed.** In 84 of the 144 orders an entry is asked for before the one it cites. The criterion
  refuses it, and the chosen cut does not occur. The relations used for the costs are read from the citations in the records.
* **A governing event and a rule read as data cost the same, except before the change.** After the first change the variant with one fixed criterion has
  the same costs at all 48 positions. Before it the audit needs two more comparisons, because a fixed criterion must declare
  every stream that any later rule may need. A governing event lets each version of the rule declare only its own inputs.
* **Costs that Lemma 7 excludes.** Without the last consent, D between the changes has the costs (3, 4, 4) and totals from 4 to 7 on five data
  events. A constant rule needs seven for them, and they are impossible when a change of the rule has no known relation to the data.

The numbers belong to this scenario. A known relation never raises a or b, but in other records it can raise the largest total, because it can
create new shortest messages. A citation is itself a disclosure, and neither what it reveals nor the cost of checking it is
measured here.
