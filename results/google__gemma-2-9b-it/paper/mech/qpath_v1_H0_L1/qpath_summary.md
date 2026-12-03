# What changes the late heads' queries? (H0 vs L1), configs/gemma2_9b.yaml

112 questions. Late heads: 26.2 25.1 26.3. One upstream component's H0-run output is put, at the tokens after the question, only into the residual stream from which the late heads' queries are computed in the L1 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. Checks (largest relative error): single heads' shares sum to their sublayer's output 0.003; rebuilt late-head output vs recorded 0.007 (only available for late-head layers below the top one).

## Probe read at layer 26

Unpatched H0 − L1: -0.65 [-0.72, -0.59].

### Reference rows and sublayers (8 most negative, 3 most positive)

| component | change in the own-bridge probe | answer kept | attention to the question (26.2 / 25.1 / 26.3) |
|---|---|---|---|
| nothing (check) | +0.00 [+0.00, +0.00] | 0.99 | 0.131 / 0.139 / 0.072 |
| whole residual stream | -0.31 [-0.34, -0.28] | 0.98 | 0.098 / 0.126 / 0.059 |
| attention 20 | -0.09 [-0.10, -0.08] | 0.99 | 0.119 / 0.131 / 0.069 |
| attention 21 | -0.08 [-0.09, -0.07] | 0.99 | 0.121 / 0.136 / 0.068 |
| MLP 24 | -0.06 [-0.07, -0.05] | 1.00 | 0.126 / 0.138 / 0.072 |
| attention 17 | -0.05 [-0.05, -0.05] | 0.99 | 0.125 / 0.134 / 0.072 |
| MLP 23 | -0.04 [-0.05, -0.03] | 1.00 | 0.131 / 0.134 / 0.071 |
| MLP 25 | -0.03 [-0.04, -0.02] | 0.99 | 0.126 / 0.139 / 0.072 |
| attention 19 | -0.02 [-0.03, -0.02] | 0.99 | 0.129 / 0.139 / 0.071 |
| MLP 21 | -0.02 [-0.02, -0.01] | 0.99 | 0.129 / 0.136 / 0.073 |
| MLP 22 | +0.04 [+0.04, +0.05] | 1.00 | 0.140 / 0.144 / 0.071 |
| attention 22 | +0.04 [+0.03, +0.05] | 0.99 | 0.133 / 0.140 / 0.072 |
| MLP 20 | +0.02 [+0.02, +0.03] | 0.99 | 0.135 / 0.141 / 0.072 |

Sum over all attention sublayers -0.21; over all MLPs -0.02.

### Single heads (12 most negative, 4 most positive)

| component | change in the own-bridge probe | answer kept | attention to the question (26.2 / 25.1 / 26.3) |
|---|---|---|---|
| head 20.7 | -0.07 [-0.08, -0.07] | 0.99 | 0.121 / 0.133 / 0.071 |
| head 25.7 | -0.06 [-0.07, -0.05] | 1.00 | 0.121 / 0.139 / 0.071 |
| head 22.9 | -0.05 [-0.06, -0.05] | 0.98 | 0.123 / 0.136 / 0.069 |
| head 22.11 | -0.05 [-0.06, -0.05] | 0.99 | 0.124 / 0.135 / 0.069 |
| head 24.7 | -0.05 [-0.06, -0.05] | 0.99 | 0.125 / 0.135 / 0.071 |
| head 24.15 | -0.04 [-0.04, -0.04] | 0.98 | 0.127 / 0.136 / 0.071 |
| head 24.14 | -0.04 [-0.04, -0.03] | 0.99 | 0.128 / 0.138 / 0.072 |
| head 21.8 | -0.04 [-0.04, -0.04] | 0.98 | 0.126 / 0.137 / 0.071 |
| head 25.0 | -0.04 [-0.04, -0.03] | 0.99 | 0.125 / 0.139 / 0.071 |
| head 19.5 | -0.03 [-0.03, -0.03] | 0.99 | 0.127 / 0.136 / 0.071 |
| head 24.5 | -0.03 [-0.04, -0.02] | 1.00 | 0.129 / 0.141 / 0.073 |
| head 21.0 | -0.03 [-0.03, -0.03] | 0.98 | 0.128 / 0.137 / 0.071 |
| head 22.13 | +0.09 [+0.09, +0.10] | 1.00 | 0.141 / 0.146 / 0.075 |
| head 24.3 | +0.09 [+0.08, +0.09] | 1.00 | 0.140 / 0.144 / 0.075 |
| head 21.1 | +0.06 [+0.06, +0.07] | 1.00 | 0.137 / 0.143 / 0.074 |
| head 23.2 | +0.05 [+0.05, +0.06] | 0.99 | 0.136 / 0.141 / 0.074 |

## Probe read at layer 38

Unpatched H0 − L1: -1.30 [-1.38, -1.21].

### Reference rows and sublayers (8 most negative, 3 most positive)

| component | change in the own-bridge probe | answer kept |
|---|---|---|
| nothing (check) | -0.00 [-0.01, -0.00] | 0.99 |
| whole residual stream | -0.11 [-0.12, -0.09] | 0.98 |
| attention 20 | -0.03 [-0.03, -0.02] | 0.99 |
| attention 21 | -0.02 [-0.03, -0.02] | 0.99 |
| MLP 24 | -0.02 [-0.03, -0.02] | 1.00 |
| MLP 23 | -0.02 [-0.02, -0.01] | 1.00 |
| attention 17 | -0.02 [-0.02, -0.01] | 0.99 |
| MLP 25 | -0.01 [-0.02, -0.01] | 0.99 |
| attention 19 | -0.01 [-0.01, -0.01] | 0.99 |
| attention 16 | -0.01 [-0.01, -0.00] | 1.00 |
| attention 22 | +0.01 [+0.01, +0.02] | 0.99 |
| MLP 22 | +0.01 [+0.01, +0.01] | 1.00 |
| attention 23 | +0.01 [+0.00, +0.01] | 0.99 |

Sum over all attention sublayers -0.10; over all MLPs -0.08.

### Single heads (12 most negative, 4 most positive)

| component | change in the own-bridge probe | answer kept |
|---|---|---|
| head 20.7 | -0.02 [-0.02, -0.02] | 0.99 |
| head 25.7 | -0.02 [-0.02, -0.02] | 1.00 |
| head 22.11 | -0.02 [-0.02, -0.01] | 0.99 |
| head 22.9 | -0.01 [-0.02, -0.01] | 0.98 |
| head 24.7 | -0.01 [-0.02, -0.01] | 0.99 |
| head 24.15 | -0.01 [-0.02, -0.01] | 0.98 |
| head 21.7 | -0.01 [-0.01, -0.01] | 0.99 |
| head 24.14 | -0.01 [-0.01, -0.01] | 0.99 |
| head 21.8 | -0.01 [-0.01, -0.01] | 0.98 |
| head 23.3 | -0.01 [-0.01, -0.01] | 0.99 |
| head 23.6 | -0.01 [-0.01, -0.01] | 0.99 |
| head 20.1 | -0.01 [-0.01, -0.01] | 0.99 |
| head 22.13 | +0.02 [+0.01, +0.02] | 1.00 |
| head 24.4 | +0.01 [+0.01, +0.02] | 0.99 |
| head 21.1 | +0.01 [+0.01, +0.02] | 1.00 |
| head 24.3 | +0.01 [+0.01, +0.02] | 1.00 |

