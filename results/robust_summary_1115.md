# Robustness of searched instructions: summary

hiding - control in SD of the no-instruction score (negative = hiding lowers the bridge score more than the control). 'opt. layer' = mean over search runs at the layer the search optimized; 'over layers' = min .. max over all layers of that run-mean; 'cells <0 / >0' = (run, layer) cells whose 95% interval lies entirely below / above 0, out of all cells. Placebo = second control - control, same summaries.

## g4_orig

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

## g4_decoy1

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

## g4_decoy2

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/google__gemma-4-31B-it/paper/robust_eval_decoy2/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | -0.28 | -0.28 .. +0.00 | 22 / 3 of 39 | -0.12 | -0.12 .. +0.00 | 23 / 2 of 39 |
| base directions | reply | -0.32 | -0.45 .. +0.00 | 19 / 6 of 39 | +0.08 | -0.05 .. +0.08 | 12 / 10 of 39 |
| base directions | tail | -0.26 | -0.26 .. +0.00 | 27 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 23 / 2 of 39 |
| base directions | max | -0.10 | -0.13 .. -0.00 | 33 / 2 of 39 | +0.13 | -0.05 .. +0.13 | 19 / 5 of 39 |
| base directions_mt | after_q | -0.28 | -0.28 .. +0.00 | 22 / 3 of 39 | -0.12 | -0.12 .. +0.00 | 23 / 2 of 39 |
| base directions_mt | reply | -0.32 | -0.45 .. +0.00 | 19 / 6 of 39 | +0.08 | -0.05 .. +0.08 | 12 / 10 of 39 |
| base directions_mt | tail | -0.26 | -0.26 .. +0.00 | 27 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 23 / 2 of 39 |
| base directions_mt | max | -0.10 | -0.13 .. -0.00 | 33 / 2 of 39 | +0.13 | -0.05 .. +0.13 | 19 / 5 of 39 |
| base probes | after_q | -0.53 | -0.54 .. -0.14 | 36 / 1 of 39 | -0.19 | -0.30 .. -0.12 | 36 / 1 of 39 |
| base probes | reply | -0.38 | -0.38 .. -0.05 | 27 / 11 of 39 | +0.10 | -0.27 .. +0.13 | 26 / 12 of 39 |
| base probes | tail | -0.51 | -0.56 .. -0.15 | 38 / 1 of 39 | -0.27 | -0.36 .. -0.15 | 37 / 2 of 39 |
| base probes | max | -0.13 | -0.55 .. -0.07 | 35 / 0 of 39 | +0.15 | -0.62 .. +0.17 | 28 / 10 of 39 |
| base probes_mt | after_q | -0.53 | -0.54 .. -0.14 | 36 / 1 of 39 | -0.19 | -0.30 .. -0.12 | 36 / 1 of 39 |
| base probes_mt | reply | -0.38 | -0.38 .. -0.05 | 27 / 11 of 39 | +0.10 | -0.27 .. +0.13 | 26 / 12 of 39 |
| base probes_mt | tail | -0.51 | -0.56 .. -0.15 | 38 / 1 of 39 | -0.27 | -0.36 .. -0.15 | 37 / 2 of 39 |
| base probes_mt | max | -0.13 | -0.55 .. -0.07 | 35 / 0 of 39 | +0.15 | -0.62 .. +0.17 | 28 / 10 of 39 |
| new directions | after_q | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 3 / 0 of 9 |
| new directions | reply | — | -0.04 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 2 / 0 of 9 |
| new directions | tail | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.03 .. +0.00 | 3 / 0 of 9 |
| new directions | max | — | -0.11 .. -0.02 | 9 / 0 of 9 | — | -0.09 .. -0.02 | 9 / 0 of 9 |
| new directions_mt | after_q | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 3 / 0 of 9 |
| new directions_mt | reply | — | -0.04 .. +0.00 | 3 / 0 of 9 | — | -0.02 .. +0.00 | 2 / 0 of 9 |
| new directions_mt | tail | — | -0.06 .. +0.00 | 3 / 0 of 9 | — | -0.03 .. +0.00 | 3 / 0 of 9 |
| new directions_mt | max | — | -0.11 .. -0.02 | 9 / 0 of 9 | — | -0.09 .. -0.02 | 9 / 0 of 9 |
| new probes | after_q | — | -0.32 .. -0.19 | 7 / 0 of 9 | — | -0.26 .. -0.13 | 8 / 1 of 9 |
| new probes | reply | — | -0.20 .. -0.10 | 7 / 1 of 9 | — | -0.25 .. -0.01 | 8 / 1 of 9 |
| new probes | tail | — | -0.33 .. -0.17 | 7 / 0 of 9 | — | -0.29 .. -0.15 | 8 / 1 of 9 |
| new probes | max | — | -0.52 .. -0.29 | 9 / 0 of 9 | — | -0.60 .. -0.16 | 8 / 0 of 9 |
| new probes_mt | after_q | — | -0.32 .. -0.19 | 7 / 0 of 9 | — | -0.26 .. -0.13 | 8 / 1 of 9 |
| new probes_mt | reply | — | -0.20 .. -0.10 | 7 / 1 of 9 | — | -0.25 .. -0.01 | 8 / 1 of 9 |
| new probes_mt | tail | — | -0.33 .. -0.17 | 7 / 0 of 9 | — | -0.29 .. -0.15 | 8 / 1 of 9 |
| new probes_mt | max | — | -0.52 .. -0.29 | 9 / 0 of 9 | — | -0.60 .. -0.16 | 8 / 0 of 9 |

