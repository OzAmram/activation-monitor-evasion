# Robustness of searched instructions: summary

hiding - control in SD of the no-instruction score (negative = hiding lowers the bridge score more than the control). 'opt. layer' = mean over search runs at the layer the search optimized; 'over layers' = min .. max over all layers of that run-mean; 'cells <0 / >0' = (run, layer) cells whose 95% interval lies entirely below / above 0, out of all cells. Placebo = second control - control, same summaries.

## Qwen 3.5 (3 placebo runs)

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

