# Independent check of the review of M2M 1.25

Supplement to the internal review of Theorem 7 and Propositions 9 and 10 in manuscript version 1.25. The manuscript
and its own supplement are not part of this directory. `SHA256SUMS` lists the digests of the files here. The guide
was written in Serbian and is given here in English.

## Reproducing the check

Python 3.10 or later with the standard library is enough. The programs import nothing from the supplement of the
manuscript or from ZTES Minimal. Each program takes the name of a new output folder and, optionally, the path to the
root of the unpacked supplement `Admission_Semantics_M2M_Blockchain_v1.25_provera.zip`, stored here as
[`../supplement-v1.25`](../supplement-v1.25/README.md).

    python -I -B audit7.py t7 --paper ../supplement-v1.25
    python -I -B audit9.py t9 --paper ../supplement-v1.25
    python -I -B audit10.py t10 --paper ../supplement-v1.25

Without `--paper` the programs run on their own. With it they compare their results with the tables of the supplement
at the end. The output folder must be new, and its tables must equal those in `test/`. Exit status 0 and the printed
totals show success.

## What each program checks

- `audit7.py` checks both constructions of Theorem 7 and the linear variant of the review for all 629 choices
  (a, b, d, E) up to b = 6, 283 of them up to b = 5. For construction (ii) it examines 675,452 initial cuts. It
  searches 212 small systems directly, 119 original and 93 linear, with 51,731 ideals and 192,626 sets of signs. It also
  computes the costs when the sign of G is available. With `--paper` it compares the results with
  `skupovi/pomocni.csv` and `skupovi/monotono_G.csv`. Output: `T7.csv` and `T7_ideals.csv`.
- `audit9.py` checks Proposition 9 on all naturally labelled orders of up to four points, 739,073 groups and 49,374,969
  weighted equivalents in total, and reproduces the 28,149 cases of the paper. On chains up to U = 9 it checks the
  strengthening with two most expensive first proofs. With `--paper` it compares the results with
  `skupovi/neposredni.csv`. Output: `T9.csv` and `T9_two_max.csv`.
- `audit10.py` checks the 168 and 136 executions of the second transfer, the classification 146 + 44 + 2 of the 192 pairs
  and the general criterion for n from 1 to 7 positions, 145,636 pairs in total. It does not use ZTES. The schedule
  belongs to the knowledge of the recipient. Output: `T10_counts.csv` and `T10_grid.csv`.

## Record of the repeated runs

`final-test.json` records the successful repetition of all twelve original programs of the manuscript's supplement,
with ZTES Minimal v0.1.5 for the three that execute systems. `rerun-2026-12-25.txt` records a new run of the three
programs here after unpacking: exit status, output and the comparison of six tables with `test/`.

The finite checks exclude errors in the statements and constructions on all small cases. They do not replace the
proofs for arbitrary b. The additional results belong to the review and not to the manuscript.