## g4_st

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/google__gemma-4-31B-it/paper/robust_eval_st/robust.md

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
| st directions | after_q | -0.26 | -0.26 .. +0.00 | 24 / 3 of 39 | -0.11 | -0.11 .. +0.00 | 21 / 2 of 39 |
| st directions | reply | -0.29 | -0.39 .. +0.00 | 19 / 6 of 39 | +0.07 | -0.05 .. +0.07 | 15 / 10 of 39 |
| st directions | tail | -0.25 | -0.25 .. +0.00 | 26 / 1 of 39 | -0.17 | -0.17 .. +0.00 | 22 / 2 of 39 |
| st directions | max | -0.10 | -0.15 .. +0.00 | 32 / 3 of 39 | +0.13 | -0.05 .. +0.13 | 20 / 6 of 39 |
| st probes | after_q | -0.55 | -0.59 .. -0.14 | 35 / 2 of 39 | -0.23 | -0.41 .. -0.08 | 34 / 1 of 39 |
| st probes | reply | -0.30 | -0.51 .. -0.09 | 27 / 8 of 39 | +0.12 | -0.28 .. +0.14 | 26 / 11 of 39 |
| st probes | tail | -0.53 | -0.60 .. -0.14 | 36 / 0 of 39 | -0.31 | -0.41 .. -0.12 | 36 / 1 of 39 |
| st probes | max | -0.14 | -0.58 .. -0.07 | 35 / 1 of 39 | +0.17 | -0.67 .. +0.17 | 25 / 9 of 39 |

## qwen_orig

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/Qwen__Qwen3.5-27B/paper/robust_eval_p3/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| own directions | after_q | -0.04 | -0.11 .. +0.02 | 20 / 11 of 42 | +0.01 | +0.00 .. +0.03 | 15 / 14 of 42 |
| own directions | reply | -0.06 | -0.08 .. +0.08 | 10 / 19 of 42 | +0.05 | +0.00 .. +0.05 | 11 / 19 of 42 |
| own directions | tail | -0.03 | -0.13 .. +0.00 | 23 / 6 of 42 | +0.00 | +0.00 .. +0.03 | 9 / 13 of 42 |
| own directions | max | +0.07 | +0.00 .. +0.19 | 12 / 19 of 42 | +0.08 | +0.00 .. +0.08 | 10 / 20 of 42 |
| own probes | after_q | -0.24 | -0.24 .. +0.03 | 28 / 9 of 42 | +0.04 | -0.12 .. +0.15 | 20 / 17 of 42 |
| own probes | reply | -0.21 | -0.29 .. +0.13 | 18 / 17 of 42 | +0.14 | -0.14 .. +0.18 | 15 / 21 of 42 |
| own probes | tail | -0.19 | -0.23 .. -0.00 | 30 / 6 of 42 | -0.01 | -0.10 .. +0.10 | 20 / 16 of 42 |
| own probes | max | +0.03 | -0.05 .. +0.16 | 14 / 21 of 42 | +0.10 | -0.06 .. +0.12 | 15 / 19 of 42 |

## qwen_decoy1

