# Verification record

## X31 orders and audit boundaries in EN 0.9.18

Run [the order check](en-0.9.18/check_X31_orders.py) from the repository root.
The [guide](en-0.9.18/README.md) explains the scope of H2 and the exact
savings for each relative position of D. All EN 0.9.17 checks remain applicable.

## Linked rule changes, equal costs and X31 (EN 0.9.17)

Run [`python checks/en-0.9.17/verify.py`](en-0.9.17/verify.py) at the repository
root. The [guide](en-0.9.17/README.md) defines the domains and the
[reference output](en-0.9.17/expected.txt) gives the results of all six programs.

| Result | Finite verification |
|---|---|
| Lemma 8(c) | 158 parameter choices with 1 ≤ a < b ≤ 5, 77,639 cuts and 387 shortest messages |
| Theorem 7D | 32 prescribed sets at U = 8, 56 four-cost cases through U = 10 and 256 detour tests through U = 9. The arithmetic of the logarithmic bounds is checked through U = 4096. |
| Theorem 7E | Two minimum-cover searches agree on the four witnesses. Two implementations of the incidence tests exclude all 4,356,675 assignments in case I. The proof in companion §S5.5 explains the reduction to 17 positions. |
| Study X31 | 312 cost profiles reconstructed from the 396 stored runs, with 84 refused placements kept separate. The control T uses Q* in the registered calculation. The article’s Q gives a smaller decision cost in 36 of the 60 T cuts. |

The [study guide](../experiments/citations-on-ztes/README.md) specifies the
goal used in W6 and the two cuts attaining the profile in W7. To execute
the payment systems again, run `python experiments/citations-on-ztes/run.py --check`
with the pinned ZTES Minimal release.

## Local witnesses, fixed branches and activation (EN 0.9.16)

Run [`python checks/en-0.9.16/verify.py`](en-0.9.16/verify.py) from the repository root.
The [guide](en-0.9.16/README.md) describes the checks. The [reference output](en-0.9.16/expected.txt)
includes the EN 0.9.15 cases as a control. The two restricted families of §7.3
have the same full actual cut and (a, b, d) = (3, 4, 4). All comparisons are available.

| Family and rule | Required events | Cuts | H2′(V) at the full cut | Total costs over shortest messages |
|---|---|---:|---|---|
| F₁, ABC or XYZ | ABCTXYZ | 121 | No | 4, 7 |
| F₂, XYZ | ABCTXYZ | 121 | No | 7 |
| At least three of ABCT | ABCT | 117 | Yes | 4, 4, 4, 4, 7 |

For F₁ and F₂ the branch XYZ has only one feasible audit disclosure, all seven signs.
Its supplement costs four. F₁ also has the shortest message ABC, completed by adding T.
With all 128 cuts restored, the triples (a, b, d) are (3, 7, 7) and (3, 7, 4) respectively.

