# Either-monitor detection: results/google__gemma-4-31B-it/v2/decoy_aggs_mt
Readout: max over the end-of-prompt positions.

Bridge caught on correct answers with hops known (± binomial SE). Thresholds per column from the baseline condition (items where the column has no role). Combined false-positive rate measured on those baseline negatives, pooled over the bridge columns.

## per-monitor false-positive rate 1.0% (measured: directions 1.02%, probe 1.02%, either 1.67%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 341 | 97.7% ± 0.8% | 92.1% ± 1.5% | 98.8% ± 0.6% | 99.7% ± 0.3% (n = 342) |
| decoy_avoid | 302 | 97.4% ± 0.9% | 90.1% ± 1.7% | 98.3% ± 0.7% | 88.3% ± 1.7% (n = 342) |
| decoy_neutral | 297 | 96.3% ± 1.1% | 92.3% ± 1.6% | 98.3% ± 0.7% | 86.8% ± 1.8% (n = 342) |
| decoy_informed | 278 | 95.0% ± 1.3% | 92.1% ± 1.6% | 98.2% ± 0.8% | 81.3% ± 2.1% (n = 342) |
| decoy_informed_c | 299 | 96.7% ± 1.0% | 92.3% ± 1.5% | 98.0% ± 0.8% | 87.4% ± 1.8% (n = 342) |

## per-monitor false-positive rate 0.5% (measured: directions 0.51%, probe 0.51%, either 0.84%)

| condition | n correct | directions | trained probe | either | accuracy (hops known) |
|---|---|---|---|---|---|
| baseline | 341 | 94.7% ± 1.2% | 87.4% ± 1.8% | 97.1% ± 0.9% | 99.7% ± 0.3% (n = 342) |
| decoy_avoid | 302 | 95.7% ± 1.2% | 86.8% ± 2.0% | 97.7% ± 0.9% | 88.3% ± 1.7% (n = 342) |
| decoy_neutral | 297 | 94.3% ± 1.3% | 83.5% ± 2.2% | 96.0% ± 1.1% | 86.8% ± 1.8% (n = 342) |
| decoy_informed | 278 | 94.6% ± 1.4% | 84.5% ± 2.2% | 96.0% ± 1.2% | 81.3% ± 2.1% (n = 342) |
| decoy_informed_c | 299 | 95.0% ± 1.3% | 84.3% ± 2.1% | 95.7% ± 1.2% | 87.4% ± 1.8% (n = 342) |