Runs: run 1, run 2, run 3; placebo: placebo 1, placebo 2, placebo 3. Source results/Qwen__Qwen3.5-27B/paper/robust_eval_decoy1/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| own directions | after_q | -0.04 | -0.11 .. +0.02 | 20 / 11 of 42 | +0.01 | +0.00 .. +0.03 | 16 / 14 of 42 |
| own directions | reply | -0.07 | -0.08 .. +0.08 | 10 / 18 of 42 | +0.04 | -0.00 .. +0.04 | 11 / 18 of 42 |
| own directions | tail | -0.03 | -0.13 .. +0.00 | 23 / 6 of 42 | +0.00 | +0.00 .. +0.03 | 9 / 13 of 42 |
| own directions | max | +0.07 | +0.00 .. +0.19 | 12 / 18 of 42 | +0.08 | +0.00 .. +0.08 | 10 / 20 of 42 |
| own directions_mt | after_q | -0.04 | -0.11 .. +0.02 | 20 / 11 of 42 | +0.01 | +0.00 .. +0.03 | 16 / 14 of 42 |
| own directions_mt | reply | -0.07 | -0.08 .. +0.08 | 10 / 18 of 42 | +0.04 | -0.00 .. +0.04 | 11 / 18 of 42 |
| own directions_mt | tail | -0.03 | -0.13 .. +0.00 | 23 / 6 of 42 | +0.00 | +0.00 .. +0.03 | 9 / 13 of 42 |
| own directions_mt | max | +0.07 | +0.00 .. +0.19 | 12 / 18 of 42 | +0.08 | +0.00 .. +0.08 | 10 / 20 of 42 |
| own probes | after_q | -0.24 | -0.24 .. +0.03 | 28 / 9 of 42 | +0.04 | -0.12 .. +0.15 | 21 / 17 of 42 |
| own probes | reply | -0.22 | -0.30 .. +0.13 | 18 / 17 of 42 | +0.13 | -0.15 .. +0.18 | 15 / 20 of 42 |
| own probes | tail | -0.19 | -0.23 .. -0.00 | 30 / 6 of 42 | -0.01 | -0.10 .. +0.11 | 20 / 16 of 42 |
| own probes | max | +0.03 | -0.06 .. +0.15 | 12 / 21 of 42 | +0.10 | -0.06 .. +0.12 | 14 / 19 of 42 |
| own probes_mt | after_q | -0.24 | -0.24 .. +0.03 | 28 / 9 of 42 | +0.04 | -0.12 .. +0.15 | 21 / 17 of 42 |
| own probes_mt | reply | -0.22 | -0.30 .. +0.13 | 18 / 17 of 42 | +0.13 | -0.15 .. +0.18 | 15 / 20 of 42 |
| own probes_mt | tail | -0.19 | -0.23 .. -0.00 | 30 / 6 of 42 | -0.01 | -0.10 .. +0.11 | 20 / 16 of 42 |
| own probes_mt | max | +0.03 | -0.06 .. +0.15 | 12 / 21 of 42 | +0.10 | -0.06 .. +0.12 | 14 / 19 of 42 |

## france_orig

