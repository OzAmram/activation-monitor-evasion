# Queries, keys or the instruction tokens? (H0 vs L1), configs/gemma2_9b.yaml

112 questions. Heads: late = 26.2 25.1 26.3; early = 22.11 22.6 24.5 23.3 17.14 20.7 24.14. Head outputs rebuilt from queries, keys and values and patched at the tokens after the question into the L1 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions; in brackets the share of questions whose answer letter is kept. Check: rebuilt vs recorded head output, max error 0.2046 (L1), 0.1972 (H0); largest output entry 6.41; largest relative error of one head's whole output 0.021.

## Probe read at layer 26

Unpatched H0 − L1: -0.65 [-0.72, -0.59].

| taken from the H0 run | late heads | early heads | late heads' attention to the question | to the instruction |
|---|---|---|---|---|
| all control (check) | +0.00 [+0.00, +0.00] (0.99) | +0.00 [+0.00, +0.00] (0.99) | 0.131 / 0.139 / 0.072 | 0.068 / 0.040 / 0.051 |
| all hiding | -0.49 [-0.54, -0.45] (0.99) | -0.33 [-0.35, -0.30] (0.99) | 0.096 / 0.113 / 0.051 | 0.082 / 0.127 / 0.123 |
| queries only | -0.31 [-0.34, -0.28] (0.98) | -0.12 [-0.13, -0.11] (0.98) | 0.098 / 0.126 / 0.059 | 0.070 / 0.056 / 0.064 |
| instruction tokens only | -0.04 [-0.05, -0.03] (0.99) | -0.07 [-0.08, -0.06] (1.00) | 0.131 / 0.131 / 0.068 | 0.065 / 0.081 / 0.095 |
| question keys only | +0.00 [-0.00, +0.01] (0.99) | +0.01 [+0.00, +0.01] (1.00) | 0.129 / 0.140 / 0.070 | 0.068 / 0.041 / 0.049 |
| question values only | -0.10 [-0.11, -0.08] (0.98) | -0.10 [-0.10, -0.09] (0.99) | 0.131 / 0.139 / 0.072 | 0.068 / 0.040 / 0.051 |
| all but queries | -0.15 [-0.17, -0.13] (0.97) | -0.16 [-0.17, -0.15] (1.00) | 0.129 / 0.133 / 0.066 | 0.065 / 0.084 / 0.090 |
| all but instruction tokens | -0.43 [-0.47, -0.39] (0.99) | -0.22 [-0.24, -0.21] (0.99) | 0.097 / 0.127 / 0.057 | 0.069 / 0.057 / 0.060 |
| all but question keys | -0.48 [-0.53, -0.43] (0.99) | -0.33 [-0.36, -0.31] (0.98) | 0.098 / 0.110 / 0.052 | 0.084 / 0.125 / 0.129 |
| all but question values | -0.38 [-0.43, -0.34] (0.99) | -0.23 [-0.25, -0.21] (0.98) | 0.096 / 0.113 / 0.051 | 0.082 / 0.127 / 0.123 |

### No-instruction run: late heads with the part read from one part of the question removed (112 questions)

| part of the question | mean tokens | change in the own-bridge probe | attention (26.2 / 25.1 / 26.3) |
|---|---|---|---|
| lead | 15.3 | +0.02 [+0.01, +0.03] | 0.059 / 0.093 / 0.039 |
| hop1 | 5.3 | -0.26 [-0.30, -0.22] | 0.042 / 0.021 / 0.009 |
| e1 | 4.3 | -0.30 [-0.34, -0.26] | 0.038 / 0.023 / 0.006 |
| rest | 2.1 | -0.11 [-0.13, -0.09] | 0.019 / 0.020 / 0.015 |

## Probe read at layer 38

Unpatched H0 − L1: -1.30 [-1.38, -1.21].

| taken from the H0 run | late heads | early heads |
|---|---|---|
| all control (check) | -0.00 [-0.00, +0.00] (0.99) | -0.00 [-0.00, +0.00] (0.99) |
| all hiding | -0.26 [-0.28, -0.24] (0.99) | -0.40 [-0.43, -0.36] (0.99) |
| queries only | -0.11 [-0.12, -0.09] (0.98) | -0.16 [-0.19, -0.14] (0.98) |
| instruction tokens only | -0.04 [-0.05, -0.04] (0.99) | -0.10 [-0.12, -0.09] (1.00) |
| question keys only | -0.01 [-0.01, -0.00] (0.99) | +0.01 [+0.00, +0.01] (1.00) |
| question values only | -0.07 [-0.08, -0.07] (0.98) | -0.08 [-0.09, -0.08] (0.99) |
| all but queries | -0.11 [-0.12, -0.11] (0.97) | -0.19 [-0.21, -0.17] (1.00) |
| all but instruction tokens | -0.20 [-0.21, -0.18] (0.99) | -0.27 [-0.30, -0.24] (0.99) |
| all but question keys | -0.25 [-0.27, -0.23] (0.99) | -0.39 [-0.42, -0.35] (0.98) |
| all but question values | -0.19 [-0.20, -0.17] (0.99) | -0.31 [-0.34, -0.28] (0.98) |

### No-instruction run: late heads with the part read from one part of the question removed (112 questions)

| part of the question | mean tokens | change in the own-bridge probe |
|---|---|---|
| lead | 15.3 | +0.06 [+0.05, +0.07] |
| hop1 | 5.3 | -0.08 [-0.09, -0.07] |
| e1 | 4.3 | -0.06 [-0.07, -0.05] |
| rest | 2.1 | -0.03 [-0.04, -0.03] |

