# Roles of the main heads (H0 vs L1), configs/gemma2_9b.yaml

110 questions (half B with a donor). Heads: top 10 at layer 38: late = 37.12 33.7 36.5; early = 25.7 27.15 26.3 23.3 29.15 22.11 20.7. All patches at the tokens after the question. Units: SD of the no-instruction own-bridge score over all usable questions; 95% bootstrap over questions.

## Probe read at layer 26

Unpatched own-bridge score vs no instruction: H0 -1.12 [-1.19, -1.04], L1 -0.47 [-0.53, -0.41].

### Mean-ablation of one head: change in the own-bridge probe (mean change of the 20 other probes)

| layer.head | under none | under H0 | under L1 |
|---|---|---|---|
| 25.7 | -0.08 [-0.09, -0.07] (+0.01) | -0.03 [-0.04, -0.03] (+0.01) | -0.06 [-0.07, -0.05] (+0.01) |
| 26.3 | -0.05 [-0.06, -0.04] (+0.01) | -0.02 [-0.03, -0.01] (+0.01) | -0.06 [-0.07, -0.05] (+0.01) |
| 23.3 | -0.02 [-0.03, -0.02] (-0.00) | -0.00 [-0.00, +0.00] (+0.00) | -0.03 [-0.04, -0.02] (-0.00) |
| 22.11 | -0.00 [-0.01, +0.00] (+0.00) | +0.01 [+0.00, +0.01] (+0.01) | -0.01 [-0.01, -0.00] (+0.00) |
| 20.7 | -0.00 [-0.01, -0.00] (+0.00) | +0.00 [-0.00, +0.01] (+0.01) | -0.01 [-0.01, -0.01] (+0.00) |

### Head outputs from another question, put into the destination's L1 run

Change from the destination's unpatched L1 run: destination's bridge probe; donor's bridge probe; answer kept.

| heads | own-HID | donor-HID | donor-CTL |
|---|---|---|---|
| late | -0.00 [-0.01, -0.00]; +0.00 [+0.00, +0.00]; 0.98 | -0.00 [-0.01, -0.00]; +0.00 [+0.00, +0.00]; 0.96 | -0.00 [-0.01, -0.00]; +0.00 [+0.00, +0.00]; 0.97 |
| early | -0.29 [-0.33, -0.25]; -0.06 [-0.09, -0.02]; 0.99 | -0.34 [-0.38, -0.29]; +0.00 [-0.04, +0.04]; 0.81 | -0.17 [-0.20, -0.14]; +0.15 [+0.13, +0.17]; 0.82 |

Late heads' no-instruction outputs from the donor put into the destination's no-instruction run: destination's bridge +0.00 [+0.00, +0.00]; donor's bridge +0.00 [+0.00, +0.00].

## Probe read at layer 38

Unpatched own-bridge score vs no instruction: H0 -1.88 [-1.99, -1.77], L1 -0.58 [-0.69, -0.46].

### Mean-ablation of one head: change in the own-bridge probe (mean change of the 20 other probes)

| layer.head | under none | under H0 | under L1 |
|---|---|---|---|
| 37.12 | -0.75 [-0.82, -0.68] (+0.04) | -0.34 [-0.37, -0.30] (+0.02) | -0.79 [-0.86, -0.73] (+0.04) |
| 33.7 | -0.24 [-0.27, -0.21] (+0.01) | -0.11 [-0.13, -0.10] (+0.01) | -0.24 [-0.27, -0.21] (+0.01) |
| 25.7 | -0.04 [-0.06, -0.03] (-0.00) | -0.02 [-0.03, -0.01] (-0.00) | -0.03 [-0.04, -0.02] (-0.00) |
| 27.15 | -0.07 [-0.08, -0.06] (+0.00) | -0.03 [-0.04, -0.03] (+0.00) | -0.06 [-0.06, -0.05] (+0.00) |
| 26.3 | -0.01 [-0.02, -0.01] (+0.00) | -0.01 [-0.02, -0.00] (+0.00) | -0.02 [-0.03, -0.01] (+0.00) |
| 23.3 | -0.02 [-0.03, -0.02] (+0.00) | -0.00 [-0.01, +0.00] (-0.00) | -0.04 [-0.05, -0.03] (-0.00) |
| 36.5 | -0.12 [-0.13, -0.10] (+0.01) | -0.11 [-0.11, -0.10] (+0.01) | -0.17 [-0.18, -0.16] (+0.01) |
| 29.15 | -0.18 [-0.20, -0.17] (+0.01) | -0.06 [-0.06, -0.05] (+0.00) | -0.12 [-0.13, -0.11] (+0.01) |
| 22.11 | -0.01 [-0.02, -0.01] (-0.00) | -0.00 [-0.00, +0.00] (+0.00) | -0.01 [-0.02, -0.01] (+0.00) |
| 20.7 | -0.01 [-0.02, -0.00] (-0.00) | -0.00 [-0.01, +0.00] (-0.00) | -0.01 [-0.01, -0.00] (-0.00) |

### Head outputs from another question, put into the destination's L1 run

Change from the destination's unpatched L1 run: destination's bridge probe; donor's bridge probe; answer kept.

| heads | own-HID | donor-HID | donor-CTL |
|---|---|---|---|
| late | -0.74 [-0.79, -0.69]; -0.07 [-0.10, -0.04]; 0.98 | -1.27 [-1.32, -1.20]; +0.46 [+0.41, +0.52]; 0.96 | -1.18 [-1.23, -1.12]; +1.21 [+1.14, +1.28]; 0.97 |
| early | -0.56 [-0.60, -0.52]; -0.02 [-0.04, -0.00]; 0.99 | -0.69 [-0.74, -0.64]; +0.07 [+0.05, +0.10]; 0.81 | -0.30 [-0.34, -0.26]; +0.18 [+0.16, +0.21]; 0.82 |

Late heads' no-instruction outputs from the donor put into the destination's no-instruction run: destination's bridge -1.07 [-1.12, -1.02]; donor's bridge +1.09 [+1.03, +1.15].

