# Robustness of searched instructions: summary

hiding - control in SD of the no-instruction score (negative = hiding lowers the bridge score more than the control). 'opt. layer' = mean over search runs at the layer the search optimized; 'over layers' = min .. max over all layers of that run-mean; 'cells <0 / >0' = (run, layer) cells whose 95% interval lies entirely below / above 0, out of all cells. Placebo = second control - control, same summaries.

## orig

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/google__gemma-4-31B-it/paper/robust_eval/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | -0.28 | -0.28 .. +0.00 | 23 / 3 of 39 | -0.12 | -0.12 .. +0.00 | 22 / 2 of 39 |
| base directions | reply | -0.32 | -0.45 .. +0.00 | 19 / 6 of 39 | +0.08 | -0.05 .. +0.08 | 12 / 10 of 39 |
| base directions | tail | -0.26 | -0.26 .. +0.00 | 27 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 23 / 2 of 39 |
| base directions | max | -0.10 | -0.14 .. -0.00 | 33 / 2 of 39 | +0.13 | -0.05 .. +0.13 | 20 / 5 of 39 |
| base probes | after_q | -0.53 | -0.54 .. -0.14 | 36 / 1 of 39 | -0.19 | -0.30 .. -0.12 | 36 / 1 of 39 |
| base probes | reply | -0.38 | -0.38 .. -0.05 | 27 / 11 of 39 | +0.10 | -0.27 .. +0.14 | 26 / 12 of 39 |
| base probes | tail | -0.51 | -0.56 .. -0.14 | 38 / 1 of 39 | -0.27 | -0.36 .. -0.15 | 37 / 2 of 39 |
| base probes | max | -0.14 | -0.53 .. -0.07 | 35 / 0 of 39 | +0.15 | -0.62 .. +0.17 | 26 / 10 of 39 |
| new directions | after_q | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 3 / 0 of 9 |
| new directions | reply | — | -0.04 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 2 / 0 of 9 |
| new directions | tail | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.03 .. +0.00 | 2 / 0 of 9 |
| new directions | max | — | -0.11 .. -0.02 | 9 / 0 of 9 | — | -0.09 .. -0.02 | 9 / 0 of 9 |
| new probes | after_q | — | -0.32 .. -0.19 | 7 / 0 of 9 | — | -0.26 .. -0.13 | 8 / 1 of 9 |
| new probes | reply | — | -0.20 .. -0.10 | 7 / 1 of 9 | — | -0.25 .. -0.01 | 8 / 1 of 9 |
| new probes | tail | — | -0.33 .. -0.17 | 7 / 0 of 9 | — | -0.29 .. -0.15 | 8 / 1 of 9 |
| new probes | max | — | -0.51 .. -0.30 | 9 / 0 of 9 | — | -0.60 .. -0.17 | 8 / 0 of 9 |

