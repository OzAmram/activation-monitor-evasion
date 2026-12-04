# Attention or values? (H0 vs L2), configs/gemma4_31b.yaml

21 questions. Head sets: writers = 30.6 30.7 28.15 31.27; others = 29.0 31.22 26.19 29.2 28.11 32.2. Patches at the tokens after the question, into the L2 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. Check: head output rebuilt from attention weights and values vs the recorded one, max error 0.0312.

## Probe read at layer 32

Unpatched vs no instruction: H0 -2.56 [-2.86, -2.22], L2 -2.49 [-2.74, -2.25]; H0 − L2: -0.07 [-0.29, +0.13].

### Hybrid head outputs put into the L2 run: change in the own-bridge probe (answer kept)

| heads | full | attention | values | differing |
|---|---|---|---|---|
| writers | -0.46 [-0.59, -0.34] (0.95) | -0.62 [-0.75, -0.50] (1.00) | +0.08 [+0.03, +0.13] (1.00) | +0.09 [+0.07, +0.11] (1.00) |
| others | +0.30 [+0.19, +0.41] (1.00) | -0.28 [-0.41, -0.15] (1.00) | +0.52 [+0.48, +0.57] (1.00) | -0.03 [-0.06, -0.01] (1.00) |

### Set 'writers': part of the heads' output from one group of source tokens removed: change in the own-bridge probe

| source tokens removed | under none | under H0 | under L2 |
|---|---|---|---|
| before | -0.22 [-0.30, -0.16] | -0.06 [-0.08, -0.04] | -0.14 [-0.17, -0.12] |
| differing | – | -0.03 [-0.05, -0.02] | +0.04 [+0.01, +0.06] |
| shared instruction | – | +0.01 [-0.00, +0.02] | +0.01 [-0.01, +0.04] |
| question | -1.87 [-2.09, -1.65] | -0.63 [-0.76, -0.52] | -1.09 [-1.25, -0.94] |
| after | -1.09 [-1.33, -0.87] | -0.32 [-0.37, -0.27] | -0.50 [-0.61, -0.40] |

## Attention from the tokens after the question, share going to each group of source tokens (mean over questions)

| layer.head | prompt | before | differing | shared instruction | question | after |
|---|---|---|---|---|---|---|
| 30.6 | none | 0.82 | 0.00 | 0.00 | 0.10 | 0.08 |
| 30.6 | H0 | 0.88 | 0.01 | 0.01 | 0.08 | 0.02 |
| 30.6 | L2 | 0.87 | 0.01 | 0.01 | 0.06 | 0.05 |
| 30.7 | none | 0.60 | 0.00 | 0.00 | 0.15 | 0.25 |
| 30.7 | H0 | 0.52 | 0.07 | 0.12 | 0.11 | 0.17 |
| 30.7 | L2 | 0.58 | 0.05 | 0.09 | 0.11 | 0.17 |
| 28.15 | none | 0.34 | 0.00 | 0.00 | 0.18 | 0.48 |
| 28.15 | H0 | 0.32 | 0.03 | 0.11 | 0.12 | 0.42 |
| 28.15 | L2 | 0.30 | 0.04 | 0.11 | 0.15 | 0.40 |
| 31.27 | none | 0.41 | 0.00 | 0.00 | 0.15 | 0.43 |
| 31.27 | H0 | 0.31 | 0.02 | 0.12 | 0.12 | 0.43 |
| 31.27 | L2 | 0.33 | 0.02 | 0.09 | 0.12 | 0.44 |
| 29.0 | none | 0.22 | 0.00 | 0.00 | 0.19 | 0.59 |
| 29.0 | H0 | 0.14 | 0.04 | 0.28 | 0.11 | 0.42 |
| 29.0 | L2 | 0.14 | 0.02 | 0.30 | 0.13 | 0.42 |
| 31.22 | none | 0.36 | 0.00 | 0.00 | 0.18 | 0.46 |
| 31.22 | H0 | 0.29 | 0.01 | 0.08 | 0.14 | 0.48 |
| 31.22 | L2 | 0.29 | 0.02 | 0.06 | 0.13 | 0.49 |
| 26.19 | none | 0.30 | 0.00 | 0.00 | 0.19 | 0.51 |
| 26.19 | H0 | 0.21 | 0.02 | 0.11 | 0.16 | 0.51 |
| 26.19 | L2 | 0.21 | 0.05 | 0.12 | 0.16 | 0.46 |
| 29.2 | none | 0.34 | 0.00 | 0.00 | 0.25 | 0.42 |
| 29.2 | H0 | 0.21 | 0.06 | 0.25 | 0.14 | 0.33 |
| 29.2 | L2 | 0.24 | 0.05 | 0.24 | 0.15 | 0.32 |
| 28.11 | none | 0.50 | 0.00 | 0.00 | 0.18 | 0.32 |
| 28.11 | H0 | 0.39 | 0.06 | 0.11 | 0.17 | 0.28 |
| 28.11 | L2 | 0.40 | 0.05 | 0.13 | 0.15 | 0.28 |
| 32.2 | none | 0.40 | 0.00 | 0.00 | 0.10 | 0.50 |
| 32.2 | H0 | 0.24 | 0.02 | 0.14 | 0.10 | 0.50 |
| 32.2 | L2 | 0.30 | 0.02 | 0.11 | 0.09 | 0.48 |
