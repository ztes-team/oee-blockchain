# OEE and ZTES for settling a charge between machines

The experiment asks whether the recipient of a shipment can detect an error in a temperature report. All data are
synthetic. It uses the ZTES MemoryStore, without physical devices, a network, a transfer of funds or changes to the
original repository. A proposal for using Fabric is described in a separate document and is not part of this
experiment. The guide was written in Serbian and is given here in English.

## Contents

- `probe_m2m.py` runs 18 trials with the order of arrival changed and eight control cases. The extension that checks the
  maximum is the function `extended_executor`.
- `results.json` holds the totals in `counts`, the trials in `permutations` and the controls in `additional_cases`.
  `invocation_log` follows selected calls, including refusals and waits.
- `records.json.gz` holds the admitted events and specifications of all 26 runs. The key of each history is the
  `record_id` of the results. Refused proposals and calls without a proposal do not enter the history.

The original package also held `M2M-ZTES-analiza.docx`, with findings, sources and a proposal for a comparative
experiment. That document is not in this repository.

## Reproducing the experiment

Checked with Python 3.12. Use a trusted local copy of
[ZTES Minimal, revision bc3c7a92](https://github.com/ztes-team/ztes-minimal/tree/bc3c7a92cf46315dbb220aa35871d68843e842f5).
Place it in this folder under the name `ztes-minimal`, or adjust the paths. The script names the reference revision and
does not check the version of the copy. For a Git copy, check that `git -C ./ztes-minimal rev-parse HEAD` returns
`bc3c7a92cf46315dbb220aa35871d68843e842f5` and that the sources have not been changed.

Open this folder in a new PowerShell window and run the following command with new names for the output files.

```powershell
python -I -B ./probe_m2m.py ./ztes-minimal new-records.json.gz | Out-File -Encoding utf8 -FilePath new-results.json
```

To check the stored histories with the original tool and to run the 15 tests of the example, run the following commands
from the same folder. The check uses the specifications in the histories. Check only records from a trusted source.

```powershell
Set-Location -LiteralPath ./ztes-minimal
$env:PYTHONPATH = (Get-Location).Path
python -B examples/computability/structural-memoization/experiment.py --verify ../records.json.gz
python -B -m unittest discover -s examples/computability/structural-memoization -v
```

To check a repeated experiment, replace `../records.json.gz` with `../new-records.json.gz`. Expect 26 messages
"full replay OK". Compare the content of the JSON records, whatever the compression.

## Reading the results

For item B the samples 1, 2 and 3 are 6, 12 and 7 °C. A trial changes only the order of their arrival. With a valid
warranty, a proper calibration and a finding of the quality service, a value above 8 °C allows a credit of 65 units of
account. The threshold and the amounts serve only this example.

| Way of entry | Credited | Waiting for the diagnosis | R2 check succeeds |
| --- | --- | --- | --- |
| `direct` | 2/6 | 4/6 | 6/6 |
| `gateway_only` | 6/6 | 0/6 | 6/6 |
| `checked_window` | 6/6 | 0/6 | 6/6 |

The first variant deliberately sends several measurements to a place meant for one piece of evidence. The second sends
only the correct maximum. The third keeps three samples with different sequence numbers and checks the maximum
separately. In four trials of the first row the system never reached the decision on the charge.

**Key control.** Compare `gateway_only_123` and `nominal_wrong_unchecked`. In the second the measurements are 6, 7 and
7 °C. The gateway reports 12 °C in both, and the separate finding of the quality service is deliberately left the same.
The two histories of admitted events are identical. In `nominal_wrong_checked` the check of the original samples refuses
the report of 12 °C and nothing is posted. In `excluded` the proposal for the settlement exists and the terms of the
warranty exclude it.

**Limits.** The extension covers one shipment, one device, one interval and three sequence numbers known in advance. R2
checks the decision against the available data and rules. An application would still need the authenticity of the
measurements, the closing of the interval, work under concurrent requests and the confirmation of a network. These
trials say nothing about the reliability of a physical device or the speed of a blockchain.
