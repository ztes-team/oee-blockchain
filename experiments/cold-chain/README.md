# The cold-chain probe: can the consignee detect an error in a temperature report?

**A sensor in a vehicle reports temperatures, a gateway attaches them to a shipment, and the systems
of the carrier and the consignee decide whether a compensation is due. When the gateway reports a
wrong maximum, a record that holds only the report admits it, and its replay agrees. Keeping the
samples themselves, with their sequence numbers, and checking the maximum against them refuses it.**

An exploratory probe, made by the authors of the paper alongside it. It is not one of the paper's
results and was not registered in advance. All data are synthetic. It runs case B of the
structural-memoization fixture of ZTES Minimal in the in-memory store, with no devices, network,
blockchain or transfer of funds, and changes nothing in ZTES Minimal: the extended system is a separate
set of recorded specifications. A comparative experiment on Hyperledger Fabric, proposed in the
authors' analysis, is not part of the probe.

## Run it

```bash
git clone https://github.com/ztes-team/ztes-minimal .ztes-minimal
git -C .ztes-minimal checkout f322459a95062d5c5587058584c4009d8eedc51f
python experiments/cold-chain/check.py --ztes .ztes-minimal    # a few seconds
```

[`check.py`](check.py) checks the digests, runs the probe again in a temporary directory, compares the
new results and records with the stored ones by content, and replays all 26 stored records with the
tool of ZTES Minimal (`experiment.py --verify`).

## The case

For case B the three samples are 6, 12 and 7 °C, and the probe changes only the order in which they
arrive. With a valid guarantee, a matching calibration and a finding of the quality service, a
temperature above 8 °C allows a settlement of 65 units: 45 from the carrier and 20 from the guarantor.
The threshold and the amounts are test data.

The temperatures reach the record in one of three ways:

* **`direct`** sends every measurement to the place meant for one piece of evidence, a mismatch made
  on purpose;
* **`gateway_only`** sends only the maximum, computed by the gateway;
* **`checked_window`** keeps the three samples, each with its own sequence number, in a lineage of its
  own (`sample`), and the criterion of the evidence admits the gateway's maximum only when the window
  is complete, no sample exceeds it and one sample equals it.

| Mode | Settled | Waiting for diagnosis | Replay (R2) |
|---|---|---|---|
| `direct` | 2/6 | 4/6 | 6/6 |
| `gateway_only` | 6/6 | 0/6 | 6/6 |
| `checked_window` | 6/6 | 0/6 | 6/6 |

Under `direct` the first measurement takes the place of the evidence and the later ones are refused;
in the four orders that do not begin with 12 °C the diagnosis never comes and no settlement is reached.

## The key control

Compare `gateway_only_123` with `nominal_wrong_unchecked`. In the second the measurements are 6, 7
and 7 °C, yet the gateway reports 12 °C in both, and the separate finding of the quality service is
left the same on purpose. **The two records of admitted events are identical**, and both replay. In
`nominal_wrong_checked` the check against the samples refuses the report of 12 °C, and nothing is
posted. The error can run the other way: in `unverified_low_summary` the gateway reports 7 °C although
12 °C was measured, the report is admitted and the compensation due never comes; in
`checked_low_summary` the same report is refused. In `excluded` a settlement is proposed, but the terms
of the guarantee exclude it.

| Control | Mode | Readings, °C | Reported maximum | Diagnosis | Settlement |
|---|---|---|---|---|---|
| `duplicate_and_delay` | checked | 6, 12, 7 | 12 | admitted after a late calibration | 65 units |
| `excluded` | checked | 6, 12, 7 | 12 | admitted | refused by the guarantee |
| `unverified_low_summary` | gateway | 6, 12, 7 | 7 | waits | not invoked |
| `checked_low_summary` | checked | 6, 12, 7 | 7 (refused) | waits | not invoked |
| `checked_high_summary` | checked | 6, 12, 7 | 14 (refused) | waits | not invoked |
| `nominal_correct` | checked | 6, 7, 7 | 7 | waits | not invoked |
| `nominal_wrong_unchecked` | gateway | 6, 7, 7 | 12 | admitted | 65 units |
| `nominal_wrong_checked` | checked | 6, 7, 7 | 12 (refused) | waits | not invoked |

`duplicate_and_delay` also sends the same packet twice, a reading from another device, a premature
maximum and a diagnosis before the window is complete: the first three are refused, the diagnosis
waits, and a second settlement waits after the first.

## What it shows, and its limits

The record keeps what was admitted, and R2 replays the judgments on what the record holds: it shows
that each decision follows from the data and rules that were available, not that the data were true.
Whether a wrong summary is caught depends on what the contract makes the record keep. The extension
covers one shipment, one device, one interval and three sequence numbers known in advance. An
application would still need the authenticity of the measurements, the closing of the interval, work
under concurrent requests and the confirmation of a network. The probe says nothing about the
reliability of a physical device or the speed of a blockchain.

## Files

| Path | Contents |
|---|---|
| [`probe/probe_m2m.py`](probe/probe_m2m.py) | the probe: 18 runs with the order of arrival changed, 8 control cases; the extension is the function `extended_executor` |
| `probe/results.json` | `counts` per mode, the runs in `permutations`, the controls in `additional_cases`; `invocation_log` lists the calls, with refusals and waits |
| `probe/records.json.gz` | the admitted events and specifications of all 26 runs, keyed by `record_id`; refused proposals and calls without a proposal are not in a history |
| [`probe/README.md`](probe/README.md) | the authors' description, in Serbian |
| `probe/SHA256SUMS` | digests of the four files |
| [`check.py`](check.py) | the driver above |

The probe names ZTES Minimal revision `bc3c7a92`, seven commits before release 0.1.5. Nothing in the
substrate (`ztes/`) or in the structural-memoization example changed between the two, and on 0.1.5 the
probe gives the same results and records; this repository therefore pins 0.1.5, like its other parts.
