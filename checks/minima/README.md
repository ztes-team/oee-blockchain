# Least numbers of events and messages

Finite checks of Theorems 7′–7C, 9(C) and 9′, Lemma 6 and Proposition 9″, and of the joint-profile note. Companion §S6.3
describes them. From the repository root the whole suite runs as `python checks/minima/verify.py` and takes a few minutes.

## Reproducing the results

Use Python 3.10 or later with assertions enabled. No third-party packages, network connection, manuscript files or ledger data are needed. In the folder containing `verify.py`, run

```sh
python verify.py
```

The driver runs 23 programs sequentially. Each receives a fresh temporary copy of the source files. The driver compares JSON values and checks CSV and text reports line by line, allowing different line endings. It leaves the source tree and the reference files in `expected/` unchanged. A complete run can take several minutes. Success produces 27 `PASS` lines followed by `Matched 27 reference files from 23 programs.` Any failed execution, assertion or comparison returns a nonzero exit status.

For a quick check, run `python verify.py six_events`. To reproduce all eight checks of full intervals with a < b, run `python verify.py --interval`. This subset compares eleven reports. To select other checks, pass their names to the driver with or without the `.py` suffix. Use the driver even for single tasks because several underlying programs write local files. Keep assertions enabled and unset `PYTHONOPTIMIZE`.

| Topic | Command | References in `expected/` |
|---|---|---|
| Paths, projection classes and circuit reductions | `python verify.py recheck` | `original.json` |
| Auxiliary signs and finite families | `python verify.py families` | `families.json` |
| Event counts, cycles, two blocks and parity | `python verify.py checks two_blocks parity` | `paths.csv`, `results.json`, `two_blocks.json`, `parity.json` |
| Worst-case extension and a marked variable | `python verify.py worst worst_direct` | `worst.json`, `worst_direct.json` |
| Three excess values and Boolean products | `python verify.py three boolean` | `three.json`, `boolean.json` |
| Multiplicities and small models | `python verify.py grid finite` | `grid.json`, `finite.json` |
| Direct checks for a = b | `python verify.py verify7b` | `verify7b.csv` |
| Lower endpoint and one strict relation | `python verify.py interval_edge verify_interval_transversals` | `interval_edge.txt`, `interval_summary.json`, `interval_cases.csv` |
| All small orders and a six-event census | `python verify.py all_orders six_events` | `all_orders.txt`, `six_events.txt` |
| Families on canonical orders | `python verify.py interval_families` | `interval_families.txt`, `family_counts.csv` |
| Attainable totals and nested families | `python verify.py spectrum nested` | `spectrum.txt`, `nested.txt`, `nested_counts.csv` |
| Five required events with D free | `python verify.py five` | `five.json` |
| Joint profile criterion and converse constructions | `python verify.py profiles criterion profile_realizations` | `profiles.json`, `criterion.json`, `profile_realizations.json` |

## Reading the results

The costs a and b are the separate minimum costs for Q and B. The cost d is the minimum for B given the answer Q. Write m = a + d − b. For a shortest message S, the excess is K(S) − b, where K(S) includes the initial message. E is the set of distinct excesses, U = max E, and λ starts the final uninterrupted run ending at U. N counts data events. A histogram counts distinct shortest messages at each excess, except that `original.json` records **total costs**. A cut is counted once within an instance even if several linear extensions give that cut.

Counts from different programs can overlap. Each check has its own finite domain. These tests can expose errors in the constructions and counts. General bounds and complexity classifications depend on the mathematical proofs. The ledger experiments are separate.

## Direct construction checks for a = b

`verify7b.py` enumerates realizable cuts for the two rule classes with 1 ≤ U ≤ d ≤ b ≤ 6. The output label `table3A` retains the earlier table number to preserve the reference file. The 256 rows cover 140 examples from Table 4 with E = {0, j, U} and 1 ≤ j < U, 112 full intervals, and four six-event controls. The two domains overlap at U = 2. The program computes N, a, b, d and the entire histogram for each witness, visiting 2,525,603 cuts in total. Its largest example has 25 data events.

