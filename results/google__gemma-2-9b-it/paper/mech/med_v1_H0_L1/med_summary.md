# Do the early heads act through the late heads? (H0 vs L1), configs/gemma2_9b.yaml

112 questions. late = 26.2 25.1 26.3; early = 22.11 22.6 24.5 23.3 17.14 20.7 24.14. Change in the own-bridge probe from the unpatched L1 run, SD of the no-instruction score; 95% bootstrap over questions.

| probe read at layer | unpatched H0 − L1 | early | via late | late |
|---|---|---|---|---|
| 26 | -0.67 [-0.73, -0.60] | -0.33 [-0.36, -0.31] | -0.18 [-0.20, -0.16] | -0.50 [-0.55, -0.45] |
| 38 | -1.30 [-1.38, -1.22] | -0.39 [-0.43, -0.36] | -0.06 [-0.07, -0.06] | -0.25 [-0.27, -0.24] |

## Late heads' attention from the tokens after the question to the question tokens (share)

| layer.head | L1 run | L1 run with the early heads' H0 outputs | H0 run |
|---|---|---|---|
| 26.2 | 0.129 | 0.119 | 0.095 |
| 25.1 | 0.137 | 0.133 | 0.111 |
| 26.3 | 0.071 | 0.069 | 0.050 |
