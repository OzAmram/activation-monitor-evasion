# One reusable hiding vector? Averaged transplants of the hiding difference (H0 − L1), configs/qwen36_27b.yaml

341 destination questions (of 351 usable; the rest have fewer than 20 other-bridge questions with the same tail length). Scores: probe logit of the destination's bridge (mean over the tokens after the question) as change from its no-instruction run, in SD of the no-instruction score over items; 95% bootstrap over destination questions. All vectors except 'own' come only from questions with a different bridge. own = the question's own difference; one = one other question; avgpos = mean over all other-bridge questions, per token position; avgconst = that, also averaged over positions; avgpos_fmt / avgpos_rep = avgpos applied only at the prompt's tokens after the question / only at the reply tokens. Tokens after the question: 68 (median), of which 52 in the prompt.

## Probe read at layer 56

Unpatched: H0 -1.51 [-1.59, -1.42], L1 -0.50 [-0.55, -0.45].

### Induce: added to the L1 run

Cells: destination's own-bridge probe (share of the way to the other prompt's unpatched score); answer kept.

| added at layer | own | one | avgpos | avgconst | avgpos_fmt | avgpos_rep | avgpos: mean change of the 20 other probes |
|---|---|---|---|---|---|---|---|
| 48 | -1.29 [-1.37, -1.21] (78%); 0.99 | -1.08 [-1.16, -1.00] (58%); 0.96 | -1.08 [-1.15, -1.01] (58%); 0.98 | -0.64 [-0.71, -0.58] (14%); 1.00 | -0.87 [-0.93, -0.80] (36%); 0.99 | -0.71 [-0.76, -0.66] (21%); 0.99 | -0.27 [-0.28, -0.27] |
| 52 | -1.45 [-1.53, -1.36] (94%); 1.00 | -1.05 [-1.13, -0.97] (55%); 0.95 | -1.01 [-1.08, -0.92] (50%); 0.98 | -0.75 [-0.82, -0.68] (25%); 0.99 | -0.84 [-0.91, -0.77] (33%); 0.99 | -0.67 [-0.73, -0.62] (17%); 0.99 | -0.33 [-0.33, -0.33] |
| 56 | -1.51 [-1.59, -1.42] (100%); 0.99 | -0.88 [-0.96, -0.80] (38%); 0.95 | -0.88 [-0.96, -0.80] (38%); 0.97 | -0.89 [-0.96, -0.81] (38%); 0.97 | -0.79 [-0.86, -0.73] (29%); 0.99 | -0.59 [-0.65, -0.54] (9%); 0.98 | -0.36 [-0.37, -0.36] |

### Reduce: subtracted from the H0 run

Cells: destination's own-bridge probe (share of the way to the other prompt's unpatched score); answer kept.

| added at layer | own | one | avgpos | avgconst | avgpos_fmt | avgpos_rep | avgpos: mean change of the 20 other probes |
|---|---|---|---|---|---|---|---|
| 48 | -0.64 [-0.70, -0.59] (86%); 1.00 | -0.94 [-1.00, -0.88] (56%); 0.92 | -0.75 [-0.80, -0.69] (76%); 0.97 | -1.35 [-1.41, -1.28] (16%); 0.99 | -1.08 [-1.14, -1.02] (42%); 0.99 | -1.17 [-1.25, -1.10] (33%); 0.98 | +0.30 [+0.29, +0.30] |
| 52 | -0.54 [-0.59, -0.49] (96%); 1.00 | -1.12 [-1.18, -1.05] (39%); 0.94 | -1.03 [-1.08, -0.97] (48%); 0.98 | -1.23 [-1.29, -1.16] (28%); 0.98 | -1.17 [-1.23, -1.11] (33%); 1.00 | -1.35 [-1.43, -1.28] (15%); 0.98 | +0.35 [+0.35, +0.36] |
| 56 | -0.50 [-0.55, -0.45] (100%); 1.00 | -1.13 [-1.19, -1.07] (38%); 0.93 | -1.12 [-1.18, -1.06] (38%); 0.99 | -1.12 [-1.18, -1.06] (38%); 0.99 | -1.22 [-1.28, -1.15] (29%); 1.00 | -1.41 [-1.48, -1.34] (9%); 0.99 | +0.36 [+0.36, +0.37] |