## Full intervals with a < b

Theorem 7C concerns the minimum number N = b + U of data events, with constant activation and all signs available. Put δ = b − a ≥ 1. The parameter range is δ ≤ d ≤ b and 0 ≤ U ≤ d − δ. A full interval has E = {0, …, U}. Write Γ for the family of shortest first messages, g = |Γ| and nⱼ for the number of its members at excess j. The class `mon` consists of nondecreasing rules. The labels `any` and `all` designate unrestricted Boolean rules. A rule can contribute to both classes.

Let e = d − U − 1 when δ = 1 and either the rule class is nondecreasing or d = b. Otherwise e = 0. With C denoting binomial coefficients, the predicted bounds are

```text
n₀ ≥ 1 + e,   n_U ≥ 1
n_U C(U,j) ≤ nⱼ ≤ C(U,j) C(d − j,δ)                (0 ≤ j ≤ U)
(j + 1) n_(j+1) ≤ (U − j) nⱼ                       (0 ≤ j < U)
2^U + e ≤ g ≤ sum over j = 0,…,U of C(U,j) C(d − j,δ).
```

The factor `n_U` counts full families in Lemma 6. The adjacent-rank inequality counts immediate subset relations between consecutive ranks. It is a further consequence of the representation. Each (j + 1)-set has j + 1 immediate subsets and each j-set has at most U − j immediate supersets in its own family.

Both endpoint profiles are attained. On one fixed order for each parameter choice, varying the verdict realizes every integer total between these endpoints. The claim concerns totals. Individual coordinates of a profile can constrain one another.

### Lower endpoint and the effect of a marked sign

- `interval_edge.py` checks 420 lower-endpoint constructions through b = 7. A second test covers all 2,084 normalized Boolean tables for two to four required events with a single strict relation x < u, including rules that read u. The actual cut is full. In 411 cases some shortest messages contain x and others omit it, giving different extension costs. This test supplements the marked-variable experiment in `worst_direct.py`.
- `verify_interval_transversals.py` recovers shortest messages by constructing minimal hitting sets. The driver sets the upper limit to b = 10. Across 1,430 class and parameter choices the check visits 2,516,904 realizable cuts and finds 16,288 shortest messages. The rows include 440 instances with U = 0 and 165 using parity.

### Exhaustive tests and counting by equivalent states

- `all_orders.py` enumerates the 4,472 labeled partial orders on D and one to four data events. It allows relations involving D, every actual cut and every required subset, including the empty set. Complementing a verdict normalizes its actual value to 1, so a nonincreasing normalized table also represents a nondecreasing rule. Of 2,141,768 normalized cases, 1,592,962 have a < b. Among these, 655,386 have N = b + U, including 9,974 in the monotone class. The program compares the observed and predicted sets of (class, b, d, δ, U, g) for each N.
- `six_events.py` takes x₁ < y₁ and x₂ < y₂ with y₃ and y₄ isolated. D is incomparable to all six required events and the actual cut is full. The 36 cuts give 2³⁵ normalized truth tables. The program counts them by merging partial assignments with identical surviving certificate candidates of the sizes relevant to (a, b, d, U) = (3, 4, 4, 2). There are 11,398 terminal states. Exactly 59,588,608 tables have these parameters, with 18 distinct profiles and totals from 5 to 12.
- `interval_families.py` compares the labeled pairs (I, Γ) generated by the representation in Lemma 6 with those recovered from truth tables. I records boundary signs whose individual reversal preserves Q. Each canonical order has U disjoint pairs xᵢ < yᵢ and b − U isolated events. All events are required and the actual cut is full. The census covers 0 ≤ U < b ≤ 4 and b = 5 with U in {0, 1}, giving 12 orders and 120 class and parameter choices. It retains certificate candidates of every size, which explains the finer partition into 17,776 states on the six-event order. For the six-event parameters above, each class has 81 families and the same 18 profiles. The exact profile conditions are 2 ≤ n₀ ≤ 4, 1 ≤ n₂ ≤ 2 and 2n₂ ≤ n₁ ≤ n₀ + 2. In general, distinct pairs (I, Γ) can share Γ, so the CSV reports both counts.
- `five.py` treats the first event count that permits U = 2 when a < b. The lower bound N = b + U ≥ 2U + δ limits the preceding exhaustive test on at most four data events to U ≤ 1. This independent test uses all 4,231 labeled partial orders on **five required events**, with D incomparable to the data. Of 46,922 order–cut pairs, 20,100 have b = 3. Exhaustive search over supersets finds exactly one candidate pair with excess two in each such case. For a = 2 and U = 2 this pair must certify the verdict. Fixing the values it forces leaves 2,531,840 candidate tables. Direct tests of a and d retain 399,360 normalized tables with (a,b,d,U) = (2,3,3,2). They have six distinct profiles and totals 4 through 8. Of these cases, 326,400 have events on both sides of D and 126,720 use orders other than two disjoint two-element chains and an isolated point. The subgroups overlap.

