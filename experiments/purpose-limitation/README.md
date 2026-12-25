# Purpose limitation and readiness for audit (X24)

*Elaboration 13 of the paper (§5.5). [All elaborations](../../elaborations/README.md).*

A verifier first asks for **Q**, the activation in force and the outcome, and may later ask for **B**, the
activation and the exact prefixes of the streams the contract names. A proof of Q that also proves B
makes the later audit free, but it discloses which consent act was in force, which the purpose Q does
not require. The data minimisation principle (GDPR, Art. 5(1)(b) and (c)) and readiness for audit ask
for different first proofs. This study measures the conflict on the 170 pairs of
[Elaboration 4](../../elaborations/04-renewal-of-consent.md), the only pairs of the payment model in which a proof of Q can leave B open.

- [`DESIGN.md`](DESIGN.md): the definitions and the predictions P1–P5, registered before any code.
- [`run.py`](run.py): enumerates the 355 orders and their 997 cuts, computes for each pair a, b, d, the
  least size a⁰ of a proof of Q that leaves B open, the supplement of every shortest proof of Q and the
  cost of purpose limitation. Standard library only; it does not import the supplement, and compares
  its shortest proofs and categories with `checks/supplement-v1.25/dopune.csv` row by row.
- [`results.json`](results.json), [`pairs.csv`](pairs.csv): the results, one row for each of the 170 pairs.

```bash
python experiments/purpose-limitation/run.py --check     # computes everything again and compares (under 1 s)
```

## Results

All five predictions hold, and the shortest proofs and categories agree with the supplement on every
pair.

| Pairs (d = 1) | Shortest proofs of Q | a⁰ − a | Cost of purpose limitation |
|---|---|---|---|
| 104 | none discloses B | 0 | 0 |
| 60 | some disclose B, some do not | 0 | 1 |
| 6 | every one discloses B | 1 | 2 |

* **Complement (P2).** For every shortest proof S of Q, r(S) = 1 − [S discloses B]: the first proof is
  either within its purpose or ready for audit, never both. It discloses B exactly when it confirms the
  side of the renewal C.
* **The shortest proof is not the least disclosing one (P3).** In the six pairs (all with the actual cut
  {A, C, G} and G < C known) every shortest proof of Q confirms C < D, which also gives G < D. The proof
  that stays within its purpose confirms A < D and G < D instead: one comparison more.
* **The cost (P4).** If B is asked for later, keeping the first proof within its purpose costs nothing
  in 104 pairs, one comparison in 60 and two in 6.
* **No room elsewhere (P5).** In the other 827 pairs the value of Q fixes B, so every proof of Q proves B.

The disclosure is counted on the possible values of B in one model with d ≤ 1; it is not information
in bits and not an assessment of legal compliance.