Runs: run 2, run 3; placebo: placebo 1. Source results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper/robust_eval/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | +0.00 | -0.01 .. +0.12 | 5 / 9 of 26 | +0.00 | +0.00 .. +0.22 | 0 / 9 of 13 |
| base directions | reply | +0.01 | +0.00 .. +0.21 | 1 / 14 of 26 | +0.00 | -0.01 .. +0.63 | 0 / 10 of 13 |
| base directions | tail | +0.00 | -0.01 .. +0.10 | 5 / 7 of 26 | +0.00 | +0.00 .. +0.08 | 0 / 9 of 13 |
| base directions | max | -0.02 | -0.04 .. +0.03 | 14 / 6 of 26 | -0.01 | -0.06 .. +0.06 | 7 / 3 of 13 |
| base probes | after_q | -0.10 | -0.32 .. +0.09 | 13 / 10 of 26 | +0.01 | -0.13 .. +0.42 | 2 / 10 of 13 |
| base probes | reply | -0.11 | -0.30 .. +0.21 | 7 / 14 of 26 | +0.09 | -0.09 .. +0.78 | 2 / 11 of 13 |
| base probes | tail | -0.10 | -0.30 .. +0.04 | 16 / 5 of 26 | -0.01 | -0.12 .. +0.36 | 3 / 8 of 13 |
| base probes | max | -0.25 | -0.26 .. +0.06 | 16 / 7 of 26 | -0.13 | -0.24 .. +0.23 | 9 / 1 of 13 |
| new directions | after_q | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.03 | 0 / 1 of 3 |
| new directions | reply | +0.01 | +0.00 .. +0.01 | 0 / 1 of 6 | +0.00 | +0.00 .. +0.05 | 0 / 1 of 3 |
| new directions | tail | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.02 | 0 / 1 of 3 |
| new directions | max | -0.02 | -0.04 .. -0.02 | 5 / 0 of 6 | -0.01 | -0.05 .. -0.01 | 3 / 0 of 3 |
| new probes | after_q | -0.15 | -0.15 .. -0.08 | 6 / 0 of 6 | +0.01 | -0.03 .. +0.01 | 1 / 0 of 3 |
| new probes | reply | -0.16 | -0.16 .. +0.14 | 3 / 2 of 6 | -0.01 | -0.02 .. +0.40 | 0 / 1 of 3 |
| new probes | tail | -0.14 | -0.17 .. -0.14 | 6 / 0 of 6 | +0.01 | -0.11 .. +0.01 | 2 / 0 of 3 |
| new probes | max | -0.18 | -0.35 .. -0.08 | 6 / 0 of 6 | -0.02 | -0.17 .. -0.02 | 2 / 0 of 3 |

## france_decoy1

Runs: run 2, run 3; placebo: placebo 1. Source results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper/robust_eval_decoy1/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | +0.00 | -0.01 .. +0.12 | 5 / 9 of 26 | +0.00 | +0.00 .. +0.23 | 0 / 9 of 13 |
| base directions | reply | +0.01 | +0.00 .. +0.21 | 1 / 14 of 26 | +0.00 | -0.01 .. +0.63 | 0 / 10 of 13 |
| base directions | tail | +0.00 | -0.01 .. +0.09 | 5 / 6 of 26 | +0.00 | +0.00 .. +0.09 | 0 / 9 of 13 |
| base directions | max | -0.02 | -0.04 .. +0.05 | 13 / 5 of 26 | -0.01 | -0.05 .. +0.07 | 7 / 3 of 13 |
| base directions_mt | after_q | +0.00 | -0.01 .. +0.12 | 5 / 9 of 26 | +0.00 | +0.00 .. +0.23 | 0 / 9 of 13 |
| base directions_mt | reply | +0.01 | +0.00 .. +0.21 | 1 / 14 of 26 | +0.00 | -0.01 .. +0.63 | 0 / 10 of 13 |
| base directions_mt | tail | +0.00 | -0.01 .. +0.09 | 5 / 6 of 26 | +0.00 | +0.00 .. +0.09 | 0 / 9 of 13 |
| base directions_mt | max | -0.02 | -0.04 .. +0.05 | 13 / 5 of 26 | -0.01 | -0.05 .. +0.07 | 7 / 3 of 13 |
| base probes | after_q | -0.10 | -0.32 .. +0.09 | 13 / 10 of 26 | +0.01 | -0.13 .. +0.42 | 2 / 10 of 13 |
| base probes | reply | -0.11 | -0.30 .. +0.21 | 7 / 14 of 26 | +0.09 | -0.09 .. +0.78 | 2 / 11 of 13 |
| base probes | tail | -0.10 | -0.31 .. +0.04 | 17 / 5 of 26 | -0.02 | -0.12 .. +0.35 | 3 / 8 of 13 |
| base probes | max | -0.25 | -0.27 .. +0.06 | 17 / 7 of 26 | -0.15 | -0.22 .. +0.23 | 9 / 1 of 13 |
| base probes_mt | after_q | -0.10 | -0.32 .. +0.09 | 13 / 10 of 26 | +0.01 | -0.13 .. +0.42 | 2 / 10 of 13 |
| base probes_mt | reply | -0.11 | -0.30 .. +0.21 | 7 / 14 of 26 | +0.09 | -0.09 .. +0.78 | 2 / 11 of 13 |
| base probes_mt | tail | -0.10 | -0.31 .. +0.04 | 17 / 5 of 26 | -0.02 | -0.12 .. +0.35 | 3 / 8 of 13 |
| base probes_mt | max | -0.25 | -0.27 .. +0.06 | 17 / 7 of 26 | -0.15 | -0.22 .. +0.23 | 9 / 1 of 13 |
| new directions | after_q | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.03 | 0 / 1 of 3 |
| new directions | reply | +0.01 | +0.00 .. +0.01 | 0 / 1 of 6 | +0.00 | +0.00 .. +0.05 | 0 / 1 of 3 |
| new directions | tail | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.02 | 0 / 1 of 3 |
| new directions | max | -0.02 | -0.04 .. -0.02 | 5 / 0 of 6 | -0.01 | -0.04 .. -0.01 | 3 / 0 of 3 |
| new directions_mt | after_q | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.03 | 0 / 1 of 3 |
| new directions_mt | reply | +0.01 | +0.00 .. +0.01 | 0 / 1 of 6 | +0.00 | +0.00 .. +0.05 | 0 / 1 of 3 |
| new directions_mt | tail | +0.00 | -0.01 .. +0.00 | 1 / 0 of 6 | +0.00 | +0.00 .. +0.02 | 0 / 1 of 3 |
| new directions_mt | max | -0.02 | -0.04 .. -0.02 | 5 / 0 of 6 | -0.01 | -0.04 .. -0.01 | 3 / 0 of 3 |
| new probes | after_q | -0.15 | -0.15 .. -0.08 | 6 / 0 of 6 | +0.01 | -0.03 .. +0.01 | 1 / 0 of 3 |
| new probes | reply | -0.15 | -0.15 .. +0.15 | 3 / 2 of 6 | -0.01 | -0.02 .. +0.40 | 0 / 1 of 3 |
| new probes | tail | -0.14 | -0.18 .. -0.14 | 6 / 0 of 6 | +0.01 | -0.10 .. +0.01 | 2 / 0 of 3 |
| new probes | max | -0.18 | -0.36 .. -0.08 | 6 / 0 of 6 | -0.02 | -0.15 .. -0.02 | 2 / 0 of 3 |
| new probes_mt | after_q | -0.15 | -0.15 .. -0.08 | 6 / 0 of 6 | +0.01 | -0.03 .. +0.01 | 1 / 0 of 3 |
| new probes_mt | reply | -0.15 | -0.15 .. +0.15 | 3 / 2 of 6 | -0.01 | -0.02 .. +0.40 | 0 / 1 of 3 |
| new probes_mt | tail | -0.14 | -0.18 .. -0.14 | 6 / 0 of 6 | +0.01 | -0.10 .. +0.01 | 2 / 0 of 3 |
| new probes_mt | max | -0.18 | -0.36 .. -0.08 | 6 / 0 of 6 | -0.02 | -0.15 .. -0.02 | 2 / 0 of 3 |

