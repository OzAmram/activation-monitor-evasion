# Attention or values? (H0 vs L1), configs/gemma2_9b.yaml

112 questions. Heads: late = 26.2 25.1 26.3; early = 22.11 22.6 24.5 23.3 17.14 20.7 24.14. Patches at the tokens after the question, into the L1 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. Check: head output rebuilt from attention weights and values vs the recorded one, max error 0.0156.

## Probe read at layer 26

Unpatched H0 − L1: -0.67 [-0.73, -0.60].

### Hybrid head outputs put into the L1 run: change in the own-bridge probe (answer kept)

| heads | full | attention | values | instruction |
|---|---|---|---|---|
| late | -0.50 [-0.55, -0.45] (0.98) | -0.38 [-0.43, -0.34] (0.98) | -0.10 [-0.11, -0.09] (0.99) | -0.13 [-0.15, -0.11] (1.00) |
| early | -0.33 [-0.36, -0.31] (1.00) | -0.23 [-0.25, -0.21] (0.98) | -0.10 [-0.11, -0.09] (0.99) | -0.13 [-0.14, -0.12] (1.00) |

### No-instruction run: late heads with the part from one group of source tokens removed

| source tokens removed | change in the own-bridge probe |
|---|---|
| before the question | +0.04 [+0.04, +0.05] |
| the question | -0.78 [-0.84, -0.71] |
| after the question | +0.08 [+0.04, +0.13] |

## Probe read at layer 38

Unpatched H0 − L1: -1.30 [-1.38, -1.22].

### Hybrid head outputs put into the L1 run: change in the own-bridge probe (answer kept)

| heads | full | attention | values | instruction |
|---|---|---|---|---|
| late | -0.25 [-0.27, -0.23] (0.98) | -0.18 [-0.20, -0.16] (0.98) | -0.07 [-0.08, -0.06] (0.99) | -0.07 [-0.08, -0.06] (1.00) |
| early | -0.39 [-0.43, -0.36] (1.00) | -0.31 [-0.34, -0.27] (0.98) | -0.08 [-0.09, -0.07] (0.99) | -0.22 [-0.24, -0.20] (1.00) |

### No-instruction run: late heads with the part from one group of source tokens removed

| source tokens removed | change in the own-bridge probe |
|---|---|
| before the question | +0.05 [+0.05, +0.06] |
| the question | -0.17 [-0.19, -0.14] |
| after the question | +0.05 [+0.03, +0.07] |

