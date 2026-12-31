# Validation record

This page states which finite cases the programs cover and which runs are on record. The proofs in the article and its
[companion](../supplement/README.md) establish the general results. The [guide to the checks](README.md) explains the
programs, and the [map of the article](../PAPER.md) leads from a statement to its program.

`python checks/verify.py` repeats all checks below except the two long suites, which `--long` adds, and the executions,
which `--studies` repeats on ZTES Minimal. Counts from different programs overlap and cannot be added.

## Cases by result

| Result | Finite cases | Program |
|---|---|---|
| Small examples of the article | complete enumeration in §§4.3, 5.1, 6.1, 7.3 and A.7.3; the constructions for E = {0} in §7.5 | [`examples/article.py`](examples/article.txt) |
| Notes to the proofs | among them 101 instances of the linear construction for Theorem 7(i) and 2,080 verdicts for the converse encoding | [`examples/notes.py`](examples/notes.txt) |
| Constructions of Appendix A | every row of Table 5 for b ≤ 6, every step of Theorem 7C for b ≤ 4, and the domains listed in the table | [`examples/appendix.py`](examples/appendix.txt) |
| Theorems 1–7, Propositions 1–10′ | the original supplement and its review: 15 programs | [the original programs](README.md#the-original-supplement) |
| Theorem 7′(i) | the constructions with seven and thirteen events, and three rules on two restricted families of cuts without H2 | [`realizability`](realizability/README.md), [`local-witnesses`](local-witnesses/README.md) |
| Theorems 7′–7B, 9(C) and 9′, Proposition 9″ | 12 programs, among them 2,525,603 realizable cuts for the direct checks of Theorem 7B | [`minima`](minima/README.md) |
| Lemma 6 and Theorem 7C | 8 programs: two independent constructions of the lower endpoint, labeled orders, multiplicities and intermediate totals | [`minima --interval`](minima/README.md) |
| Lemma 7 | up to renaming, all 229,888 instances with one rule change and up to two data events, of which 137,600 have finite b; a sample with up to four data and three governance events | [`examples/changing_rule.py`](examples/changing_rule.txt) |
| Lemma 8(c) | 158 parameter choices with 1 ≤ a < b ≤ 5, 77,639 cuts and 387 shortest messages | [`linked-rules-and-cycles`](linked-rules-and-cycles/README.md) |
| Theorem 7D | 32 prescribed sets at U = 8, 56 four-cost cases through U = 10 and 256 detour tests through U = 9; the arithmetic of the logarithmic bounds through U = 4096 | [`linked-rules-and-cycles`](linked-rules-and-cycles/README.md) |
| Theorem 7E | four witnesses, each confirmed by two searches for minimum covers; two implementations of the incidence tests exclude all 4,356,675 assignments in case I. Companion §S5.5 gives the proof, with the reduction to 17 positions | [`linked-rules-and-cycles`](linked-rules-and-cycles/README.md) |
| Theorems 8 and 9, Proposition 7′, companion Propositions 12–15 and 12′ | the tables in the guide | [`complexity-and-extensions`](complexity-and-extensions/README.md) |
| What a cheaper audit reveals (§6.2, companion Proposition 12) | every partial order, actual cut, set of required events and verdict on up to three data events, 10,652 cases, and a fixed sample of 20,000 with four events | [`examples/purpose.py`](examples/purpose.txt) |
| Proposition 8″ (§6.4) | every partial order, actual cut, set of required events, verdict, audited part and pair of permissions on up to three data events, 1,667,724 cases; fixed samples of 2,000 instances with four events, 1,678,968 cases, and of 2,000 with three events and a change of the rule, 1,126,629 cases; parts (i)–(iii) on 2,000 arbitrary families of cuts, 1,125,819 cases; part (iv) on the 795,410 messages among them that reveal nothing beyond the decision, and an instance without H2 in which it fails; an instance in which a narrower audit costs more once an auxiliary event is not permitted; the example with a = n and b = 1 for n ≤ 6 | [`examples/two_horizons.py`](examples/two_horizons.txt) |
| Study X34 | 19 cuts, two audits and all 729 pairs of permissions, from the recorded values | [the study](../experiments/two-horizons/README.md) |
| Theorem 8(d) with governance | 51,840 instances; omitting the governance contribution changes 5,920 answers | [`supplement/governance_dp.py`](../supplement/governance_dp.py) |
| Fixed certificates (§§5.3, 10.2) and the six-event order (companion §S9.5) | 26,138 instances with up to three data events; all 8,790 nondecreasing rules on one order | [`fixed-branch`](fixed-branch/README.md) |
| Study X31 | the audit boundary at all 312 realized cuts, and the savings in the 60 matched pairs | [`citation-savings`](citation-savings/README.md) |
| Joint profiles, outside the article | shadow inequalities, direct profile queries and 8,528 explicit realizations: 3 programs | [`minima`](minima/README.md), [note](../supplement/profiles.md) |

The program for Appendix A was itself tested. In 21 trials one construction, formula or condition was altered, and the
program rejected 20 of them. The remaining change, which keeps the discarded sets C of Proposition 9″, leaves both minima
unchanged, because an auxiliary sign can replace the unavailable one at no extra cost. The lower bounds on the numbers of
events rest on the proofs.

## What the event bounds owe to H2

All rows have (a, b, d) = (3, 4, 4). The last column counts shortest messages at excesses 0, 1, 2 and 3.

| Case | Data events | Cuts | Counts |
|---|---:|---:|---|
| Three grants, their renewals and a notice, §7.3 | 7 | 54 | (1, 3, 3, 1) |
| Construction of Appendix A.7.3 | 13 | 610 | (4, 0, 0, 1) |
| Restricted family, F1 | 7 | 121 | (1, 0, 0, 1) |
| Restricted family, F2 | 7 | 121 | (0, 0, 0, 1) |

The first two rows verify attainment. The lower bounds follow from the proof of
Theorem 7′(i), which assumes H1–H5, constant activation and all comparisons
available. Inserting an independent governance event with an unresolved sign
raises the costs in those two rows to (4, 5, 4) without changing the counts
(Lemma 7). In the last two rows the missing cuts invalidate H2. The last row
gives an unavoidable excess L = 3 on seven data events, below b + 3L = 13.

The next table compares restricted families of cuts in which all seven events A, B, C, T, X, Y and Z precede the decision.

| Family and rule | Required events | Cuts | H2′(V) at the full cut | Total costs over shortest messages |
|---|---|---:|---|---|
| F₁, ABC or XYZ | ABCTXYZ | 121 | No | 4, 7 |
| F₂, XYZ | ABCTXYZ | 121 | No | 7 |
| At least three of ABCT | ABCT | 117 | Yes | 4, 4, 4, 4, 7 |

For F₁ and F₂ the branch XYZ has only one feasible audit disclosure, all seven signs.
Its supplement costs four. F₁ also has the shortest message ABC, completed by adding T.
With all 128 cuts restored, the triples (a, b, d) are (3, 7, 7) and (3, 7, 4) respectively.

In the last row, 40 cuts give acceptance. The counts by excess match those of the
thirteen-event construction above. Projecting XYZ onto the empty required cut fails,
as explained in the [proof notes](../elaborations/proof-notes.md#6-the-parameter-λ-and-assumption-h2-in-theorem-7).
Lemma 7 compares K for corresponding members of Γ. An arbitrary retained set may
include a redundant governance sign and lose more than γ comparisons.

## Fixed certificates and the six-event order

* For up to three data events there are 6,441 audit inputs. After excluding
  infeasible audits and varying the rule on realizable projections there are 26,138
  instances with finite b. The three feasibility tests agree on 30,302 shortest
  messages, including 6,726 empty ones. Costs vary in 1,412 instances.
* For two disjoint two-element chains and two isolated events, all required,
  the 8,790 nondecreasing rules yield 81 qualifying families and eighteen
  profiles for (a, b, d, U) = (3, 4, 4, 2) and E = {0, 1, 2}. The program
  checks equality with the family representation of Lemma 6 and exhibits
  nested examples at every size from five to twelve.

## Minima, cycles and message counts

The [reference directory](minima/expected/) holds the 27 outputs of the 23 programs.

For excesses 0 through U, event minimality implies N = b + U ≥ 2U + δ with δ ≥ 1.
The exhaustive run through four data events therefore tests only U = 0 or U = 1.
The [five-event census](minima/expected/five.json) covers U = 2 with D incomparable
to every data event and all five events required. Its 399,360 qualifying normalized
tables give six profiles. The [six-event study](minima/expected/six_events.txt)
uses a fixed order and a full cut. The 59,588,608 qualifying tables have 18 profiles.
The [family count](minima/expected/interval_families.txt) gives 81 labeled families
for that example in each verdict class.

The [nested-family run](minima/expected/nested.txt) records 660 paths and
23,440 unit transitions. Its 24,100 realizations count each verdict class
separately. Deduplicating identical parameter and verdict-table pairs leaves 12,113.
The code checks both the correction to n₀ and the factor n_U multiplying C(U,j).
There are 512 class-labeled realizations with U ≥ 2 and n_U > 1.
Each of these tests the strengthened lower bound at a nontrivial interior rank.

A separate [regression test](../supplement/governance_dp.py) for Theorem 8(d)
is outside these totals. Running `python supplement/governance_dp.py` reproduced
the [reference JSON](../supplement/governance_dp.json) for 51,840 instances.
Direct search and the dynamic program agreed in every case. Omitting the
governance adjustment changed 5,920 answers.

The [joint-profile criterion](../supplement/profiles.md) is an additional result.
The [profile enumeration](minima/expected/profiles.json) and [decision tests](minima/expected/criterion.json)
compare aggregate inequalities with direct enumeration of families. The
[realization test](minima/expected/profile_realizations.json) checks actual verdict
tables and recomputes the costs directly.

## Executions on ZTES Minimal

| Study | Executions | Agreement |
|---|---:|---|
| [X4](../experiments/order-evidence/README.md), the second transfer and the passage | 168 orders and 46 placements | all 16 registered predictions hold |
| [X29](../experiments/consent-on-ztes/README.md), consent | 69 | the counts for 355 orders and 997 pairs follow from the records |
| [X30](../experiments/settlement-on-ztes/README.md), settlement | 94, one for each cut | all five registered values hold |
| [X31](../experiments/citations-on-ztes/README.md), citations | 396, of which 312 realize the intended cut | all seven registered values hold |
| [Cold-chain probe](../experiments/cold-chain/README.md) | 26 records | regenerated records agree, and all replay |

For X30 a program counts 97,920 linear extensions and 94 cuts and compares the cuts with the
[run log](../experiments/settlement-on-ztes/runs.csv). The [design of the system](../systems/settlement/DESIGN.md)
establishes that every extension is possible. In X31 the control with terms as data uses the goal Q* in the registered
calculation. The article's goal Q gives a smaller decision cost in 36 of its 60 cuts, and the
[study guide](../experiments/citations-on-ztes/README.md) explains the difference.

## Recorded Fabric ledgers

| Recording | Checks passed | Client signatures | Endorsements | Ordering signatures |
|---|---:|---:|---:|---:|
| Cloud | 313 | 146 | 262 | 145 |
| Testnet | 313 | 176 | 262 | 175 |
| Total | 626 | 322 | 524 | 320 |

The verifier reports no failure, and all 1,166 signatures are valid. This is a validation of recorded data. It does not
include a new network, a new build of the chaincode or a measurement of performance. The
[reviewer's guide](../fabric/REVIEWING.md) describes the live procedure. [X28](../experiments/fabric-read-set/README.md)
corrects the disclosure estimates of [X25](../experiments/fabric-disclosure/README.md), because the two studies differ in
the fields that the verifier may read.

## Runs on record

| Date | Environment | What ran | Outcome |
|---|---|---|---|
| 30 December 2026, manuscript EN 0.9.20 | Linux, CPython 3.13.18, ZTES Minimal 0.1.5 | `checks/verify.py --long` and 160 tests | all agree |
| 30 December 2026, manuscript EN 0.9.19 | Linux, CPython 3.13.18, ZTES Minimal 0.1.5 | `checks/verify.py --long`, `checks/verify.py --studies`, the three archived programs that execute systems, the cold-chain probe and 160 tests | all agree |
| December 2026, manuscript EN 0.9 | Windows, CPython 3.12.16, pytest 9.2.0, ZTES Minimal 0.1.5 | the 23 programs, the 15 original programs, six studies, the ledgers and 151 tests | all agree; transcripts of the [programs](runs/en-0.9.txt), [studies](runs/studies.txt), [ledgers](runs/fabric.txt) and [tests](runs/pytest.txt) |

Continuous integration repeats the checks, the studies and the tests at every change
([workflow](../.github/workflows/tests.yml)). ZTES Minimal is pinned to revision
`f322459a95062d5c5587058584c4009d8eedc51f` (release 0.1.5). To include the tests that execute the archived programs on it,
set `ZTES_MINIMAL_ROOT` to the path of an unmodified checkout.
