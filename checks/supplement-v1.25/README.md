# Checks of the results in manuscript v1.25

Supplement to *Deterministic Admission and Minimal Evidence of Event Order for M2M Payments on
Blockchains with Evolving Rules*. Section, table and statement numbers are those of version 1.25;
[`PAPER.md`](../../PAPER.md) maps them to the current manuscript. All inputs are synthetic. Nine of the
twelve programs use only the standard library. The other three also need a separate checkout of ZTES
Minimal v0.1.5. The stored tables can be read without running anything.

The guide was written in Serbian and is given here in English. The names of files, folders and columns
keep their original labels, because the programs read and compare them. The
[glossary](../README.md#glossary) translates every label.

## Reproducing the checks

Copy this directory to a new folder and run Python 3.10 or later there. The options `-I` and `-B`
isolate the environment and prevent cached modules. The programs check their claims with assertions, so
do not use `-O`. On Windows use `py` in place of `python`. Compare JSON by content: encoding and line
breaks depend on the shell. [`checks/run.py`](../run.py) does all of this in one command.

    python -I -B verify.py --summary        # the payment model; without --summary the full results.json
    python -I -B audit.py results.json      # an independent procedure, compared with results.json

The output of the second command equals `audit-results.json`. Without a file name `audit.py` computes on
its own and compares nothing.

### The adjacent-swap criterion and renewal of consent (§§4.2, 4.7.3, 4.7.7–4.7.8, B.4)

    python -I -B criteria.py results.json
    python -I -B criteria.py results.json --csv new_tables

The output equals `criteria-results.json`. Without an input file the program numbers the orders itself and
skips the comparison with the earlier computation. `--csv` writes the three tables to a new folder and
stops if the folder exists.

### Direct sources, arbitrary supplements, renewal under a rule change (§§4.2.2–4.2.6, 4.3.6, 4.7.8–4.7.9, A.4, B.5)

    python -I -B evidence.py --compare .
    python -I -B evidence.py --compare . --csv new_check

The output equals `evidence-results.json`. `--compare .` reads `ciljevi.csv`, `zamene.csv` and `obnova.csv`
and compares the labels and costs of 997 cases, the outcomes of the tests and the equality of the minima
for 2,840 pairs, and both costs, the outcome and sufficiency for B and Q in 80 single choices. The message
of a successful comparison goes to the diagnostic stream. The program never overwrites a table.

### Three further results and the experiment with renewal (B.6)

    python -I -B extensions.py --compare .
    python -I -B extensions.py --compare . --csv new_dopune.csv

The program first computes the results of B.6 and then compares them with `politike.csv` and
`dokazi_011.csv`. Its output equals `extensions-results.json`. The fields of that file are:

* `monotone` (Corollary 2, §4.2.4): the four nondecreasing triples of §4.7.8. The label m is the number of
  possible lengths under d2, with m = 0 when d2 is not realisable. The results are 400/400, 484/484, 98/392
  and 0/144 for m from 0 to 3. `monotonicity` also covers incomparable events: for three events, one fixed
  activation, every order with D and every set of required events, 4,743 nondecreasing verdicts are compared
  with the test of variable positions, for all sources and for direct sources. All proofs coincide in 2,479
  cases. In the others both the test and the enumeration give a negative answer.
* `local_and_cost` (Lemma 4, §4.3.5): three bits give the differences in the positions of three events before
  the projection to Z. The zero difference is the actual cut. Each of the other seven has four options: 0
  excludes the completion, 1 keeps B, 2 changes only B, 3 changes B and the narrower answer. The eight choices
  of Z give 131,072 cases. Test (3) is compared with equality of the two families for all S; where the test
  fails, the witness of the proof is checked directly. Of 75,645 equalities, both families are empty in
  54,901 (`both_empty`), and sufficient sets exist in 20,744 (`same_and_attainable`).
* The same field checks Propositions 5 and 6 (§§4.3.6–4.3.7) as implications about two labels, without assuming
  that every labelling comes from a contract. B has no finite minimum in 83,840 cases. For the other 47,232,
  56,952 shortest proofs of Q are examined; the additional comparisons are also searched directly, independently
  of formula (4). The cost depends on the choice of the shortest proof in 4,434 cases
  (`different_supplements`); in 72 even the best choice does not reach δ (`best_more_than_delta`).
  `strict_inside` counts the cases with 0 < δ < d.
* `auxiliary_example`: the 34 ideals of the order on x, y, u, v, z, a, b. D is incomparable with all events and
  the actual cut is full. All 128 choices are tried for Q, for B and for B given Q. The only shortest proof of Q
  is z and that of B is the pair ab; z needs two more comparisons. `short_d` lists the shortest supplements of
  the value of Q alone. The letters stand for comparisons before D.
* `nested` and `weak_direct`: a fixed activation and three required events without further sources. Under H2 all
  8,880 choices of an order, an actual cut and a verdict are examined. An optimal choice supplemented at cost δ
  always exists; in 744 cases an unfavourable shortest choice exists too. `weak_direct` also runs through all
  nonempty subfamilies of every order. Of 4,440 choices of an order, a subfamily and an actual cut, 1,168
  satisfy H2′(R), 642 of them with a proper restriction. All Boolean verdicts on these give 24,472 checks,
  15,592 in properly restricted families.

Counts from different fields come from different or partly overlapping mathematical experiments. They cannot
be added and do not estimate how often anything happens in real payments.

### Theorem 4 and an independent check of B.7

    python -I -B bounds.py --compare .

The computation does not use the five programs above. `--compare .` reads `dopune.csv`,
`extensions-results.json` and `bounds-results.json` only at the end. The fields are:

* `table13`: 355 orders, 997 pairs (P, J) and all 170 pairs with d = 1. In 60 pairs, from 52 orders, the choice of
  the shortest proof changes the cost of the supplement: on one cut in 44 orders, on both in eight.
* `posledica2` (Corollary 2): a change of activation G and 16 pairs of declarations. Equality of the families of
  proofs for full and direct sources is examined on 17,292 verdict functions. Of 12,700 nondecreasing verdicts
  all statements of Corollary 2 hold in 7,480 and none in the others. `proper_H2prime` checks the case of
  Lemma 4 for direct sources and Proposition 6(b) on 250,928 choices that include the verdict.
* `lema4_tvr6` (Lemma 4 and Proposition 6): local differences for three signs and all Z, as in B.6. The bounds (5)
  are checked on 46,208 configurations with 0 < b < ∞. The greatest total cost 2b occurs in 3,000
  (`attains_arbitrary_bound`), the least total cost 2b − 1 in 20,936 (`attains_best_bound`), and the latter with a
  unique first proof in 16,816 (`attains_unique_bound`). These are abstract labels relative to the actual cut;
  attainability on partial orders is checked separately.
* `chains`: b independent chains of length two, b from 1 to 5. `r_hist` shows how many shortest proofs of Q need a
  supplement of a given size. `unique_b1` is the case of one sign. `path_family` is construction (6) for k from 1
  to 3: for every set of signs the program decides whether some superset is a realisable cut with the wrong
  answer. On 34, 402 and 4,756 cuts the unique shortest first proofs need 1, 2 and 3 comparisons and their
  supplements 2, 3 and 4 more. `original_example` is another verdict on the seven-event order of §4.3.7.
* `examples`: examples without H2, without H2′(R) and with two equally short first proofs. The numbers 1, 2 and 4
  are the bits of x, y and z; a set is the sum of the bits of its members.

The total cost counts distinct confirmed comparisons with D. It excludes the search for a proof, the execution of
programs, network messages and the cost of recording. The proof for arbitrary b is in §4.3.8.

### Proposition 7 and Theorems 4–6 (§§4.3.8–4.3.11, B.8)

    python -I -B sharpness.py --compare .
    python -I -B sharpness.py --compare . --export new_folder

The program computes everything before it opens a stored table, then compares its results with
`sharpness-results.json`, the tables, the overlapping counts of `bounds-results.json` and all 170 rows of
`dopune.csv`. For Table 18 take b = 4 and the pairs (a, d) = (2,2), (2,3), (2,4), (4,4) in `trojke.csv`. For
Table 15 the sum of `orders` in `payment_6.csv` is 168.

* `sharpness-results.json`: `local`, `renewal`, `cases` and `triples`. Counts by b are in `local.by_b`; `miss_b` counts
  the cases in which even the best choice does not reach b; `unique` means exactly one shortest proof of Q.
* `konstrukcije.csv`: independent chains (`chains`), b = 1 (`unique_b1`), construction (6) (`eq6`) and the changes of
  Proposition 7 (`changed`). Every index j in `change` adds u_j < z_(j−1); a dash means no further relation.
* `trojke.csv`: constructions of B.8 for Theorem 5, all admissible triples with 1 ≤ b ≤ 5. They attain the bounds;
  the universal upper bounds are proved in the text.
* In both tables `n` counts events without D, `ideals` realisable cuts, `a` and `b` the least sizes of a proof of Q
  and of B, and `d` the cost given the value of Q. `delta` is b − a. `nQ` and `nB` count shortest proofs. `S` and `T` give
  the only shortest proof of a goal, and an asterisk marks several. `r` and `K` are the supplement and the total.
  `histogram` pairs each r with the number of shortest proofs of Q that attain it.
* `dopune.csv`: all 170 pairs of an order P and a cut J with d = 1. AB means A < B. `Qmin` and `Bmin` list the shortest
  proofs; `Q_costs` gives the supplement of each first proof. In `category`, `all` means that every shortest proof of
  Q already proves B, `some` that some do and `none` that each needs one supplement.
* `prihvaceni.csv`: the sharp bounds of Theorem 6 after a known admission, 1 ≤ b ≤ 8. The rows `arbitrary` and `best` use
  different constructions. Both have a = m; `admitted_cuts` counts the realised cuts with a positive verdict.

### Joint realisability of the extreme costs and the availability of the sign of G (Theorem 5, §4.3.10, Table 19; Proposition 8, §4.3.12)

    python -I -B joint_prices.py --compare nove_provere

`--export` with a new folder keeps the recomputed results. `ztes_order.py` uses the same search over subsets.

* `nove_provere/parovi_granica.csv`: one row for each admissible integer quintuple (a, b, d, L, U) up to b = 5. For b from
  0 to 5 there are 1, 4, 11, 25, 50 and 91, together 182 quintuples for 56 triples including the zero triple.
  Each row shows one realisation. Cuts are closed downwards; the program finds those that keep each goal and
  searches sets of comparisons by increasing size.
* In the function `joint` the letter w belongs to type 1. Type 2 uses the pair (c, e) in place of (x, y), type 3 the
  triple (h, i, j) in place of (x, y, z), and f marks type 4, with x, y, u, z and a from (6).
* For Table 19 take a = 3, b = 5, d = 4, sort by L and U, and read `L`, `U`, `nQ`, `K_min`, `K_max`. `L` and `U` are the excesses
  over b. For (L, U) = (0, 2) there are four choices, with the histogram 2:1 3:2 4:1.
* Choosing x on exactly j of the U − L chains gives the total b + L + j, so these constructions attain every cost
  in between. The theorem itself bounds the extreme costs.
* + joins the members of a proof, * marks several choices, − an empty proof. The order within a set is irrelevant.
* `nove_provere/upravljanje.csv`: for b from 1 to 6 the same family of admitted cuts with two choices of sources.
  `G_allowed` = 0 excludes the comparison of G with D and 1 allows it. G is before D and all y and x are after D.
  Without G, a = b, K_min = b and K_max = 2b. With G and b ≥ 2 the only shortest first proof is G and both
  extremes are b + 1. For b = 1 there are three equally short choices when G is available.

### Two experiments on ZTES Minimal v0.1.5 (§§4.9, B.9)

They need an unmodified checkout of ZTES Minimal v0.1.5 at revision
[`f322459a95062d5c5587058584c4009d8eedc51f`](https://github.com/ztes-team/ztes-minimal/tree/f322459a95062d5c5587058584c4009d8eedc51f)
and Python 3.12 with NumPy. The in-memory store is used and the published programs are not changed.

    python -I -B ztes_m2m.py "../ztes-minimal" --compare ztes_podaci
    python -I -B ztes_m2m.py "../ztes-minimal" --compare ztes_podaci --out new_folder
    python -I -B ztes_m2m.py "../ztes-minimal" --workers --out new_schedules
    python -I -B ztes_order.py "../ztes-minimal" --compare nove_provere

Every output folder must be new. `--workers` also repeats 90 executions with concurrent workers and three
reference schedules; the number of distinct outputs then depends on the actual scheduling. `--compare` checks only
the deterministic part: the digests of seven published files, the totals of the `inheritance` tables, the original
counterexample to H4 of that experiment and all 16 single deletions for `payment`. H3 and H4 inside the original
programs are hypotheses of those programs, not the assumptions H3 and H4 of the manuscript.

Data in `ztes_podaci/`:

* `kontrola.json`: the identifier of the source, the common proposal, the sequences of the other events, the relations
  of the `payment` order, the findings on the original H4 and the `payment` case.
* `payment_168.csv`: the 168 linear extensions of the given order. R1–R3 are requests, F1–F3 checks, O the separate
  approval of request 2, T the first transfer and D the check of the second. `cut` holds exactly the events before D.
  `decision` = false marks a refused proposal, which an outside observer records. The recipient is not told the position
  of D, the length of the record or the global addresses.
* `payment_6.csv`: the orders grouped by cut. A label in `Q_evidence` or `B_evidence` is a positive sign if it is in the
  cut and negative otherwise. a is the shortest proof of the pair, b of the basis, d the cost given the value of the
  pair, r the supplement of the particular proof and K the total.
* `snapshot_10.csv`: ten controlled executions. The complete sequences of four participants and the twelve summarised
  rounds are the same in all ten. D is the only call of the passage, right after the merge numbered `before_D`. Mi means
  Mi < D for i ≤ `before_D` and D < Mi otherwise. `position` is the global position, which the recipient does not see.
* `ponovljeni_rasporedi.json`: one separate run of the original experiment `experiments/passage/run.py`, `part_a(True)`. Compare
  conditions and behaviour; schedules drawn at random need not coincide. Waiting times were not simulated again.

Data in `nove_provere/` for §§4.9.1–4.9.3 and Table 16:

* `payment_orders.csv`: 168 executions, filtered from all permutations of nine calls. The columns `order`, `cut`, `answer`,
  `record_length`, `events_before`, `local_projection` and `replay` serve as controls. In the basic extract the recipient
  knows the local streams, the observed call D, the candidate and the admissible schedules. A refused call needs
  independent testimony of the attempt.
* `payment_views.csv`: six cuts in the views `base`, `length` (with the length of the record), `rank` (with the number of
  surrounding events before D) and `both`. Signs in `cut` mean before D and the rest after D.
* `payment_guarded_136.csv`: 136 new executions in which an outside scheduler lets D run only if O has occurred whenever R3 is
  recorded and F3 is not. The recipient must know this condition and rely on it. It is not part of the transfer
  criterion of ZTES Minimal.
* `common_pairs.json`: the 23 relations common to each of the two families. `payment_conditional.csv`: costs for the five
  remaining cuts. For the rows of Table 16 take view = base and orders = 30 in `payment_views.csv`, and orders = 30 in
  `payment_conditional.csv`. In the other 106 schedules K_min = K_max = b.
* `snapshot_positions.csv`: 46 positions of the call in a fixed sequence of 60 surrounding calls. The primary series
  (`primary` = 1) has ten. `rank`, `before_D` and `position` are not in the basic extract.
* `snapshot_views.csv`: the ten positions in `primary` and all 46 in `expanded`. `position_visible` = 1 marks the control with the
  position disclosed; b is then zero. With the position hidden, b is one at the ends and two elsewhere. `ideals` counts
  the cases that remain in the view.

The programs check the validity of each complete record and, for a refused attempt, the returned value. The authenticity
of a selective extract is a separate assumption. The activation is constant in these examples.

The original experiment on omitted events can be checked from the root of the unmodified release. It covers 1,612
omissions and 114 goals on 47 records. With the coordinates kept no incomplete case passes; the simplified check lets
five pass.

    python -I -B experiments/inheritance/run.py --check

### Sets of costs and the number of shortest first proofs (§§4.3.13–4.3.15, B.10)

    python -I -B cost_sets.py --compare skupovi

Keep `nove_provere/` beside the program; it holds the control data of B.8. `--write new_folder` in place of `--compare`
exports the new results. `E` gives the attainable excesses K(S) − b and `prices` the totals. In `r_counts` the pair r:n
means that n shortest first proofs need a supplement of length r.

* `neposredni.csv`, `lanci.csv`: Proposition 9 on 28,149 finite cases and on chains up to U = 8. The first four rows of
  `neposredni.csv` cover 7,413 choices with up to three events. For n = 4 only two independent two-event chains are
  examined: of 20,736 choices 216 have U = 2 (`U_two`), 108 of them with one chain before D and the other after it
  (`mixed_two`). Each count on chains equals its binomial coefficient.
* `praznina.csv`: all 256 masks of the example with two rows and two columns. `feasible` marks the 47 masks that are cuts;
  `sign_set_proves_Q` and `sign_set_proves_B` test sufficiency.
* `pomocni.csv`, `monotono_G.csv`: the same 283 choices (a, b, d, E) up to b = 5 for the two regimes of Theorem 7, matched by
  the first four columns. `direct_tests` counts the subsets also examined up to size a for b ≤ 3; zero elsewhere means
  that only minimal differences were used. `before` and `accepted` count cuts before and after the confirmation of
  admission. Columns with the prefix `G_` apply when the comparison of G with D is available.
* `brojevi.csv`: Table 20. The sum of `sets` is 283; 101 sets have a gap and 182 do not. The sum of `choices` is 624 in each
  regime. These numbers describe the constructions of the proof, not all systems with the same parameters. For §4.3.15
  compare U = 5 in `lanci.csv` with a = b = d = 5, E = 0 1 2 3 4 5 in the other two: `nQ` is 32 and `choices` is 6.
* `monotono_primer.csv`: (15) for b from 2 to 8. For b = 4 the least total is seven without the comparison of G and five
  with it; b stays four.
* `petorke.csv`: 336 cases of Theorem 5 up to b = 6. `jedan_znak.csv`: 16 controls of Proposition 8 up to b = 8.

### Which cuts force an unavoidable excess (§§4.9.4, B.10)

    python -I -B cut_families.py "../ztes-minimal" --compare porodice

Keep `cost_sets.py` and `nove_provere/` beside the program. `--write new_folder` exports the new results.

* `provera_prenosa.csv`: 168 executions in the basic regime and 136 new ones in the conditional regime, grouped by cut in
  `cene_prenosa.csv`. L, M and H are the three intervals set by R3 and F3. + means that O is before D and - that it is
  after D.
* `sve_potporodice.csv`: 63 nonempty subfamilies and 192 pairs of a subfamily and an actual cut, a combinatorial analysis of
  the knowledge available. K_min > b leaves two rows, in both of which the actual cut is the only middle one left beside
  all four extreme ones. K_max > b leaves 46 rows.
* `vracanje.csv`: 32 tests. Each returns exactly one excluded order M− to the family of 136. For the actual cut M+ the cost
  b then rises from two to three and the total stays three.

## Files of the payment model

* `results.json` (`verify.py`): `summary`, the 355 orders with all cuts in `cases`, and the experiment with X and Y in `markers`.
  `admission_families` holds both tests of Lemma 3 for 475 admitted pairs. `summary.time` describes the deadline.
* `preseci.csv`: 997 rows, one for each pair of an order and a realised cut. Orders are numbered from 1 as in `cases`.
* `svedoci.csv`: 15 orders with certain admission and different versions. In each pair of rows only D and G change places.
* `kontrolni_tok.csv`: nine cuts of the experiment with the additional events X and Y.
* `lema3.csv`: 475 rows with the original order P and its completion P⁺, the assumption H2, the condition H2′, the cost of
  covering and the true minimum. If H2′ fails, a sufficient set that misses a boundary point is given. ∅ is the empty
  set and a dash means that no such choice exists.
* `vreme.csv`: 24 cases, each for the 16 subsets of four sources, 384 rows. `odgovori_par` lists the verdicts that remain
  possible for the same pair of times and disclosed comparisons.
* `ciljevi.csv`: the orders of `preseci.csv` with four costs, the number of sufficient sets for B and whether the sufficient
  sets for B and Q coincide. For admitted attempts the last column is the cost of the basis after an independent
  confirmation of admission.
* `zamene.csv`: eight rows for each of 355 orders. `F_d2` holds three verdicts under d2 for prefixes of length 0, 1 and 2,
  separated by commas to keep leading zeros. `uslov_zamene` = 1 means that every swap that changes B also changes Q.
  `isti_dovoljni`, `paritet` and `isti_minimumi` are three separate computations. The last four columns give a
  counterexample where the condition fails, with the positions of S relative to D taken from `red1`.
* `obnova.csv`: every actual row and every set of confirmations of the four renewal variants. `dovoljno_Q` and `dovoljno_B`
  tell whether the choice settles its goal. `granica`, `pokriveno` and `H2_lokalno` refer to B and Z = V.
* `politike.csv`: 2,840 pairs of an order and a rule, with the number m of §4.7.8 in `broj_dostiznih_duzina`.
* `obnova_011.csv`: the 997 pairs with renewal of consent. p is 0, 1 or 2 for d1, d2 or d3. `g_nepoznato` = 1 if different
  activations were possible before any disclosure. The last two columns give δ and d of Proposition 5.
* `dokazi_011.csv`: the 170 pairs with d = 1. `najkraci_Q` and `najkraci_B` list all optimal sets of signs. A space joins the
  signs of one proof and a slash separates proofs. The last two columns tell whether some, or every, shortest proof
  of Q contains the position of C relative to D.
* `evidence-results.json`: `ledger` covers the original example with revocation; `switching`, `filtered` and `three_fixed` the
  statements on sources and graphs; `mixed` and `full_row_check` renewal under a rule change; `renewal` and `limits`
  small boundary cases.

CSV files use UTF-8 and commas. `SHA256SUMS` lists the digests of all files except itself.

## Reading the data

G introduces d2, H introduces d3, A grants consent and B revokes it. D is the attempt. In the control stream X follows
G and A, Y precedes H and B, and X precedes Y. The known relation GD means G before D. The order AGDHB reads from left
to right. The cut AG is a set with its labels in alphabetical order. A cut and a set of confirmations may be empty.
For each event of a chosen set the side of the decision in the actual cut is checked.

In `results.json` `basis` holds the version of the rule and the prefix of consent. `initial`, A and B stand for lengths 0, 1
and 2; `null` means that the rule in force does not require the consent stream. Each version is activated once.
`minimum_F` asks whether the instruction passes and `minimum_B` asks for the exact activation and the prefixes it requires.
Both allow all sources. `direktne_potvrde` is the unique least choice within the required streams.
`minimum_B_uz_prihvatanje` excludes all refusals first and is empty where the attempt is not admitted. This conditional
minimum (§4.7.4) comes from enumeration; H2 is not assumed after the filtering.

In `admission_families`, `given` refers to the original P and `common` to all pairwise relations P⁺ shared by the surviving
admitted rows (`common_order`). Original pairs (P, J) are counted even when several inputs share P⁺. Every boundary event
needs at least one realisable deviation from formula (2). `miss` lists the boundary events without a witness, `exact` tells
whether all choices are classified correctly and `equal_price` whether both computations give the same least number.
`counter` holds one sufficient choice that does not cover both boundaries, if any. `true_min` is the minimum by (1) and
`covered_min` the minimum by covering.

The time experiment is a separate model with integer times. For an authorisation valid up to and including t = 100 it
compares four views: the exact time, pairs, all values together, and only the truth value of t ≤ 100. In each of the four
admissible permutations G and A are before D and H and B after it. The six possible times belong to no public system.
1 means admission and 0 refusal.

In `audit.py` four bits give membership in a set and each bit of a sixteen-bit number one choice of S. S is removed if a
completion agrees with the actual cut on S and gives another answer. This is compared with two covering families. 99
marks an unattainable cost. In the examples −1 in the basis means that consent is not required. `local` checks only the
empty order and overlaps with `filtered`, which covers all 219 orders on four elements. The results cannot be added.

In the renewal experiment d2 is fixed. The register keeps the signed acts for one instruction. a grants consent and c
renews it or grants it again; b and e are revocations in different variants.

* `obnova` (renewal) has two rows, aDc and acD. a < c and a < D are known and the outcome is always positive. Only the
  comparison of c with D tells which consent is in force.
* `opoziv` (revocation) has three rows, aDbc, abDc and abcD. a < b < c and a < D are known. Only the middle row refuses.
* `potvrda` (confirmation) adds an independent confirmation of valid admission and keeps the first and last rows. b or c
  alone suffices for B. Covering the boundaries recognises only one of the two shortest proofs.
* `jednake_cene` (equal costs) allows all four positions of D relative to a < c < e. The costs for Q and for B are 1, 2, 2 and
  1, while {a, e} settles only Q at the two inner positions.

### Table 13

In the experiment 011 the label C takes the place of the revocation B. A is the first grant, C an uninterrupted renewal, G
and H two rule changes. AC among the known relations means A before C. To compare with the original data map B to C in
relations and cuts. In `obnova_011.csv` select `ostatak_posle_poznatog_Q` = 1; this subset has the same keys as
`dokazi_011.csv`. Act A is in force for the cut AG and act C for ACG. The last two columns of `dokazi_011.csv` read:

* 0, 0: no shortest proof of Q settles B. 68 cases for A, 36 for C.
* 1, 0: some shortest proofs of Q reveal B and others leave it open. 17 for A, 43 for C.
* 1, 1: every shortest proof of Q settles B. None for A, six for C.

For the order AC GH and the cut ACG the shortest proof AD GD DH singles out Q and leaves both positions of C. The equally
short proof CD GD DH also settles B. Q needs three comparisons in both cases, and one more sign for C if Q is known
without any sign. For the same order and the cut AG the minima are three and four. `dopune.csv` has the same keys P and
J. AD means A < D and DA means D < A. The categories `none`, `some` and `all` are the three cost columns of Table 13, with 104,
60 and 6 cases. For P = AC GH and J = ACG the proof AD DH GD costs one more comparison and CD DH GD none; in both d = 1 and
δ = 0.

## Control results

* Of 355 orders, 74 admit in every completion, 81 refuse in every completion and 200 depend on the order. In 15 of the
  74 the version is undetermined.
* For 997 pairs 15,952 choices of confirmations are checked. The minimum for B is strictly greater than for F in 226. Of
  475 admitted pairs, an independent confirmation of admission lowers the minimum for B in 201.
* The experiment with X and Y has 28 orders, nine cuts and 576 choices. For the cut AGX direct confirmation needs A, B, G
  and H; X before D and Y after D suffice if indirect proofs are allowed.
* The original P has 123 cases with H2 and another 82 with H2′. In 69 further cases only the number is kept and in 201 the
  cost is overestimated. For P⁺ the four categories have 308, 45, 81 and 41 cases.
* The view by pairs of times leaves both outcomes possible in 128 of 384 combinations, always for the pair {100, 101}.
* On 4,231 orders of five labelled elements 3,486,208 choices of S and Z are examined for each. In 284,160 checks over
  families of cuts the local condition always agrees with direct verification.
* B needs more comparisons than g in 231 of 997 cases. For all 15,952 choices sufficiency for Q equals sufficiency for B
  under the verdicts 010. For all admitted pairs with confirmed admission the proofs of g and B coincide.
* For the eight possible sequences of verdicts 127,616 choices are examined. Of 2,840 pairs of an order and a rule, 2,232
  meet the criterion, in 50 only the least costs agree on every cut and in 558 the costs differ on some cut. The tests
  of adjacent swaps, parity and all sufficient sets agree on every pair.
* With a fixed activation and three events besides D, 2,048 pairs of an order and a Boolean function are examined. All
  sufficient sets coincide in 438 and only the minima in 12 more. The four renewal variants have 8, 24, 16 and 32
  choices.
* In `switching`, 16 pairs of declarations and 219 orders give 18,000 partitions by Y and 17,292 functions F. Both sides of
  the equivalence hold in 5,375 cases for Proposition 1 and in 9,792 for Propositions 2 and 3, and both fail in all others.
* In `filtered`, 255 families of cuts with varying declarations give 59,990 partitions and 44,084 Boolean functions. In
  `three_fixed`, 209 families have two acceptable functions each and 46 none. The fields named `filtered` in
  `audit-results.json` and in `evidence-results.json` belong to different experiments.
* Rule 011 gives 85 orders with two possible acts for the same positive answer under d2. In 132 of the 170 corresponding
  cases the activation is also unknown before the answer is disclosed. δ = 1 in 104 and δ = 0 in 66. In the other 827 pairs
  d and δ are zero.

Enumeration checks the model and the constructions. Statements for every finite order rest on the proofs in the
manuscript. The numbers do not measure throughput, the cost of a transaction or the reliability of a network.
