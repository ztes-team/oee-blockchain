# Consent under a changing rule, executed on ZTES Minimal (X29)

*Elaboration 16, behind companion §S2.6. [All elaborations](../../elaborations/README.md).*

The companion counts, by enumeration in a finite model, how many comparisons certify the decision Q
and the historical basis B of a payment when the rule changes and consent is revoked or renewed. This study
executes the same contract on ZTES Minimal in every order and obtains the counts from the executed records.
Before it, the renewal of consent had been executed on Hyperledger Fabric only, in two cases.

- [`DESIGN.md`](DESIGN.md): the executions, what is read from a record, and the expected values, all of them
  known from the finite checks.
- [`systems/consent-renewal`](../../systems/consent-renewal/DESIGN.md): the system, with the three versions of
  the rule and the registry of consents.
- [`run.py`](run.py): the executions and the counts; [`results.json`](results.json),
  [`runs.csv`](runs.csv): the summary and one row for each execution.

```bash
python experiments/consent-on-ztes/run.py --check      # executes everything again and compares (about 2 s)
python -m ztes run systems/consent-renewal              # one run on the system's own agenda
```

## Results

All six expected values hold in the 69 executions; every record is replayed by R2.

* **Every order is realizable.** In each of the 30 orders of each registry the consent records and the two changes of the
  rule are admitted with the same contents, wherever D stands. H2 holds here by execution, not by assumption.
* **The contract is read from the declarations.** The basis contains the streams that the active criterion
  names as its inputs: the registry of consents under d₂, and not under d₁ or d₃.
* **The counts of the companion follow from the records.** With the values of Q and B read from the 30 records, the
  355 partial orders and 997 pairs give the minima of companion Table S6 for both goals (179, 574, 188, 52, 4 for
  revocation). For renewal d = 1 in 170 pairs, and the supplement of a minimum certificate for Q is always one in
  104, depends on the certificate in 60 and is always zero in 6 (Table S7).
* **The three small variants** of [Elaboration 4](../../elaborations/04-renewal-of-consent.md) with d₂ in force
  throughout give the same minima.

The study repeats known results by execution on a second path. It does not measure frequencies in real
payments.