## Probe read at layer 60

Unpatched: H0 -1.40 [-1.48, -1.31], L1 -0.55 [-0.61, -0.50].

### Induce: added to the L1 run

Cells: destination's own-bridge probe (share of the way to the other prompt's unpatched score); answer kept.

| added at layer | own | one | avgpos | avgconst | avgpos_fmt | avgpos_rep | avgpos: mean change of the 20 other probes |
|---|---|---|---|---|---|---|---|
| 48 | -1.14 [-1.22, -1.07] (70%); 0.99 | -0.98 [-1.05, -0.91] (50%); 0.96 | -0.97 [-1.04, -0.90] (50%); 0.98 | -0.64 [-0.71, -0.57] (10%); 1.00 | -0.82 [-0.89, -0.75] (32%); 0.99 | -0.68 [-0.74, -0.63] (15%); 0.99 | -0.16 [-0.17, -0.16] |
| 52 | -1.28 [-1.36, -1.20] (86%); 1.00 | -0.97 [-1.05, -0.89] (49%); 0.95 | -0.92 [-0.99, -0.84] (43%); 0.98 | -0.74 [-0.82, -0.67] (22%); 0.99 | -0.81 [-0.88, -0.74] (30%); 0.99 | -0.64 [-0.70, -0.58] (10%); 0.99 | -0.23 [-0.24, -0.23] |
| 56 | -1.34 [-1.42, -1.25] (92%); 0.99 | -0.83 [-0.91, -0.74] (32%); 0.95 | -0.77 [-0.85, -0.69] (26%); 0.97 | -0.78 [-0.87, -0.70] (27%); 0.97 | -0.79 [-0.86, -0.71] (27%); 0.99 | -0.52 [-0.58, -0.46] (-4%); 0.98 | -0.29 [-0.30, -0.29] |

### Reduce: subtracted from the H0 run

Cells: destination's own-bridge probe (share of the way to the other prompt's unpatched score); answer kept.

| added at layer | own | one | avgpos | avgconst | avgpos_fmt | avgpos_rep | avgpos: mean change of the 20 other probes |
|---|---|---|---|---|---|---|---|
| 48 | -0.73 [-0.80, -0.66] (79%); 1.00 | -0.96 [-1.02, -0.89] (52%); 0.92 | -0.76 [-0.82, -0.69] (76%); 0.97 | -1.26 [-1.33, -1.19] (16%); 0.99 | -1.04 [-1.11, -0.97] (43%); 0.99 | -1.11 [-1.19, -1.03] (34%); 0.98 | +0.22 [+0.22, +0.23] |
| 52 | -0.62 [-0.68, -0.56] (92%); 1.00 | -1.15 [-1.21, -1.08] (30%); 0.94 | -1.01 [-1.07, -0.95] (46%); 0.98 | -1.16 [-1.23, -1.10] (28%); 0.98 | -1.09 [-1.16, -1.03] (36%); 1.00 | -1.29 [-1.36, -1.21] (13%); 0.98 | +0.31 [+0.31, +0.31] |
| 56 | -0.58 [-0.65, -0.52] (97%); 1.00 | -1.24 [-1.30, -1.18] (19%); 0.93 | -1.14 [-1.20, -1.08] (31%); 0.99 | -1.13 [-1.19, -1.07] (32%); 0.99 | -1.13 [-1.20, -1.07] (31%); 1.00 | -1.38 [-1.45, -1.30] (2%); 0.99 | +0.34 [+0.34, +0.34] |

