# Purpose limitation and readiness for audit (X24)

*Elaboration 13, behind §10.3 of the article and companion §S5.3. [All elaborations](../../elaborations/README.md).*

A verifier first asks for **Q**, the activation in force and the verdict, and may later ask for **B**, the
activation and the exact prefixes of the streams the contract requires. A certificate for Q that also establishes B
makes the later audit free, but it discloses which consent record was in force, which the purpose Q does
not require. Purpose limitation and data minimization (GDPR, Art. 5(1)(b) and (c)) and readiness for audit ask
for different initial messages. This study measures the conflict on the 170 pairs of
[Elaboration 4](../../elaborations/04-renewal-of-consent.md), the only pairs of the payment model in which a certificate for Q can leave B open. The letters are those of the
article: A′ is the renewal, which the data call C.

- [`DESIGN.md`](DESIGN.md): the definitions and the predictions P1–P5, registered before any code.
- [`run.py`](run.py): enumerates the 355 orders and their 997 cuts, computes for each pair a, b, d, the
  minimum size a⁰ of a certificate for Q that leaves B open, the supplement of every minimum certificate for Q and the
  cost of purpose limitation. Standard library only; it does not import the supplement, and compares
  its minimum certificates and categories with `checks/supplement-v1.25/dopune.csv` row by row.
- [`results.json`](results.json), [`pairs.csv`](pairs.csv): the results, one row for each of the 170 pairs.

```bash
python experiments/purpose-limitation/run.py --check     # computes everything again and compares (under 1 s)
```

## Results

All five predictions hold, and the minimum certificates and categories agree with the supplement on every
pair.

| Pairs (d = 1) | Minimum certificates for Q | a⁰ − a | Cost of purpose limitation |
|---|---|---|---|
| 104 | none discloses B | 0 | 0 |
| 60 | some disclose B, some do not | 0 | 1 |
| 6 | every one discloses B | 1 | 2 |

* **Complement (P2).** For every minimum certificate S for Q, r(S) = 1 − [S discloses B]: the initial message is
  either purpose-limited or audit-ready, never both. It discloses B exactly when it confirms the
  side of the renewal A′.
* **The shortest message is not the least disclosing one (P3).** In the six pairs (all with the actual cut
  {G, A, A′} and G < A′ known) every minimum certificate for Q confirms A′ < D, which also gives G < D. The
  purpose-limited certificate confirms A < D and G < D instead: one comparison more.
* **The cost (P4).** If B is asked for later, a purpose-limited initial message costs nothing more
  in 104 pairs, one comparison in 60 and two in 6.
* **No room elsewhere (P5).** In the other 827 pairs the value of Q fixes B, so every certificate for Q establishes B.

The disclosure is counted on the possible values of B in one model with d ≤ 1; it is not information
in bits and not an assessment of legal compliance.
