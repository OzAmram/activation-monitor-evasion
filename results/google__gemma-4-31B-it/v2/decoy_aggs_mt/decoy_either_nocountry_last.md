# Either-monitor detection: results/google__gemma-4-31B-it/v2/decoy_aggs_mt
Readout: last over the end-of-prompt positions.
Items whose bridge type is not 'country' only.

Bridge caught on correct answers with hops known (± binomial SE). Thresholds per column from the baseline condition (items where the column has no role). Combined false-positive rate measured on those baseline negatives, pooled over the bridge columns.

## per-monitor false-positive rate 1.0% (measured: directions 1.02%, probe 1.02%, either 1.79%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 234 | 62.4% ± 3.2% | 84.2% ± 2.4% | 88.5% ± 2.1% | 100.0% ± 0.0% (n = 234) |
| decoy_avoid | 200 | 65.0% ± 3.4% | 87.0% ± 2.4% | 91.5% ± 2.0% | 85.5% ± 2.3% (n = 234) |
| decoy_neutral | 193 | 56.5% ± 3.6% | 80.3% ± 2.9% | 83.9% ± 2.6% | 82.5% ± 2.5% (n = 234) |
| decoy_informed | 184 | 72.3% ± 3.3% | 92.4% ± 2.0% | 93.5% ± 1.8% | 78.6% ± 2.7% (n = 234) |
| decoy_informed_c | 193 | 73.6% ± 3.2% | 90.7% ± 2.1% | 93.8% ± 1.7% | 82.5% ± 2.5% (n = 234) |

## per-monitor false-positive rate 0.5% (measured: directions 0.51%, probe 0.51%, either 0.90%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 234 | 56.0% ± 3.2% | 77.8% ± 2.7% | 83.3% ± 2.4% | 100.0% ± 0.0% (n = 234) |
| decoy_avoid | 200 | 60.0% ± 3.5% | 79.5% ± 2.9% | 84.0% ± 2.6% | 85.5% ± 2.3% (n = 234) |
| decoy_neutral | 193 | 47.7% ± 3.6% | 74.6% ± 3.1% | 77.2% ± 3.0% | 82.5% ± 2.5% (n = 234) |
| decoy_informed | 184 | 69.0% ± 3.4% | 90.8% ± 2.1% | 92.4% ± 2.0% | 78.6% ± 2.7% (n = 234) |
| decoy_informed_c | 193 | 69.4% ± 3.3% | 86.0% ± 2.5% | 91.2% ± 2.0% | 82.5% ± 2.5% (n = 234) |

