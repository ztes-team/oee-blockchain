# Systems

The two systems that the [order-evidence study](../experiments/order-evidence/README.md) executes,
copied unchanged from release 0.1.5 of ZTES Minimal (https://doi.org/10.5281/zenodo.25577484,
revision `f322459a`), at the same paths:

* [`payment`](payment/DESIGN.md): three payments of 50 from a to b, a fraud check, an authorized
  override and a protective refusal; equal payloads with different grounds;
* [`passage/snapshot`](passage/snapshot/DESIGN.md): four members report presence, a merge records
  who is present after each round, and a passage passes at the first complete round.

[`SHA256SUMS.txt`](SHA256SUMS.txt) lists the digest of every file; `tests/test_examples.py` checks
them, runs each system to the end stated in its `system.json` and replays its record (R2).

```bash
python -m ztes run examples/payment
python -m ztes run examples/passage/snapshot
```