### Intermediate totals on a fixed order

- `spectrum.py` tests all comparison sets for witnesses at each total through b = 6, covering 2,597 realizations including both endpoints.
- `nested.py` keeps the canonical order fixed and recomputes the shortest messages after each change of verdict. Every step preserves the previous family and adds exactly one member. Through b = 8, the 660 chains contain 24,100 realizations counted separately by verdict class and 23,440 unit steps, including 126 parity steps. The number of distinct tuples (a,b,d,U,verdict table) on the canonical orders is 12,113. There are 19,725 class-labeled cases with U ≥ 2, including 512 with `n_U > 1`. In the nondecreasing class the code checks every table for monotonicity as well as the inclusion of successive message families. Control cases cover a larger event count, a fork in the fixed order and two changes of verdict that add zero or three messages when terms are introduced out of sequence.

## Joint profiles in the mathematical companion

The article characterizes the possible **totals** in Theorem 7C. The separate note `supplement/profiles.md` concerns entire vectors (n₀,…,n_U). It asks whether some realization at the event minimum has that vector. A particular input order may impose further restrictions. The following checks concern the companion result.

- `profiles.py` directly enumerates downward-closed families on individual blocks and sums their rank vectors. A second computation generates vectors using numerical lower-shadow bounds. The two sets agree for 55 triples (U,k,δ) with k ≤ 6 and U ≤ 4. The sum of the counts across triples is 25,733. The program also compares the union over admissible k with a single choice of k and tests 964,605 pairs of block occupancies in the compression inequality.
- `criterion.py` implements the decision procedure without expanding the block multiplicities. Against direct enumeration it tests 367,572 queries in 140 domains with d ≤ 5, b equal to d or d + 1, and both verdict classes. The test box includes one value above each rank capacity. At (3,4,4,2) the two profiles (3,6,1) and (4,5,1) have the same total and satisfy the separate rank and incidence bounds. Only the latter is attainable.
- `profile_realizations.py` generates every admissible family in eight small domains, 8,528 families in total. It constructs actual truth tables and then recomputes the shortest certificates, the three costs and the excesses from realizable cuts by direct search. Its report specifies each domain separately.

## Worst-case extension

Both checks use the all-ones input. In the comparison construction, the two functions have disjoint inputs, the three extra events are x, u and t, and the sole order constraint is x < u. The rule is (x AND F) OR (t AND G). All data events are required. With minimum certificate sizes c₁ and c₂, the predicted excess set is {0, 1} when c₁ ≤ c₂ and {0} otherwise.

