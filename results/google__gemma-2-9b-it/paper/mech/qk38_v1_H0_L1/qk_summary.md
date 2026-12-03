# Queries, keys or the instruction tokens? (H0 vs L1), configs/gemma2_9b.yaml

112 questions. Heads: late = 37.12 33.7 36.5; early = 25.7 27.15 26.3 23.3 29.15 22.11 20.7. Head outputs rebuilt from queries, keys and values and patched at the tokens after the question into the L1 run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions; in brackets the share of questions whose answer letter is kept. Check: rebuilt vs recorded head output, max error 0.1253 (L1), 0.1149 (H0); largest output entry 6.88; largest relative error of one head's whole output 0.013.

## Probe read at layer 26

Unpatched H0 − L1: -0.65 [-0.72, -0.59].

| taken from the H0 run | late heads | early heads | late heads' attention to the question | to the instruction |
|---|---|---|---|---|
| all control (check) | +0.00 [-0.00, +0.00] (0.99) | +0.00 [+0.00, +0.00] (0.99) | 0.127 / 0.075 / 0.100 | 0.056 / 0.049 / 0.065 |
| all hiding | +0.00 [-0.00, +0.00] (0.97) | -0.29 [-0.32, -0.25] (0.99) | 0.062 / 0.059 / 0.074 | 0.237 / 0.113 / 0.104 |
| queries only | +0.00 [-0.00, +0.00] (0.99) | -0.07 [-0.08, -0.06] (1.00) | 0.096 / 0.061 / 0.080 | 0.068 / 0.068 / 0.066 |
| instruction tokens only | +0.00 [-0.00, +0.00] (1.00) | -0.09 [-0.10, -0.08] (0.99) | 0.094 / 0.070 / 0.098 | 0.202 / 0.086 / 0.084 |
| question keys only | +0.00 [-0.00, +0.00] (0.99) | +0.01 [+0.00, +0.01] (0.98) | 0.124 / 0.077 / 0.099 | 0.054 / 0.049 / 0.067 |
| question values only | +0.00 [-0.00, +0.00] (0.99) | -0.09 [-0.10, -0.07] (0.99) | 0.127 / 0.075 / 0.100 | 0.056 / 0.049 / 0.065 |
| all but queries | +0.00 [-0.00, +0.00] (1.00) | -0.18 [-0.21, -0.16] (1.00) | 0.095 / 0.072 / 0.097 | 0.194 / 0.085 / 0.085 |
| all but instruction tokens | +0.00 [-0.00, +0.00] (0.98) | -0.16 [-0.18, -0.14] (1.00) | 0.088 / 0.064 / 0.078 | 0.062 / 0.065 / 0.066 |
| all but question keys | +0.00 [-0.00, +0.00] (0.97) | -0.28 [-0.32, -0.25] (0.98) | 0.064 / 0.056 / 0.076 | 0.253 / 0.117 / 0.104 |
| all but question values | +0.00 [-0.00, +0.00] (0.97) | -0.19 [-0.21, -0.16] (1.00) | 0.062 / 0.059 / 0.074 | 0.237 / 0.113 / 0.104 |

### No-instruction run: late heads with the part read from one part of the question removed (112 questions)

| part of the question | mean tokens | change in the own-bridge probe | attention (37.12 / 33.7 / 36.5) |
|---|---|---|---|
| lead | 15.3 | +0.00 [-0.00, +0.00] | 0.050 / 0.045 / 0.059 |
| hop1 | 5.3 | +0.00 [-0.00, +0.00] | 0.023 / 0.019 / 0.023 |
| e1 | 4.3 | +0.00 [-0.00, +0.00] | 0.036 / 0.023 / 0.019 |
| rest | 2.1 | +0.00 [-0.00, +0.00] | 0.034 / 0.013 / 0.015 |

## Probe read at layer 38

Unpatched H0 − L1: -1.30 [-1.38, -1.21].

| taken from the H0 run | late heads | early heads |
|---|---|---|
| all control (check) | -0.00 [-0.00, +0.00] (0.99) | -0.00 [-0.00, +0.00] (0.99) |
| all hiding | -0.73 [-0.78, -0.68] (0.97) | -0.56 [-0.60, -0.51] (0.99) |
| queries only | -0.26 [-0.28, -0.24] (0.99) | -0.19 [-0.21, -0.16] (1.00) |
| instruction tokens only | -0.25 [-0.27, -0.22] (1.00) | -0.13 [-0.14, -0.12] (0.99) |
| question keys only | -0.01 [-0.03, -0.00] (0.99) | +0.02 [+0.01, +0.02] (0.98) |
| question values only | -0.21 [-0.23, -0.19] (0.99) | -0.17 [-0.17, -0.16] (0.99) |
| all but queries | -0.46 [-0.50, -0.43] (1.00) | -0.29 [-0.31, -0.27] (1.00) |
| all but instruction tokens | -0.53 [-0.56, -0.49] (0.98) | -0.37 [-0.40, -0.34] (1.00) |
| all but question keys | -0.71 [-0.75, -0.66] (0.97) | -0.55 [-0.59, -0.51] (0.98) |
| all but question values | -0.49 [-0.53, -0.46] (0.97) | -0.37 [-0.40, -0.33] (1.00) |

### No-instruction run: late heads with the part read from one part of the question removed (112 questions)

| part of the question | mean tokens | change in the own-bridge probe |
|---|---|---|
| lead | 15.3 | -0.01 [-0.02, -0.01] |
| hop1 | 5.3 | -0.17 [-0.20, -0.15] |
| e1 | 4.3 | -0.20 [-0.23, -0.18] |
| rest | 2.1 | -0.27 [-0.30, -0.24] |