In the last row, 40 cuts give acceptance. The counts by excess match those of the
thirteen-event construction below. Projecting XYZ onto the empty required cut fails,
as explained in the [proof notes](../elaborations/proof-notes.md#6-the-parameter-λ-and-assumption-h2-in-theorem-7).
Lemma 7 compares K for corresponding members of Γ. An arbitrary retained set may
include a redundant governance sign and lose more than γ comparisons.

## Realizability and the scope of the bounds (EN 0.9.15)

Run [`python checks/en-0.9.15/verify.py`](en-0.9.15/verify.py) from the repository root.
The [guide](en-0.9.15/README.md) gives the orders, the two verdicts on the restricted
family and the checks on boundary choice and inference. The following four rows of
the [reference output](en-0.9.15/expected.txt) fix (a, b, d) = (3, 4, 4). The last
column counts shortest messages at excesses 0, 1, 2 and 3.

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

For [X30](../experiments/settlement-on-ztes/README.md) the program counts
97,920 linear extensions and 94 cuts and checks the [run log](../experiments/settlement-on-ztes/runs.csv).
ZTES executes one order per cut. The [system design](../systems/settlement/DESIGN.md)
establishes that every extension is possible.

## Small examples of the article

`python checks/examples/article.py --check` recomputes the examples of §§4.3, 5.1, 6.1, 7.3 and A.7.3 and the
constructions for E = {0} in §7.5 by complete enumeration and compares them with the
[stored table](examples/article.txt). `python checks/examples/notes.py --check` does the same for the
[notes to the proofs](../elaborations/proof-notes.md), among them 101 instances of the linear construction for
Theorem 7(i) and 2,080 verdicts for the converse encoding. The checks below still apply to the statements carried forward from EN 0.9.2.
The new results in EN 0.9.17 have separate checks above.

`python checks/examples/changing_rule.py --check` tests Lemma 7. It covers, up to renaming, all 229,888 instances with one rule change and up
to two data events, of which 137,600 have finite b, and a sample with up to four data and three governance events. It also shows
that the lemma can fail when a known relation connects the two kinds of events ([table](examples/changing_rule.txt)).

`python checks/examples/appendix.py --check` accompanies the reading of Appendix A for EN 0.9.11. It builds each construction from
its wording, finds all shortest certificates and compares a, b, d, the multiplicity of each excess and the number of events with the
proofs. The domains, among them every row of Table 4 for b ≤ 6 and every step of Theorem 7C for b ≤ 4, are in the
[table](examples/appendix.txt). In 21 trials one construction, formula or condition was altered, and the program rejected 20 of them. The
remaining change, which keeps the discarded sets C of Proposition 9″, leaves both minima unchanged, because an auxiliary sign can
replace the unavailable one at no extra cost. The lower bounds on the numbers of events rest on the proofs.

## Fixed certificates and the six-event order (EN 0.9.2)

The [EN 0.9.2 driver](en-0.9.2/verify.py) compares the [JSON results](en-0.9.2/expected/results.json)
and [CSV of families](en-0.9.2/expected/families.csv) against fresh computations.
See the [domain definitions](en-0.9.2/README.md) and [comparison with Li](en-0.9.2/fixed-branch.md).

```sh
python checks/en-0.9.2/verify.py
python checks/en-0.9/verify.py
```

* For up to three data events there are 6,441 audit inputs. After excluding
  infeasible audits and varying the rule on realizable projections there are 26,138
  instances with finite b. The three feasibility tests agree on 30,302 shortest
  messages, including 6,726 empty ones. Costs vary in 1,412 instances.
* For two disjoint two-element chains and two isolated events, all required,
  the 8,790 nondecreasing rules yield 81 qualifying families and eighteen
  profiles for (a, b, d, U) = (3, 4, 4, 2) and E = {0, 1, 2}. The program
  checks equality with the family representation of Lemma 6 and exhibits
  nested examples at every size from five to twelve.

The two new files and the 27 EN 0.9 reference files were reproduced under
CPython 3.12.16 on Windows. Counts from these domains overlap. In particular,
the old six-event census covers arbitrary Boolean tables with positive actual
verdict and the new one includes both constant monotone rules before filtering.

## Record retained from EN 0.9

The following environment, logs and execution studies refer to the original run.

The article *Event Order and the Cost of Auditing Decisions under Evolving Rules*
contains the general proofs. This record documents finite tests of the constructions,
comparisons against stored outputs and replay of recorded executions. See the
[manuscript map](../PAPER.md) for the location of each statement and
[companion](../supplement/README.md) for the experimental designs and interpretation.

The local run used Windows, CPython 3.12.16, pytest 9.2.0, an installed copy of
ZTES Minimal 0.1.5 and an unmodified checkout at
`f322459a95062d5c5587058584c4009d8eedc51f`. The base revision of the original
repository is `46d8fcaf97b20537f8517e08ce3d46fe29ad2a2b`. The EN 0.9 files belong
to the working supplement. They are additional to that revision.

## Finite evidence

The [English driver](en-0.9/verify.py) runs each program in a new temporary
directory. It compares parsed JSON values, CSV rows as text and plain-text lines,
allowing platform-specific line endings. Assertions are enabled. The local run
covered the entire suite in three disjoint groups. Run from the repository root.

```sh
python checks/en-0.9/verify.py recheck families checks two_blocks parity worst worst_direct three boolean grid finite verify7b
python checks/en-0.9/verify.py --interval
python checks/en-0.9/verify.py profiles criterion profile_realizations
```

| Group | Programs | Matching outputs | Scope |
|---|---:|---:|---|
| Cost sets, minima, cycles, complexity | 12 | 13 | Includes 2,525,603 realizable cuts for the direct checks associated with Theorem 7B |
| Lemma 6 and Theorem 7C | 8 | 11 | Two independent lower-endpoint constructions, labeled orders, multiplicities and intermediate totals |
| Joint-profile note | 3 | 3 | Shadow inequalities, direct profile queries and 8,528 explicit family realizations |
| Total | 23 | 27 | Distinct programs and reference files |

The [run transcript](runs/en-0.9.txt) records the group outputs. The [guide](en-0.9/README.md)
specifies the sampled and exhaustive domains and the [reference directory](en-0.9/expected/)
contains the corresponding figures. No count in the table measures the number of
distinct mathematical instances across programs. Several procedures deliberately
test the same parameters by different methods.

### Where extra checks matter

For excesses 0 through U, event minimality implies N = b + U ≥ 2U + δ with δ ≥ 1.
The exhaustive run through four data events therefore tests only U = 0 or U = 1.
The [five-event census](en-0.9/expected/five.json) covers U = 2 with D incomparable
to every data event and all five events required. Its 399,360 qualifying normalized
tables give six profiles. The [six-event study](en-0.9/expected/six_events.txt)
uses a fixed order and a full cut. The 59,588,608 qualifying tables have 18 profiles.
The [family count](en-0.9/expected/interval_families.txt) gives 81 labeled families
for that example in each verdict class.

The [nested-family run](en-0.9/expected/nested.txt) records 660 paths and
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
The [profile enumeration](en-0.9/expected/profiles.json) and [decision tests](en-0.9/expected/criterion.json)
compare aggregate inequalities with direct enumeration of families. The
[realization test](en-0.9/expected/profile_realizations.json) checks actual verdict
tables and recomputes the costs directly.

## Earlier checks and executable studies

For setup see [the installation and replay guide](../README.md#run-it).
The following commands assume the separate ZTES checkout is at `.ztes-minimal`.
An equivalent local path was used in the run.

```sh
python checks/run.py --ztes .ztes-minimal
python checks/review-v1.31/audit_formal.py --check
python experiments/order-evidence/run.py --check
python experiments/purpose-limitation/run.py --check
python experiments/fabric-disclosure/run.py --check
python experiments/fabric-read-set/run.py --check
python experiments/consent-on-ztes/run.py --check
python experiments/settlement-on-ztes/run.py --check
python experiments/citations-on-ztes/run.py --check
python experiments/cold-chain/check.py --ztes .ztes-minimal
```

The [original suite](README.md) verified 62 and 12 archived file digests and
reproduced all 15 programs. The six independent `--check` commands agreed with
their stored results. In the cold-chain study, all 26 regenerated records agreed
with the stored records and all 26 replayed. The [execution log](runs/studies.txt)
includes these outcomes. The read-set study X28 qualifies the disclosure estimates
from X25. The two studies differ in the fields available to the verifier.
Study X30 was added for EN 0.9.13, after that log. Its 94 executions give the five registered values, and `--check` agrees.
For the 396 executions of study X31, `--check` compares the stored results with a new run. The section on EN 0.9.17 above states the scope of W6 and W7.

## Recorded Fabric data

```sh
python fabric/verify.py fabric/ledgers/cloud-2026-12-25 --quiet
python fabric/verify.py fabric/ledgers/testnet-2026-12-25 --quiet
python fabric/signatures.py fabric/ledgers/cloud-2026-12-25 fabric/ledgers/testnet-2026-12-25
```

| Recording | Checks passed | Client signatures | Endorsements | Ordering signatures |
|---|---:|---:|---:|---:|
| Cloud | 313 | 146 | 262 | 145 |
| Testnet | 313 | 176 | 262 | 175 |
| Total | 626 | 322 | 524 | 320 |

The [verifier outputs](runs/fabric.txt) show zero failures and 1,166 valid
signatures across the two recordings. This is an offline validation. A new
network deployment, a Go rebuild and performance measurements were outside this
run. See [the Fabric replay guide](../fabric/REVIEWING.md) for the independent
live procedure.

## Regression tests

Use `python -m pytest -q` in the installed environment. Set
`ZTES_MINIMAL_ROOT` to the absolute path of the pinned checkout to include the
conditional cold-chain test and the three execution checks. The two documentation
tests check links and reachability of the Markdown files.

The ZTES-enabled regression run passed **151 tests** in two groups. The first
149 tests covered computations, archived data, consent and execution. The two
documentation tests were run separately after placing the companion files.
No test was skipped. The [test transcript](runs/pytest.txt) records both groups.

```sh
python -m pytest -q -p no:cacheprovider --ignore=tests/test_docs.py
python -m pytest -q -p no:cacheprovider tests/test_docs.py
```
