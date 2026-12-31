# Finite checks

The article and its companion prove the general results. The programs here test the statements on finite cases, build the
constructions from their wording and compare them with independently computed certificates. They recompute every stored
number and stop at the first difference. The [validation record](VERIFICATION.md) states which cases were covered.

## Run them

From the repository root, with Python 3.10 or later and assertions enabled:

```bash
python checks/verify.py            # all finite checks and the recorded Fabric ledgers, under a minute
python checks/verify.py --long     # also the two long suites, several minutes
python checks/verify.py --list     # the commands, without running them
```

Nothing in the repository is written. Every program can also be run by itself, as the guide in its folder explains.

## What each folder checks

| Folder | Subject | Statements |
|---|---|---|
| [`examples/`](examples/article.txt) | the small examples of the article and of the [notes to the proofs](../elaborations/proof-notes.md), the constructions of Appendix A, changing rules, purpose-limited messages, separate permissions and Table 6 | §§4.3, 5.1, 6.1, 6.2, 6.4, 7.3 and 7.5, Proposition 8″, Lemma 7, Appendix A, Table 6 |
| [`realizability/`](realizability/README.md) | what the event bounds owe to H2: seven and thirteen events, and seven without H2 | Theorem 7′(i), §§3.5 and 7.3, companion §S9.4 |
| [`local-witnesses/`](local-witnesses/README.md) | an audit settled by local witnesses alone, and one branch under two rules | §7.3, Appendix A.7.3, companion §§S9.2, S9.4 and S9.7 |
| [`linked-rules-and-cycles/`](linked-rules-and-cycles/README.md) | rule changes with known relations to data, cycle constructions, successive minima at U = 8 | Lemma 8, Theorems 7D and 7E |
| [`citation-savings/`](citation-savings/README.md) | the audit boundary at every cut of study X31 and the comparisons saved by citations | §9.2, companion §S3.8 |
| [`fixed-branch/`](fixed-branch/README.md) | the audit of one given certificate as [minimum disclosure after Li](fixed-branch/fixed-branch.md), and all nondecreasing rules on a six-event order | §§2.3, 5.3 and 10.2, companion §§S9.5 and S9.7 |
| [`complexity-and-extensions/`](complexity-and-extensions/README.md) | reductions, longer messages, weights, partially ordered histories, hidden contents | Theorems 8 and 9, Proposition 7′, companion Propositions 12–15 and 12′ |
| [`minima/`](minima/README.md) (long) | least numbers of events and messages, cycles, auxiliary signs and circuits: 23 programs | Theorems 7′–7C, 9(C) and 9′, Lemma 6, Proposition 9″ |
| [`supplement-v1.25/`](supplement-v1.25/README.md), [`review-v1.25/`](review-v1.25/README.md) (long) | the original supplement of the article and its independent review, unchanged: 15 programs, run by [`run.py`](run.py) | Theorems 1–7, Propositions 1–10′ |

