# Finite checks of the manuscript

The article and its companion prove the general results. These programs check finite instances,
test constructions against independently computed certificates and reproduce the
reported counts. The examples use synthetic events. The platform checks also
read the recorded executions of those examples.

## X31 orders and audit boundaries in EN 0.9.18

Run [the order check](en-0.9.18/check_X31_orders.py) from the repository root.
The [guide](en-0.9.18/README.md) explains the scope of H2 and the exact
savings for each relative position of D. All EN 0.9.17 checks remain applicable.

## Linked changes, cycle constructions and X31 in EN 0.9.17

Run [`python checks/en-0.9.17/verify.py`](en-0.9.17/verify.py) at the repository
root. The [guide](en-0.9.17/README.md) describes the constructions for Lemma 8
and Theorem 7D, the four witnesses and two incidence tests for Theorem 7E,
and the independent calculation of costs in [X31](../experiments/citations-on-ztes/README.md).
The full argument at U = 8 appears in [companion §S5.5](../supplement/README.md).
The X31 check reads the stored records. To run the payment systems and check
replay on ZTES Minimal, use `python experiments/citations-on-ztes/run.py --check`.

## Local witnesses and fixed branches in EN 0.9.16

Run [`python checks/en-0.9.16/verify.py`](en-0.9.16/verify.py) from the repository
root. The [guide](en-0.9.16/README.md) explains how local witnesses can settle
the audit while the projection in Appendix A.7.3 fails. It also compares
the two rules for XYZ (§9.2) and checks the scope of the cost shift in Lemma 7.
See the [verification record](VERIFICATION.md) for the counts.

## Scope of H2 in EN 0.9.15

