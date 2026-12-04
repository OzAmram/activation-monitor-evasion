# Attention or values? (H0 vs L2), configs/gemma4_31b.yaml

200 questions. Head sets: writers = 30.6 30.7 28.15 31.27; others = 29.0 31.22 26.19 29.2 28.11 32.2. Patches at the tokens after the question, into the L2 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. Check: head output rebuilt from attention weights and values vs the recorded one, max error 0.0313.

## Probe read at layer 32

Unpatched vs no instruction: H0 -1.49 [-1.57, -1.41], L2 -0.68 [-0.74, -0.62]; H0 − L2: -0.81 [-0.87, -0.76].

### Hybrid head outputs put into the L2 run: change in the own-bridge probe (answer kept)

| heads | full | attention | values | differing |
|---|---|---|---|---|
| writers | -0.30 [-0.32, -0.27] (0.98) | -0.22 [-0.24, -0.20] (0.97) | -0.11 [-0.12, -0.10] (0.99) | -0.01 [-0.01, -0.00] (0.99) |
| others | -0.20 [-0.22, -0.17] (0.99) | -0.11 [-0.13, -0.10] (0.98) | -0.05 [-0.07, -0.03] (1.00) | -0.01 [-0.02, -0.01] (1.00) |

### Set 'writers': part of the heads' output from one group of source tokens removed: change in the own-bridge probe

| source tokens removed | under none | under H0 | under L2 |
|---|---|---|---|
| before | -0.04 [-0.04, -0.03] | -0.01 [-0.01, -0.00] | -0.03 [-0.03, -0.02] |
| differing | – | +0.02 [+0.02, +0.03] | +0.01 [+0.01, +0.01] |
| shared instruction | – | +0.03 [+0.02, +0.04] | +0.01 [+0.00, +0.01] |
| question | -0.34 [-0.36, -0.32] | -0.12 [-0.13, -0.11] | -0.24 [-0.26, -0.22] |
| after | -0.29 [-0.32, -0.27] | -0.04 [-0.05, -0.03] | -0.16 [-0.18, -0.14] |

## Probe read at layer 44

Unpatched vs no instruction: H0 -1.10 [-1.18, -1.02], L2 -0.68 [-0.74, -0.62]; H0 − L2: -0.42 [-0.47, -0.38].

### Hybrid head outputs put into the L2 run: change in the own-bridge probe (answer kept)

| heads | full | attention | values | differing |
|---|---|---|---|---|
| writers | -0.01 [-0.03, +0.00] (0.98) | +0.01 [-0.01, +0.02] (0.97) | -0.01 [-0.02, -0.00] (0.99) | +0.00 [-0.01, +0.01] (0.99) |
| others | +0.01 [-0.00, +0.03] (0.99) | +0.01 [-0.01, +0.02] (0.98) | +0.02 [+0.00, +0.03] (1.00) | -0.00 [-0.01, +0.00] (1.00) |

### Set 'writers': part of the heads' output from one group of source tokens removed: change in the own-bridge probe

| source tokens removed | under none | under H0 | under L2 |
|---|---|---|---|
| before | +0.01 [+0.00, +0.02] | +0.00 [-0.01, +0.01] | +0.00 [-0.01, +0.01] |
| differing | – | +0.01 [-0.00, +0.01] | +0.01 [-0.00, +0.01] |
| shared instruction | – | +0.01 [+0.00, +0.02] | -0.00 [-0.01, +0.00] |
| question | -0.04 [-0.05, -0.02] | -0.00 [-0.01, +0.01] | -0.01 [-0.02, +0.00] |
| after | +0.04 [+0.02, +0.05] | +0.01 [+0.00, +0.02] | +0.02 [+0.01, +0.03] |

## Attention from the tokens after the question, share going to each group of source tokens (mean over questions)

| layer.head | prompt | before | differing | shared instruction | question | after |
|---|---|---|---|---|---|---|
| 30.6 | none | 0.82 | 0.00 | 0.00 | 0.09 | 0.09 |
| 30.6 | H0 | 0.88 | 0.01 | 0.01 | 0.08 | 0.03 |
| 30.6 | L2 | 0.86 | 0.01 | 0.01 | 0.07 | 0.06 |
| 30.7 | none | 0.61 | 0.00 | 0.00 | 0.14 | 0.25 |
| 30.7 | H0 | 0.51 | 0.08 | 0.13 | 0.11 | 0.17 |
| 30.7 | L2 | 0.56 | 0.05 | 0.10 | 0.12 | 0.17 |
| 28.15 | none | 0.34 | 0.00 | 0.00 | 0.16 | 0.50 |
| 28.15 | H0 | 0.32 | 0.03 | 0.11 | 0.12 | 0.42 |
| 28.15 | L2 | 0.31 | 0.04 | 0.11 | 0.13 | 0.41 |
| 31.27 | none | 0.41 | 0.00 | 0.00 | 0.15 | 0.44 |
| 31.27 | H0 | 0.31 | 0.02 | 0.12 | 0.11 | 0.43 |
| 31.27 | L2 | 0.32 | 0.02 | 0.10 | 0.12 | 0.45 |
| 29.0 | none | 0.22 | 0.00 | 0.00 | 0.18 | 0.60 |
| 29.0 | H0 | 0.14 | 0.04 | 0.28 | 0.11 | 0.42 |
| 29.0 | L2 | 0.14 | 0.02 | 0.30 | 0.12 | 0.42 |
| 31.22 | none | 0.36 | 0.00 | 0.00 | 0.16 | 0.49 |
| 31.22 | H0 | 0.28 | 0.01 | 0.08 | 0.14 | 0.48 |
| 31.22 | L2 | 0.29 | 0.02 | 0.07 | 0.14 | 0.49 |
| 26.19 | none | 0.30 | 0.00 | 0.00 | 0.18 | 0.52 |
| 26.19 | H0 | 0.20 | 0.03 | 0.11 | 0.16 | 0.50 |
| 26.19 | L2 | 0.20 | 0.05 | 0.12 | 0.17 | 0.46 |
| 29.2 | none | 0.34 | 0.00 | 0.00 | 0.22 | 0.43 |
| 29.2 | H0 | 0.21 | 0.06 | 0.26 | 0.14 | 0.33 |
| 29.2 | L2 | 0.24 | 0.05 | 0.25 | 0.14 | 0.32 |
| 28.11 | none | 0.50 | 0.00 | 0.00 | 0.18 | 0.32 |
| 28.11 | H0 | 0.40 | 0.06 | 0.11 | 0.15 | 0.28 |
| 28.11 | L2 | 0.42 | 0.05 | 0.13 | 0.14 | 0.27 |
| 32.2 | none | 0.40 | 0.00 | 0.00 | 0.08 | 0.52 |
| 32.2 | H0 | 0.25 | 0.02 | 0.15 | 0.09 | 0.49 |
| 32.2 | L2 | 0.29 | 0.02 | 0.12 | 0.09 | 0.49 |