[`runs/`](runs) holds transcripts of an earlier complete run. The transcripts name some folders as they were called then;
[`LEGACY-NUMBERS.md`](../LEGACY-NUMBERS.md#folders) translates the names.

### The examples folder

| Program | What it recomputes | Table |
|---|---|---|
| [`article.py`](examples/article.py) | costs and shortest messages of the small examples in the article | [table](examples/article.txt) |
| [`notes.py`](examples/notes.py) | the numbered examples of the notes to the proofs | [table](examples/notes.txt) |
| [`appendix.py`](examples/appendix.py) | the constructions of Appendix A, built from their wording | [table](examples/appendix.txt) |
| [`changing_rule.py`](examples/changing_rule.py) | Lemma 7, and a case in which a known relation makes it fail | [table](examples/changing_rule.txt) |
| [`purpose.py`](examples/purpose.py) | the total of a shortest message that reveals nothing beyond the decision (§6.2) | [table](examples/purpose.txt) |
| [`two_horizons.py`](examples/two_horizons.py) | Proposition 8″: a partner and an auditor with different permissions, audits of a part of the basis, messages limited to the decision (§6.4) | [table](examples/two_horizons.txt) |
| [`table6.py`](examples/table6.py) | Table 6, from the stored executions on ZTES Minimal ([X29](../experiments/consent-on-ztes/README.md), [X30](../experiments/settlement-on-ztes/README.md), [X31](../experiments/citations-on-ztes/README.md) and the [second transfer](../elaborations/09-executed-on-ztes.md)) and the recorded Fabric ledgers ([X28](../experiments/fabric-read-set/README.md)) | [table](examples/table6.txt) |

Each accepts `--check` to compare its output with the table.

## The original supplement

The twelve programs of [`supplement-v1.25/`](supplement-v1.25/README.md) and the three of
[`review-v1.25/`](review-v1.25/README.md) keep the names, words and numbers of the manuscript they were written for. The
supplement comes from `Admission_Semantics_M2M_Blockchain_v1.25_provera.zip` (SHA-256
`e19b2bca83a2cc99c50f5ce0a44f5aa6cc99964f5be914a7b8a1611a2ba7025b`). Each folder has its own `SHA256SUMS`. Statement numbers have not changed since. The guide and the messages of `bounds.py` and
`extensions.py` were later translated from Serbian; no computation and no stored result changed.

```bash
python checks/run.py                       # twelve programs, Python only
python checks/run.py --ztes .ztes-minimal  # all fifteen; see "Run it" in the README for the checkout
python checks/run.py --only bounds audit7  # single programs
```

[`run.py`](run.py) checks the digests, copies both folders to a temporary directory, runs each program there and compares
its output with the stored one.

### The twelve programs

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

### The three programs of the review

| Program | What it checks | Statements; elaborations | Compared with |
|---|---|---|---|
| `audit7.py` | both constructions of Theorem 7 and the construction of linear size for all 629 choices (a, b, d, E) up to b = 6 (283 up to b = 5); 675,452 initial cuts of construction (ii); 212 small systems searched directly, with 51,731 ideals and 192,626 sets of signs; the costs when the comparison of G is available | Theorem 7, the remark on the linear construction, Proposition 8′; 8 | `test/T7.csv`, `test/T7_ideals.csv`; with `--paper`, also `skupovi/` of the supplement |
| `audit9.py` | Proposition 9 on every naturally labelled order of up to four points: 739,073 groups and 49,374,969 weighted equivalents, reproducing the 28,149 cases of the supplement; the sharpness of Proposition 9′ on chains up to U = 9 | Proposition 9, Lemma 5, Proposition 9′; 8 | `test/T9.csv`, `test/T9_two_max.csv` |
| `audit10.py` | the 168 and 136 orders of the second transfer, the classification 146 + 44 + 2 of the 192 pairs, and the criterion and counting formulas for n = 1 to 7 positions (145,636 pairs) | Propositions 10 and 10′; 9 | `test/T10_counts.csv`, `test/T10_grid.csv` |

The three programs use only the standard library and import nothing from the supplement or from ZTES
Minimal. `run.py` runs each with a new output folder and `--paper` pointing at the copy of the
supplement, and requires its six tables to equal the stored ones byte for byte.

### Results in brief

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

* **The review.** When two shortest messages have the greatest cost, at
  least 3·2^(U−1) shortest messages are needed, and the bound is attained (Proposition 9′). The criterion
  for an unavoidable excess holds for any number n of positions of the decision; for n = 3 it gives 2
  and 46 pairs, as for the second transfer, and for n = 4, 36 and 320 of 1,024 (Proposition 10′).

The enumerations check the model and the constructions; the statements for every finite order rest on
the proofs in the article and its companion. The numbers do not measure throughput, the cost of a transaction or the
reliability of a network.

The data of the two experiments are also reached, independently, by the registered study
[X4](../experiments/order-evidence/README.md), with the same orders, placements and costs.

## Glossary

The archived programs and tables keep their original labels, some of them Serbian.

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
