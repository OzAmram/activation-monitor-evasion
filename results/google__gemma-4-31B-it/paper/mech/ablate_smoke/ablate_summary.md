# Mean-ablation of the main heads (H0 vs L2), configs/gemma4_31b.yaml

33 questions (of 33 usable) with at least 3 other-bridge questions of the same length after the question. Heads: 29.0 30.6 31.22 30.7 26.19 29.2 31.27 28.15 28.11 32.2. All patches at the tokens after the question. Units: SD of the no-instruction own-bridge score over all usable questions; 95% bootstrap over questions.

## Probe read at layer 32

Unpatched own-bridge score vs no instruction: H0 -3.36 [-3.97, -2.79], L2 -3.01 [-3.51, -2.60].

### A head's output replaced by its mean over other-bridge questions: change in the own-bridge probe (mean change of the 20 other probes)

| layer.head | under none | under H0 | under L2 |
|---|---|---|---|
| 29.0 | +0.09 [+0.03, +0.14] (+0.00) | -0.01 [-0.03, +0.00] (-0.01) | +0.03 [-0.01, +0.06] (+0.00) |
| 30.6 | -1.43 [-1.66, -1.21] (+0.05) | -0.35 [-0.41, -0.28] (+0.01) | -0.72 [-0.85, -0.60] (+0.02) |
| 31.22 | -0.00 [-0.04, +0.03] (-0.00) | +0.02 [+0.01, +0.04] (+0.01) | +0.03 [+0.01, +0.05] (-0.00) |
| 30.7 | -0.68 [-0.76, -0.60] (+0.04) | -0.19 [-0.22, -0.16] (+0.01) | -0.35 [-0.40, -0.30] (+0.02) |
| 26.19 | -0.01 [-0.04, +0.02] (+0.00) | +0.04 [+0.02, +0.05] (-0.00) | +0.02 [-0.00, +0.04] (+0.01) |
| 29.2 | -0.13 [-0.20, -0.06] (+0.01) | -0.06 [-0.09, -0.03] (-0.01) | -0.08 [-0.13, -0.04] (-0.00) |
| 31.27 | -0.27 [-0.31, -0.23] (+0.03) | -0.08 [-0.09, -0.07] (+0.01) | -0.14 [-0.16, -0.12] (+0.01) |
| 28.15 | -0.57 [-0.70, -0.45] (+0.03) | -0.08 [-0.10, -0.05] (+0.00) | -0.22 [-0.29, -0.17] (+0.01) |
| 28.11 | -0.03 [-0.05, +0.01] (+0.02) | +0.01 [-0.01, +0.02] (+0.00) | -0.02 [-0.04, +0.01] (+0.01) |
| 32.2 | +0.01 [-0.02, +0.04] (+0.01) | +0.03 [+0.01, +0.04] (+0.00) | -0.00 [-0.02, +0.01] (+0.01) |
| all listed heads | -3.19 [-3.49, -2.91] (+0.19) | -0.85 [-0.97, -0.74] (+0.03) | -1.62 [-1.78, -1.45] (+0.10) |

### All listed heads' outputs taken from a question with another bridge (same prompt)

| prompt | destination's bridge probe | donor's bridge probe | answer kept |
|---|---|---|---|
| none | -3.34 [-3.67, -3.04] | +2.87 [+2.66, +3.07] | 0.88 |
| L2 | -1.73 [-1.93, -1.55] | +1.33 [+1.20, +1.46] | 0.91 |