Run [`python checks/en-0.9.15/verify.py`](en-0.9.15/verify.py) from the repository
root. The [guide](en-0.9.15/README.md) compares the seven- and thirteen-event
constructions of Theorem 7′(i) under H2 with the costs on a restricted family of
cuts. It also covers the governance adjustment of Lemma 7, the choice of boundary
signs and the difference between a disclosed comparison and what it implies.
For the [settlement on ZTES](../experiments/settlement-on-ztes/README.md), the
program compares the permitted cuts with the recorded executions. To repeat the
executions themselves, run `python experiments/settlement-on-ztes/run.py --check` with
the [specified ZTES version](../README.md#run-it).

## Small examples

`python checks/examples/article.py` prints the costs and the shortest messages of the small examples in §§4.3, 5.1,
6.1, 7.3, 7.5 and A.7.3 of the article. With `--check` it compares them with the [stored table](examples/article.txt).
`python checks/examples/notes.py` does the same for the [notes to the proofs](../elaborations/proof-notes.md)
([table](examples/notes.txt)), and `python checks/examples/changing_rule.py` tests Lemma 7 on changing rules
([table](examples/changing_rule.txt)). `python checks/examples/appendix.py` builds the constructions of Appendix A from their
wording, finds all shortest certificates and compares the costs with the proofs ([table](examples/appendix.txt)). `python checks/examples/table6.py` derives
Table 6 from the stored executions on ZTES Minimal ([X29](../experiments/consent-on-ztes/README.md), [X30](../experiments/settlement-on-ztes/README.md),
[X31](../experiments/citations-on-ztes/README.md) and the [second transfer](../elaborations/09-executed-on-ztes.md)) and from the recorded Fabric ledgers with [study X28](../experiments/fabric-read-set/README.md).
It compares costs where both platforms supplied measurements. The [table](examples/table6.txt) uses dashes for unavailable Fabric measurements in X31.

## English manuscript EN 0.9.2

Run `python checks/en-0.9.2/verify.py` from the repository root with Python 3.10
or later and assertions enabled. Read the [new guide](en-0.9.2/README.md)
for its JSON summary and CSV of the 81 families, and the
[fixed-branch comparison](en-0.9.2/fixed-branch.md) for the precise scope.
The two new reports supplement the full checks below.

## English manuscript EN 0.9

The [verification guide](en-0.9/README.md) gives the precise domains, controls and
reference files. Run these commands at the repository root with Python 3.10 or later
and assertions enabled. The finite suite uses only the standard library.

```bash
python checks/en-0.9/verify.py --interval
python checks/en-0.9/verify.py profiles criterion profile_realizations
python checks/en-0.9/verify.py
```

The first command runs eight tests for [Theorem 7C and Lemma 6](../elaborations/full-interval.md).
The second checks the [joint-profile note](../supplement/profiles.md). The third
runs all 23 programs and compares 27 outputs with the stored references. The
[validation record](VERIFICATION.md) covers this suite, the original checks,
the recorded ledgers and the executable studies. The [manuscript map](../PAPER.md)
connects each part to the English article and its technical companion.

## Earlier supplements and reviews

The tables below use statement numbers, which have not changed, and the numbers of the
[elaborations](../elaborations/README.md). [`LEGACY-NUMBERS.md`](../LEGACY-NUMBERS.md) translates the section and
table numbers inside the archived programs.

The original twelve programs and their outputs are in [`supplement-v1.25/`](supplement-v1.25),
taken from `Admission_Semantics_M2M_Blockchain_v1.25_provera.zip` (SHA-256
`e19b2bca83a2cc99c50f5ce0a44f5aa6cc99964f5be914a7b8a1611a2ba7025b`).
That directory has its own `SHA256SUMS` and [README](supplement-v1.25/README.md). The guide and the
messages of `bounds.py` and `extensions.py` were later translated from Serbian; no computation and no
stored result changed. The [glossary](#glossary) explains the original labels of files and columns.

Manuscript version 1.26 uses the same twelve programs and adds statements that came from its internal
review: Lemma 5, Propositions 8′, 9′ and 10′, and a construction of linear size for Theorem 7. Three
independent programs of that review check them; they are in [`review-v1.25/`](review-v1.25), with unchanged
programs and tables, their own `SHA256SUMS` and their [README](review-v1.25/README.md) ([below](#checks-of-the-statements-added-in-manuscript-126)).

Manuscript version 1.31 adds Theorems 8 and 9 and Propositions 12–15, on complexity, purpose limitation
and three extensions of the model; [`review-v1.31/`](review-v1.31/README.md) checks them on small cases
with one program of its own. Version 1.35 adds Proposition 7′ and strengthens Theorems 8(a) and 9;
[`review-v1.35/`](review-v1.35/README.md) checks them. Version 1.36 adds Proposition 12′ and a paragraph on
branches; [`review-v1.36/`](review-v1.36/README.md) checks them. Version 1.38 changes the assumptions of Theorem 9 and
the wording around Theorem 8(c) and Proposition 12(b); [`review-v1.38/`](review-v1.38/README.md) checks the reasons.

## Run it

The following commands run the original supplement and its review separately from
the English checks above. Twelve programs use only the Python standard library.
Three more run systems from a checkout of ZTES Minimal 0.1.5.

```bash
python checks/run.py                    # the twelve programs that need only Python 3.10+

git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python checks/run.py --ztes .ztes-minimal   # all fifteen
```

[`run.py`](run.py) checks the digests, copies the supplement to a temporary directory, runs each
program there with the options of its README and compares each output with the stored one: the
JSON of seven programs must equal the stored file, and the other five compare every table
themselves and stop at the first difference. Nothing in the repository is written. To run one
program by hand, unpack the supplement anywhere and follow its README, for example
`python -I -B bounds.py --compare .`.

## The programs

| Program | What it checks | Statements; elaborations | Compared with |
|---|---|---|---|
| `verify.py` | generates the 355 orders of the payment model, computes verdicts, cuts and minimal costs, and checks the formulas by enumeration | the payment model; [1](../elaborations/01-payment-model.md)–[3](../elaborations/03-additional-knowledge.md) | `results.json` |
| `audit.py` | builds the orders by another procedure; Theorem 3 for every strict partial order on five labeled elements, Lemma 3 for every order on four | Theorem 3, Lemma 3; 1–3, [6](../elaborations/06-least-proof-and-criteria.md) | `audit-results.json` |
| `criteria.py` | whether two goals have the same sufficient sets of confirmations; the adjacent-swap and parity criteria; renewal of consent | Propositions 1–2; 2, [4](../elaborations/04-renewal-of-consent.md)–6 | `criteria-results.json`, `ciljevi.csv`, `zamene.csv`, `obnova.csv` |
| `evidence.py` | orders built as intersections of complete rows; direct sources, arbitrary supplements, renewal under a change of rule | Theorem 2, Propositions 1–4; 4–6 | `evidence-results.json` |
| `extensions.py` | monotone rules, equal families of certificates for any choice of sources, the cost of supplementing a given certificate | Corollary 2, Lemma 4, Propositions 5–6; 4–6 | `extensions-results.json`, `politike.csv`, `dokazi_011.csv` |
| `bounds.py` | the sharp bounds (5) of the two-step cost and construction (6) | Theorem 4; 4, 6, [7](../elaborations/07-two-step-cost.md) | `bounds-results.json`, `dopune.csv` |
| `sharpness.py` | the cost of choosing the initial message, the sharp bounds and the bounds after an independent confirmation of admission | Proposition 7, Theorems 4–6; 7 | `sharpness-results.json`, `konstrukcije.csv`, `trojke.csv`, `prihvaceni.csv` |
| `joint_prices.py` | which least and greatest total costs occur together; one unavailable governance comparison | Theorem 5, Proposition 8; 7 | `nove_provere/` |
| `cost_sets.py` | the number of shortest messages by cost, and which sets of total costs one order and one rule can have | Proposition 9, Theorem 7; 7, [8](../elaborations/08-sets-of-costs.md) | `skupovi/` |
| `ztes_m2m.py` | the second transfer of `payment` in 168 orders and ten prefixes of `passage/snapshot`, executed on ZTES Minimal | the experiments; [9](../elaborations/09-executed-on-ztes.md) | `ztes_podaci/` |
| `ztes_order.py` | the same with the visibility of the order varied, and 136 orders under a rule of the scheduler | the experiments; 9 | `nove_provere/` |
| `cut_families.py` | which families of cuts force an unavoidable excess for the second transfer | Proposition 10; 9 | `porodice/` |

The first nine need only the standard library of Python 3.10 or later. The last three execute the
systems `payment` and `passage/snapshot` and need an unmodified checkout of ZTES Minimal at release
0.1.5 (revision `f322459a`) with NumPy; they also check the published digests of its experiments
`inheritance` and `passage`.

## Checks of the statements added in manuscript 1.26

| Program | What it checks | Statements; elaborations | Compared with |
|---|---|---|---|
| `audit7.py` | both constructions of Theorem 7 and the construction of linear size for all 629 choices (a, b, d, E) up to b = 6 (283 up to b = 5); 675,452 initial cuts of construction (ii); 212 small systems searched directly, with 51,731 ideals and 192,626 sets of signs; the costs when the comparison of G is available | Theorem 7, the remark on the linear construction, Proposition 8′; 8 | `test/T7.csv`, `test/T7_ideals.csv`; with `--paper`, also `skupovi/` of the supplement |
| `audit9.py` | Proposition 9 on every naturally labelled order of up to four points: 739,073 groups and 49,374,969 weighted equivalents, reproducing the 28,149 cases of the supplement; the sharpness of Proposition 9′ on chains up to U = 9 | Proposition 9, Lemma 5, Proposition 9′; 8 | `test/T9.csv`, `test/T9_two_max.csv` |
| `audit10.py` | the 168 and 136 orders of the second transfer, the classification 146 + 44 + 2 of the 192 pairs, and the criterion and counting formulas for n = 1 to 7 positions (145,636 pairs) | Propositions 10 and 10′; 9 | `test/T10_counts.csv`, `test/T10_grid.csv` |

The three programs use only the standard library and import nothing from the supplement or from ZTES
Minimal. `run.py` runs each with a new output folder and `--paper` pointing at the copy of the
supplement, and requires its six tables to equal the stored ones byte for byte.

## The results in brief

* **Verdict and basis.** Of 355 partial orders of the payment model, 74 accept the instruction for 30 in every
  completion, 81 reject it in every completion and 200 depend on the order; in 15 of the 74 the
  activation stays undetermined. Over 997 pairs of an order and a realized cut and
  15,952 choices of confirmations, the basis B needs strictly more comparisons than the verdict
  in 226 pairs; of the 475 accepted pairs, an independent confirmation of admission lowers the cost
  of B in 201.
* **The adjacent-swap criterion.** Of 2,840 pairs of an order and a rule, 2,232 meet it; the tests of
  adjacent swaps, of parity and of all sufficient sets agree on every pair.
* **Total costs.** All 182 admissible quintuples (a, b, d, L, U) up to b = 5 are realized (56 triples,
  the zero triple included). Of the 283 sets (a, b, d, E) up to b = 5, 101 have a gap and 182 do not.
  Proposition 9, on direct sources with local witnesses, holds on 28,149 finite cases and on chains up
  to U = 8, where every count of shortest messages equals its binomial coefficient. With one
  governance comparison unavailable the greatest total cost is 2b; with it available both extremes are
  b + 1 for b ≥ 2.
* **On ZTES Minimal.** The second transfer of `payment` is accepted in 100 of 168 orders, which fall
  into six cuts; a rule of the scheduler leaves 136 orders; `passage/snapshot` is executed at 46
  placements of the passage, ten of them in the primary series. Of the 192 pairs of a nonempty
  subfamily of the six cuts and its actual cut, two force a total cost above b.

* **The statements of manuscript 1.26.** When two shortest messages have the greatest cost, at
  least 3·2^(U−1) shortest messages are needed, and the bound is attained (Proposition 9′). The criterion
  for an unavoidable excess holds for any number n of positions of the decision; for n = 3 it gives 2
  and 46 pairs, as for the second transfer, and for n = 4, 36 and 320 of 1,024 (Proposition 10′).

The enumerations check the model and the constructions; the statements for every finite order rest on
the proofs in the article and its companion. The numbers do not measure throughput, the cost of a transaction or the
reliability of a network.

The data of the two experiments are also reached, independently, by the registered study
[X4](../experiments/order-evidence/README.md), with the same orders, placements and costs.

## Glossary

**Events and rules.** `G` activates rule d2, `H` replaces it with d3; `A` grants consent and `B`
revokes it (Ā in the article; in the experiments marked 011, `C` renews consent, A′ in the article); `D` is the evaluated
attempt; `X` and `Y` form the control stream. `d1` accepts the instruction for 30, `d2` requires consent,
`d3` stops the debit. `Q` is the pair of activation and verdict, `B` the activation with the prefixes
it requires, `F` the verdict, `g` the activation. A relation written `GD` means G before D; an order
written `AGDHB` reads left to right; a cut written `AG` is the set {A, G}; `∅` is the empty set.

**Folders.** `nove_provere` new checks · `porodice` families · `skupovi` sets · `ztes_podaci` data from ZTES.

**Files.** `ciljevi` goals · `dokazi` certificates · `dopune` supplements · `konstrukcije` constructions ·
`kontrolni_tok` control stream · `lema3` Lemma 3 · `obnova` renewal · `politike` rules · `preseci` cuts
· `prihvaceni` admitted · `svedoci` witnesses · `trojke` triples · `vreme` time · `zamene` swaps ·
`cene_prenosa` costs of the transfer · `provera_prenosa` check of the transfer · `sve_potporodice` all
subfamilies · `vracanje` reinstatement · `parovi_granica` pairs of bounds · `upravljanje` governance ·
`brojevi` counts · `jedan_znak` one sign · `lanci` chains · `monotono` monotone · `primer` example ·
`neposredni` direct · `petorke` quintuples · `pomocni` auxiliary · `praznina` gap · `kontrola` control ·
`ponovljeni_rasporedi` repeated schedules.

**Columns.** `broj_poretka` number of the order · `poznate_veze` known relations · `presek` cut ·
`aktivacija` activation · `verzija` version · `saglasnost` consent · `ishod` outcome · `c_F`, `c_g`,
`c_Q`, `c_B` least costs · `minimum_F`, `minimum_B` least costs · `uz_prihvatanje` given admission ·
`broj_dovoljnih` number of sufficient sets · `isti_dovoljni` the same sufficient sets · `isti_minimumi`
the same least costs · `direktne_potvrde` direct confirmations · `optimalni_skupovi` optimal sets ·
`razlika_cena` difference of costs · `najkraci` minimum certificates · `neki`/`svaki_najkraci_Q_sadrzi_C`
some/every minimum certificate for Q contains C · `P_plus` P⁺ · `H2_prim` H2′ · `bez_svedoka` without a witness
· `cena_pokrivanja` cost by covering · `stvarni_minimum` true minimum · `jednake_cene` equal costs ·
`protivprimer` counterexample · `ogled` experiment · `red` row · `potvrdjene_veze` confirmed relations ·
`dovoljno_Q`, `dovoljno_B` sufficient for Q, for B · `granica` boundary · `pokriveno` covered ·
`H2_lokalno` local H2′ · `p` the rule, 0, 1, 2 for d1, d2, d3 · `g_nepoznato` activation unknown ·
`ostatak_posle_poznatog_Q` remainder once Q is known · `broj_dostiznih_duzina` number of reachable
lengths (m) · `prvi`/`drugi_red` first/second row · `prva`/`druga_verzija` first/second version ·
`ishod_u_oba_reda` outcome in both rows · `vreme_dogadjaja` time of the event · `vreme_upisa` time of
recording · `rok` deadline · `par_od`, `par_do` pair from, to · `odgovor_tacan` answer from the exact
time · `odgovori_par` answers from the pair · `odgovori_sve` answers from all values ·
`odgovor_predikat` answer from the predicate t ≤ 100 · `redova` rows · `uslov_zamene` the swap
condition · `paritet` parity · `spornih_zamena` disputed swaps. Labels in English (`a`, `b`, `d`,
`delta`, `nQ`, `nB`, `r_min`, `K_max`, …) are explained in the README of the supplement.