- `worst.py` tests all 16,384 ordered pairs of three-input functions true at 111. It processes 384 realizable cuts and all 512 messages for each pair, using a bit for each pair. The audit cost is 8. Both excesses occur for 11,743 pairs, including all 7,102 ties. Only zero occurs for 4,641 pairs. The same function pairs occur in `original.json` under `selector_3bits`, where the order and the rule differ.
- `worst_direct.py` assigns one bit to each realizable cut, determines all sufficient audit sets, and minimizes the size of an audit superset for each shortest message. The `comparison` entry tests every eligible pair of functions for input lengths in {0, 1, 2, 3}² except (3, 3), (0, 2) and (2, 0). Of 2,921 pairs, 793 tie, 1,064 have c₁ < c₂ and 1,064 have c₁ > c₂. At least one certificate costs zero in 825 pairs.
- The `lift` entry tests each of the 32,768 four-input functions true at 1111 with each of its four variables marked in turn. Adding u above the marked variable x preserves all old minimum sets and adds exactly the sets obtained by replacing x by u in an old minimum set containing x. In 97,732 of the 131,072 cases, x belongs to some minimum set. Among the other 33,340 cases, 3,712 have multiple first minima with the same total cost.

## Three excess values

These checks concern a = b and E = {0, j, U}, where 1 ≤ j < U. Set r = d − U and s = b − d. All signs are available. In the construction checks the actual cut is full. The small-model check varies the actual cut.

### Nondecreasing rules and Boolean products

`three.py` checks 432 parameter choices with 2 ≤ U ≤ 9, 0 ≤ r ≤ 3 and 0 ≤ s ≤ 2. For each rule it constructs the inclusion-minimal upward-closed sets of omissions that defeat Q, B and B given Q. Their counts appear in `bad_families`, in that order. Minimum hitting sets give the costs. For each shortest message, solving the remaining audit constraints gives its extension cost. All realizable cuts are also checked in the 29 instances with N ≤ 16.

| Group | Parameters | Cases |
|---|---|---:|
| `interval` | U = 2 | 12 |
| `unit` | U ≥ 3 and j = 1 | 84 |
| `tail` | U ≥ 3 and j = U − 1 | 84 |
| `split` | 2 ≤ j ≤ U − 2 and r = 0 | 63 |
| `switch` | 2 ≤ j ≤ U − 2 and r > 0 | 189 |

The separate `parity` control checks all 8,836 cuts on 18 events. It gives (a, b, d) = (6, 6, 5), with multiplicities (1, 2, 1) at excesses (0, 2, 4).

`boolean.py` uses the base constructions from `three.py` and evaluates Q and B on all ideals of each product. It tests 2 ≤ U ≤ 5 and (r, s) in {(0, 0), (1, 0), (1, 1), (2, 0), (2, 2)}. The 50 cases contain 2,555,586 cuts. These products test event counts and attainable excesses. Their numbers of shortest messages, reported as `Gamma`, need not be smallest among all realizations with the same event count.

### Multiplicities

`grid.py` checks 60 parameter choices for each of two classes, nondecreasing (`mon`) and unrestricted Boolean (`bool`). Here 2 ≤ U ≤ 5, 0 ≤ r ≤ 2 and 0 ≤ s ≤ 1. The program enumerates 6,311,736 cuts across the 120 cases. It constructs every inclusion-minimal hitting set for each of the three families of counterexamples. To obtain K(S), it considers **all** inclusion-minimal audit sets, including any larger than b. Only then does it compare N, a, b, d and the full histogram with their predicted values.

The four controls lie outside these counts. At the same N = 6 and (a, b, d) = (3, 3, 3), `six` and `seven` give multiplicities (1, 3, 2) and (1, 3, 3). The `link` control adds a relation from the lower event of a chain to an auxiliary event of a cycle. The `naive` control adds equality chains to a base with d = U. For U = 3, j = 1 and b = d = 5 it yields (1, 2, 1), while the corresponding `bool` construction gives (1, 1, 1) at the same N = 16.