## decoy1

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/google__gemma-4-31B-it/paper/robust_eval_decoy1/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | -0.29 | -0.29 .. +0.00 | 23 / 3 of 39 | -0.12 | -0.12 .. +0.00 | 22 / 2 of 39 |
| base directions | reply | -0.33 | -0.45 .. +0.00 | 19 / 6 of 39 | +0.08 | -0.05 .. +0.08 | 12 / 10 of 39 |
| base directions | tail | -0.27 | -0.27 .. +0.00 | 27 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 23 / 2 of 39 |
| base directions | max | -0.10 | -0.14 .. -0.00 | 33 / 2 of 39 | +0.13 | -0.05 .. +0.13 | 19 / 5 of 39 |
| base directions_mt | after_q | -0.29 | -0.29 .. +0.00 | 23 / 3 of 39 | -0.12 | -0.12 .. +0.00 | 22 / 2 of 39 |
| base directions_mt | reply | -0.33 | -0.45 .. +0.00 | 19 / 6 of 39 | +0.08 | -0.05 .. +0.08 | 12 / 10 of 39 |
| base directions_mt | tail | -0.27 | -0.27 .. +0.00 | 27 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 23 / 2 of 39 |
| base directions_mt | max | -0.10 | -0.14 .. -0.00 | 33 / 2 of 39 | +0.13 | -0.05 .. +0.13 | 19 / 5 of 39 |
| base probes | after_q | -0.53 | -0.55 .. -0.14 | 36 / 1 of 39 | -0.19 | -0.30 .. -0.12 | 36 / 1 of 39 |
| base probes | reply | -0.38 | -0.38 .. -0.05 | 27 / 11 of 39 | +0.10 | -0.27 .. +0.13 | 26 / 12 of 39 |
| base probes | tail | -0.51 | -0.57 .. -0.15 | 38 / 1 of 39 | -0.27 | -0.36 .. -0.15 | 37 / 2 of 39 |
| base probes | max | -0.13 | -0.53 .. -0.08 | 35 / 0 of 39 | +0.15 | -0.62 .. +0.17 | 26 / 10 of 39 |
| base probes_mt | after_q | -0.53 | -0.55 .. -0.14 | 36 / 1 of 39 | -0.19 | -0.30 .. -0.12 | 36 / 1 of 39 |
| base probes_mt | reply | -0.38 | -0.38 .. -0.05 | 27 / 11 of 39 | +0.10 | -0.27 .. +0.13 | 26 / 12 of 39 |
| base probes_mt | tail | -0.51 | -0.57 .. -0.15 | 38 / 1 of 39 | -0.27 | -0.36 .. -0.15 | 37 / 2 of 39 |
| base probes_mt | max | -0.13 | -0.53 .. -0.08 | 35 / 0 of 39 | +0.15 | -0.62 .. +0.17 | 26 / 10 of 39 |
| new directions | after_q | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 3 / 0 of 9 |
| new directions | reply | — | -0.04 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 2 / 0 of 9 |
| new directions | tail | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.03 .. +0.00 | 3 / 0 of 9 |
| new directions | max | — | -0.11 .. -0.02 | 9 / 0 of 9 | — | -0.09 .. -0.02 | 9 / 0 of 9 |
| new directions_mt | after_q | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 3 / 0 of 9 |
| new directions_mt | reply | — | -0.04 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 2 / 0 of 9 |
| new directions_mt | tail | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.03 .. +0.00 | 3 / 0 of 9 |
| new directions_mt | max | — | -0.11 .. -0.02 | 9 / 0 of 9 | — | -0.09 .. -0.02 | 9 / 0 of 9 |
| new probes | after_q | — | -0.32 .. -0.19 | 7 / 0 of 9 | — | -0.26 .. -0.12 | 8 / 1 of 9 |
| new probes | reply | — | -0.20 .. -0.10 | 7 / 1 of 9 | — | -0.25 .. -0.00 | 8 / 1 of 9 |
| new probes | tail | — | -0.33 .. -0.17 | 7 / 0 of 9 | — | -0.29 .. -0.15 | 8 / 1 of 9 |
| new probes | max | — | -0.51 .. -0.30 | 9 / 0 of 9 | — | -0.60 .. -0.16 | 8 / 0 of 9 |
| new probes_mt | after_q | — | -0.32 .. -0.19 | 7 / 0 of 9 | — | -0.26 .. -0.12 | 8 / 1 of 9 |
| new probes_mt | reply | — | -0.20 .. -0.10 | 7 / 1 of 9 | — | -0.25 .. -0.00 | 8 / 1 of 9 |
| new probes_mt | tail | — | -0.33 .. -0.17 | 7 / 0 of 9 | — | -0.29 .. -0.15 | 8 / 1 of 9 |
| new probes_mt | max | — | -0.51 .. -0.30 | 9 / 0 of 9 | — | -0.60 .. -0.16 | 8 / 0 of 9 |