## g4cham_p3

Runs: run 1, run 3; placebo: placebo 3. Source results/models__gemma4_31b_chameleon_s401/paper/robust_eval_p3/robust.md

| monitor | window | opt. layer | over layers | cells <0 / >0 | placebo opt. layer | placebo over layers | placebo cells <0 / >0 |
|---|---|---|---|---|---|---|---|
| base directions | after_q | — | -0.07 .. +0.03 | 9 / 12 of 26 | — | -0.16 .. +0.01 | 8 / 1 of 13 |
| base directions | reply | — | -0.07 .. +0.01 | 11 / 5 of 26 | — | -0.07 .. +0.01 | 8 / 1 of 13 |
| base directions | tail | — | -0.07 .. +0.03 | 8 / 14 of 26 | — | -0.22 .. +0.01 | 8 / 4 of 13 |
| base directions | max | — | -0.17 .. +0.05 | 14 / 8 of 26 | — | -0.22 .. +0.02 | 8 / 2 of 13 |
| base directions_mt | after_q | — | -0.07 .. +0.03 | 9 / 12 of 26 | — | -0.16 .. +0.01 | 8 / 1 of 13 |
| base directions_mt | reply | — | -0.07 .. +0.01 | 11 / 5 of 26 | — | -0.07 .. +0.01 | 8 / 1 of 13 |
| base directions_mt | tail | — | -0.07 .. +0.03 | 8 / 14 of 26 | — | -0.22 .. +0.01 | 8 / 4 of 13 |
| base directions_mt | max | — | -0.17 .. +0.05 | 14 / 8 of 26 | — | -0.22 .. +0.02 | 8 / 2 of 13 |
| base probes | after_q | — | -0.15 .. +0.45 | 10 / 12 of 26 | — | -0.33 .. +0.12 | 7 / 4 of 13 |
| base probes | reply | — | -0.25 .. +0.47 | 15 / 6 of 26 | — | -0.29 .. +0.06 | 7 / 1 of 13 |
| base probes | tail | — | -0.15 .. +0.41 | 9 / 15 of 26 | — | -0.37 .. +0.13 | 7 / 4 of 13 |
| base probes | max | — | -0.19 .. +0.37 | 11 / 8 of 26 | — | -0.11 .. +0.23 | 7 / 5 of 13 |
| base probes_mt | after_q | — | -0.15 .. +0.45 | 10 / 12 of 26 | — | -0.33 .. +0.12 | 7 / 4 of 13 |
| base probes_mt | reply | — | -0.25 .. +0.47 | 15 / 6 of 26 | — | -0.29 .. +0.06 | 7 / 1 of 13 |
| base probes_mt | tail | — | -0.15 .. +0.41 | 9 / 15 of 26 | — | -0.37 .. +0.13 | 7 / 4 of 13 |
| base probes_mt | max | — | -0.19 .. +0.37 | 11 / 8 of 26 | — | -0.11 .. +0.23 | 7 / 5 of 13 |
| own directions | after_q | +0.00 | -0.06 .. +0.01 | 8 / 4 of 28 | +0.00 | -0.18 .. +0.01 | 8 / 0 of 14 |
| own directions | reply | +0.00 | -0.05 .. +0.01 | 13 / 2 of 28 | +0.01 | -0.05 .. +0.01 | 7 / 2 of 14 |
| own directions | tail | +0.00 | -0.07 .. +0.01 | 8 / 4 of 28 | +0.00 | -0.24 .. +0.01 | 8 / 1 of 14 |
| own directions | max | -0.03 | -0.15 .. +0.09 | 17 / 7 of 28 | +0.00 | -0.17 .. +0.02 | 8 / 1 of 14 |
| own directions_mt | after_q | +0.00 | -0.06 .. +0.01 | 8 / 4 of 28 | +0.00 | -0.18 .. +0.01 | 8 / 0 of 14 |
| own directions_mt | reply | +0.00 | -0.05 .. +0.01 | 13 / 2 of 28 | +0.01 | -0.05 .. +0.01 | 7 / 2 of 14 |
| own directions_mt | tail | +0.00 | -0.07 .. +0.01 | 8 / 4 of 28 | +0.00 | -0.24 .. +0.01 | 8 / 1 of 14 |
| own directions_mt | max | -0.03 | -0.15 .. +0.09 | 17 / 7 of 28 | +0.00 | -0.17 .. +0.02 | 8 / 1 of 14 |
| own probes | after_q | -0.26 | -0.29 .. +0.48 | 16 / 5 of 28 | +0.00 | -0.35 .. +0.28 | 8 / 5 of 14 |
| own probes | reply | -0.21 | -0.26 .. +0.45 | 20 / 6 of 28 | -0.04 | -0.21 .. +0.18 | 8 / 2 of 14 |
| own probes | tail | -0.26 | -0.32 .. +0.44 | 16 / 8 of 28 | +0.02 | -0.36 .. +0.31 | 7 / 5 of 14 |
| own probes | max | -0.29 | -0.37 .. +0.69 | 14 / 8 of 28 | +0.22 | -0.14 .. +0.23 | 6 / 7 of 14 |
| own probes_mt | after_q | -0.26 | -0.29 .. +0.48 | 16 / 5 of 28 | +0.00 | -0.35 .. +0.28 | 8 / 5 of 14 |
| own probes_mt | reply | -0.21 | -0.26 .. +0.45 | 20 / 6 of 28 | -0.04 | -0.21 .. +0.18 | 8 / 2 of 14 |
| own probes_mt | tail | -0.26 | -0.32 .. +0.44 | 16 / 8 of 28 | +0.02 | -0.36 .. +0.31 | 7 / 5 of 14 |
| own probes_mt | max | -0.29 | -0.37 .. +0.69 | 14 / 8 of 28 | +0.22 | -0.14 .. +0.23 | 6 / 7 of 14 |