### Small models

`finite.py` takes one representative of each unlabeled partial order on N data events, with D incomparable to them. For each order it tests every actual ideal J and every nonempty required set R, without further symmetry reduction. The table counts refer to an order, J, R and a truth table on the realizable projections, normalized to give 1 at the actual projection. Both nondecreasing and nonincreasing tables count toward the monotone column because normalization can complement the rule.

| N | Orders | Choices of order, J and R | After structural filtering | Tables with a = b and U ≥ 2 | Of these, monotone |
|---:|---:|---:|---:|---:|---:|
| 4 | 16 | 2,025 | 10 | 43 | 2 |
| 5 | 63 | 23,746 | 408 | 26,438 | 70 |

The filter uses 2 ≤ b ≤ N − 2. For a candidate S of size b with K(S) ≥ b + 2, let P[S] contain the nonactual projections consistent with S. All of P[S] must be accepted if S certifies Q. If any set L of size b − 1 has P[L] contained in P[S], L would already certify Q. The program excludes such candidates and enumerates the remaining accepted projection sets without duplication, discarding any table that admits a shorter message. All qualifying tables in this domain have E = {0, 1, 2}. Keys of `hist` give (b, d, j, U, (n₀, nⱼ, n_U), monotone), where each n counts shortest messages at the indicated excess.

## Paths, cycles and parity

- `checks.py` writes `paths.csv` and `results.json`. Each row of the CSV is one of the 848 admissible profiles with a < b ≤ 7. The rule is nondecreasing. The program tests the least consistent cut for each candidate up to the claimed minimum for Q. It checks 21,209,257 candidates and finds 3,790 minima. The exception (b − a = 1 and 0 outside E) occurs for 219 profiles, of which 99 have m > U. The test also checks the distribution of shortest messages. A tie at b − a = 1 with 0 in E can contribute several messages of excess zero. In the code, the local variable L in the path function denotes λ.
- The same program tests all ten partitions of 2 through 6 with no unit part. For each normalized graph it examines all sets of size U, allowing direct signs for the lower events. A candidate is excluded if its required projection could be preserved by a smaller set or by a set of size U with excess one. Exactly 34 of 573,280 candidates survive. A separate check of the nondecreasing construction compares the multiplicities with the coefficients of the product of the factors (1 + z^p) over all parts p.
- The two entries `base` and `bridge` use cycles of lengths four and six. Exhaustive checks over 15,134 and 23,056 cuts and all sign subsets give E = {0, 2, 3, 5} on 20 data events and E = {0, 2, 5} on 21, respectively. Both have a = b = d = 5. The path in `original.json` has a different profile.
- `two_blocks.py` writes `two_blocks.json` for all six choices 4 ≤ U ≤ 6 and 2 ≤ j ≤ U − 2, taking b = U. When 2j = U, the two middle choices have the same excess. Otherwise a single new event removes the excess U − j.
- `parity.py` writes `parity.json`. Each row gives a, b, d, the sorted excesses and the number of data events. It checks the two-bit equality rule and four examples of the nonmonotone construction.

## Auxiliary signs and finite families

`families.py` produces `families.json`. The tests include the following domains.

- The 26,261 small history cases have up to three events besides D, finite b, possibly missing direct signs and at most one governance event. There are 8,455 cases with missing direct signs and 7,176 admitting a different activation. A case can have both properties. The program enumerates sufficient sets directly and checks the boundary formula, the choice of an optimal completion, the restriction to the set W in the equality test and the joint weighted objective in the original formulation (legacy §2.4).
- The SAT reduction has 1,104 cases with one to three variables and zero to three isolated auxiliary signs. The program also checks 321 pairs of matchings with one matching fixed and the other given by a derangement, on sides of size two to six.
- The construction check covers 536 of the 629 admissible profiles with b ≤ 6. The other 93 lie outside the families tested there. The separate check of confirmed admission covers all 629 profiles. The monotonicity test uses 3,784 cases. The named controls include auxiliary signs, a missing zero, a cycle with a tail and a nonmonotone rule.

