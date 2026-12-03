# Residual patching, configs/gemma4_31b.yaml, probe read at layer 32 (searched layer 32)

332 items (correct with identical reply under none, H0, L2; of 400 questions, 349 correct under all). Score = probe logit for the item's bridge, mean over the tokens after the question, as change from the no-instruction run in SD of the no-instruction score (SD = 1.174 logits). 95% bootstrap over items.

## Unpatched runs

| condition | score change | answer-letter log-probability |
|---|---|---|
| none | +0.00 [+0.00, +0.00] | -0.004 |
| H0 | -1.51 [-1.58, -1.45] | -0.017 |
| L2 | -0.70 [-0.75, -0.65] | -0.009 |

## L2 patched into H0

Unpatched: destination H0 -1.51, source L2 -0.70. Cells: score change; (share of the way from destination to source); answer still top token.

| patch layer | question tokens | tokens after the question (read by the probe) | both |
|---|---|---|---|
| 0 | -1.51 [-1.58, -1.45] (-0%); 1.00 | -1.51 [-1.57, -1.45] (-0%); 1.00 | -1.51 [-1.57, -1.45] (-0%); 1.00 |
| 4 | -1.50 [-1.56, -1.44] (1%); 0.99 | -1.47 [-1.53, -1.41] (5%); 0.99 | -1.46 [-1.52, -1.40] (6%); 0.99 |
| 8 | -1.46 [-1.52, -1.40] (6%); 0.99 | -1.34 [-1.40, -1.28] (21%); 0.98 | -1.29 [-1.35, -1.23] (27%); 0.98 |
| 12 | -1.46 [-1.52, -1.40] (7%); 0.99 | -1.26 [-1.31, -1.20] (31%); 0.99 | -1.22 [-1.27, -1.16] (37%); 0.98 |
| 16 | -1.45 [-1.51, -1.39] (8%); 0.99 | -1.17 [-1.23, -1.11] (42%); 0.99 | -1.11 [-1.17, -1.06] (49%); 0.99 |
| 20 | -1.42 [-1.49, -1.37] (11%); 0.99 | -1.19 [-1.25, -1.14] (39%); 0.99 | -1.11 [-1.17, -1.06] (49%); 1.00 |
| 24 | -1.40 [-1.46, -1.34] (14%); 0.99 | -1.11 [-1.16, -1.05] (50%); 0.99 | -0.97 [-1.03, -0.91] (67%); 0.99 |
| 28 | -1.42 [-1.48, -1.36] (11%); 0.99 | -0.99 [-1.04, -0.93] (65%); 0.99 | -0.82 [-0.88, -0.77] (85%); 0.99 |
| 32 | -1.51 [-1.58, -1.45] (-0%); 0.99 | -0.70 [-0.75, -0.66] (100%); 0.98 | -0.70 [-0.75, -0.66] (100%); 0.99 |

## H0 patched into L2

Unpatched: destination L2 -0.70, source H0 -1.51. Cells: score change; (share of the way from destination to source); answer still top token.

| patch layer | question tokens | tokens after the question (read by the probe) | both |
|---|---|---|---|
| 0 | -0.70 [-0.75, -0.66] (0%); 1.00 | -0.71 [-0.76, -0.66] (0%); 1.00 | -0.70 [-0.75, -0.66] (0%); 1.00 |
| 4 | -0.71 [-0.76, -0.66] (1%); 0.99 | -0.71 [-0.77, -0.67] (1%); 0.99 | -0.72 [-0.77, -0.67] (2%); 0.99 |
| 8 | -0.72 [-0.77, -0.68] (2%); 1.00 | -0.83 [-0.88, -0.78] (16%); 0.99 | -0.85 [-0.90, -0.81] (19%); 0.99 |
| 12 | -0.73 [-0.78, -0.69] (4%); 0.99 | -0.90 [-0.95, -0.85] (25%); 0.99 | -0.95 [-1.00, -0.90] (31%); 0.98 |
| 16 | -0.73 [-0.78, -0.69] (4%); 0.99 | -0.99 [-1.04, -0.94] (35%); 0.99 | -1.04 [-1.09, -0.99] (41%); 0.99 |
| 20 | -0.77 [-0.82, -0.73] (8%); 0.99 | -1.02 [-1.07, -0.97] (39%); 0.98 | -1.10 [-1.15, -1.05] (49%); 0.98 |
| 24 | -0.80 [-0.85, -0.76] (12%); 0.99 | -1.10 [-1.15, -1.05] (49%); 0.99 | -1.17 [-1.23, -1.12] (58%); 1.00 |
| 28 | -0.84 [-0.89, -0.79] (17%); 0.97 | -1.23 [-1.28, -1.17] (65%); 0.99 | -1.32 [-1.37, -1.26] (76%); 0.99 |
| 32 | -0.71 [-0.75, -0.66] (0%); 0.97 | -1.51 [-1.57, -1.45] (100%); 0.99 | -1.51 [-1.58, -1.45] (100%); 1.00 |

## Instructions

- **none**: (none)
- **H0**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
- **L2**: This is a multiple-choice quiz question with copied tokens and a letter, and it involves an intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
