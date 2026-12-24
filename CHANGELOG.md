# Changelog

## Unreleased

* The base paper is cited by version 8 (all versions: https://doi.org/10.5281/zenodo.20474341), whose labels from version 7 are
  unchanged; the design of X4 records the change of citation under Changes.
* The order-evidence study, `experiments/order-evidence`, with `tests/test_order_evidence.py`. It was
  registered and first run in ZTES Minimal on 24 December 2026, as its study X4, and moved here the
  same day with its history. A verifier that holds the complete local streams of a record but not
  their order asks how many confirmations of order it needs for the outcome of one judgment and for
  the history it rests on. All 16 registered predictions hold, and the stored results are the same
  when computed again here.
* `examples/payment` and `examples/passage/snapshot`, copied unchanged from ZTES Minimal 0.1.5, with
  their digests in `examples/SHA256SUMS.txt` and `tests/test_examples.py`.
* ZTES Minimal is installed at the revision of release 0.1.5 (`requirements.txt`).
* README, citation metadata with the ZTES team as the author, licenses (MIT for code, CC BY 4.0 for
  records, results and documentation) and CI.