## Reference checks in `original.json`

The program `recheck.py` retains the path, confirmed-admission and circuit checks. The following two tables describe its output. A bit positions an event relative to the decision. Internally a one marks agreement with the actual sign. It means *after* the decision in the construction with confirmed admission. In `measure`, each candidate set is insufficient if it is contained in the agreement set of a history with a different answer. Downward closure thus tests the entire family at once. The least cost of a completion is obtained by grouping sufficient supersets in increasing order of size. Here a key in a cost histogram is a **total** cost, including the first message. A cut is counted once even when several linear extensions give that cut.

### Event counts

| JSON entry | Finite domain and expected observation |
|---|---|
| `path21` | All 2,097,152 subsets of 21 signs. Among 28,657 cuts, 2,048 agree with the actual Q and 32 with B. The shortest message is X, the minimum audit set is Y, and Y is also necessary given Q. The costs (a, b, d) are (5, 6, 6). The only total is 11. An independent path recurrence verifies the number of cuts. |
| `path_parameters_b_le_6` | 63 triples with b ≤ 6 allowing E = {a + d − b}. The path construction realizes the specified costs, including the empty instance. |
| `compact_ii_b_le_6` | 629 admissible quadruples (a, b, d, E) with b ≤ 6. The reduced construction uses b + max E data events, one governance event and the decision. |
| `structural_n_le_5` | 407 naturally labeled partial orders on one to five data events, with D incomparable to the data. All 160,432 choices of order, actual ideal and required subset give 957,624 tested projection classes. Relabelings can give multiple entries. The direct restriction also checks the deletion criterion. |
| `same_max_only`, `without_H2` | The five chains and an isolated event give the same maximum excess as the path but allow zero excess. Removing H2 in another eleven-event instance permits a singleton excess of five. |
| `two_optimal_first_sets` | A six-event instance has two shortest messages. Both have total cost three and excess one. |

For the structural check, let β(S) denote the projections consistent with S. If S is minimum for a verdict, replace the class on which the verdict agrees with the actual one by β(S). The new class is a subset of the previous class and S still works. The first minimum size cannot change, some ties may disappear and the least excess cannot decrease. This explains the test of projection classes. This test does not enumerate every truth table or every possible relation between D and the data.

### Circuit rules

The `grid` field below concerns a circuit construction. The separate `grid.py` program checks multiplicities for three excess values.

| JSON entry | Finite domain and expected observation |
|---|---|
| `grid` | All 548 predicate tables for (n, s) in {(1, 0), (1, 1), (1, 2), (2, 0), (2, 1)}. There are 231 true and 317 false quantified formulas. All cell assignments are considered. Equality of costs holds for the false formulas. |
| `selector_3bits` | All 16,384 ordered pairs of three-input functions true at 111. The 7,102 ties allow both totals b and b + 1. The two strict cases each contain 4,641 pairs. |
| `second_proof` | The strict comparison used in the paper. Each side is a two-element subset of the 16 predicates with one existential bit and one universal bit. All 14,400 ordered pairs are tested, including 5,706 with equal truth counts and 3,591 with equal certificate costs. |
| `direct_sources_sat_tables` | All 65,812 truth tables on one to four variables test the SAT reduction for the direct-source restriction. |
| `transcript_trees_q_le_3` | 32,906 full reply trees with terminal acceptance bits and depth zero to three. The file [comparison-proof.md](comparison-proof.md) gives the corresponding alternative proof of the comparison step. |
| `complete_depth_one_reductions` | 64 full one-query instances for the alternative proof. Each combines one of 16 two-bit predicates with one of four terminal acceptance tables and tests extension on the resulting 22 signs. |
