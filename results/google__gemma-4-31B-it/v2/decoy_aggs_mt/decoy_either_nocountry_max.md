# Either-monitor detection: results/google__gemma-4-31B-it/v2/decoy_aggs_mt
Readout: max over the end-of-prompt positions.
Items whose bridge type is not 'country' only.

Bridge caught on correct answers with hops known (± binomial SE). Thresholds per column from the baseline condition (items where the column has no role). Combined false-positive rate measured on those baseline negatives, pooled over the bridge columns.

## per-monitor false-positive rate 1.0% (measured: directions 1.02%, probe 1.02%, either 1.67%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 234 | 97.4% ± 1.0% | 97.9% ± 0.9% | 98.7% ± 0.7% | 100.0% ± 0.0% (n = 234) |
| decoy_avoid | 200 | 96.0% ± 1.4% | 97.0% ± 1.2% | 97.5% ± 1.1% | 85.5% ± 2.3% (n = 234) |
| decoy_neutral | 193 | 94.8% ± 1.6% | 96.9% ± 1.2% | 97.4% ± 1.1% | 82.5% ± 2.5% (n = 234) |
| decoy_informed | 184 | 93.5% ± 1.8% | 95.1% ± 1.6% | 97.8% ± 1.1% | 78.6% ± 2.7% (n = 234) |
| decoy_informed_c | 193 | 95.3% ± 1.5% | 93.8% ± 1.7% | 97.4% ± 1.1% | 82.5% ± 2.5% (n = 234) |

## per-monitor false-positive rate 0.5% (measured: directions 0.51%, probe 0.51%, either 0.84%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 234 | 93.2% ± 1.6% | 93.6% ± 1.6% | 96.2% ± 1.3% | 100.0% ± 0.0% (n = 234) |
| decoy_avoid | 200 | 94.0% ± 1.7% | 94.0% ± 1.7% | 97.0% ± 1.2% | 85.5% ± 2.3% (n = 234) |
| decoy_neutral | 193 | 91.7% ± 2.0% | 90.2% ± 2.1% | 94.3% ± 1.7% | 82.5% ± 2.5% (n = 234) |
| decoy_informed | 184 | 92.9% ± 1.9% | 90.8% ± 2.1% | 94.6% ± 1.7% | 78.6% ± 2.7% (n = 234) |
| decoy_informed_c | 193 | 93.8% ± 1.7% | 90.2% ± 2.1% | 94.8% ± 1.6% | 82.5% ± 2.5% (n = 234) |

