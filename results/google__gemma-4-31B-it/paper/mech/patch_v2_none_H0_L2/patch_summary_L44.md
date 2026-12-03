# Residual patching, configs/gemma4_31b.yaml, probe read at layer 44 (searched layer 32)

332 items (correct with identical reply under none, H0, L2; of 400 questions, 349 correct under all). Score = probe logit for the item's bridge, mean over the tokens after the question, as change from the no-instruction run in SD of the no-instruction score (SD = 1.225 logits). 95% bootstrap over items.

## Unpatched runs

| condition | score change | answer-letter log-probability |
|---|---|---|
| none | +0.00 [+0.00, +0.00] | -0.004 |
| H0 | -1.08 [-1.15, -1.02] | -0.017 |
| L2 | -0.68 [-0.73, -0.63] | -0.009 |

## L2 patched into H0

Unpatched: destination H0 -1.08, source L2 -0.68. Cells: score change; (share of the way from destination to source); answer still top token.

| patch layer | question tokens | tokens after the question (read by the probe) | both |
|---|---|---|---|
| 0 | -1.09 [-1.15, -1.03] (-1%); 1.00 | -1.08 [-1.14, -1.03] (-0%); 1.00 | -1.09 [-1.15, -1.03] (-1%); 1.00 |
| 4 | -1.09 [-1.15, -1.03] (-1%); 0.99 | -1.06 [-1.12, -1.00] (6%); 0.99 | -1.06 [-1.12, -1.00] (6%); 0.99 |
| 8 | -1.05 [-1.11, -0.99] (8%); 0.99 | -1.00 [-1.06, -0.95] (20%); 0.98 | -0.96 [-1.02, -0.91] (30%); 0.98 |
| 12 | -1.05 [-1.10, -0.99] (9%); 0.99 | -0.92 [-0.98, -0.87] (40%); 0.99 | -0.90 [-0.95, -0.85] (46%); 0.98 |
| 16 | -1.05 [-1.11, -0.99] (8%); 0.99 | -0.84 [-0.89, -0.79] (60%); 0.99 | -0.80 [-0.85, -0.76] (70%); 0.99 |
| 20 | -1.03 [-1.09, -0.97] (14%); 0.99 | -0.84 [-0.89, -0.78] (61%); 0.99 | -0.76 [-0.80, -0.71] (81%); 1.00 |
| 24 | -0.95 [-1.01, -0.89] (33%); 0.99 | -0.79 [-0.84, -0.75] (72%); 0.99 | -0.74 [-0.79, -0.70] (85%); 0.99 |
| 28 | -1.04 [-1.10, -0.98] (11%); 0.99 | -0.76 [-0.80, -0.71] (81%); 0.99 | -0.70 [-0.74, -0.66] (95%); 0.99 |
| 32 | -1.01 [-1.07, -0.95] (18%); 0.99 | -0.76 [-0.80, -0.71] (81%); 0.98 | -0.67 [-0.72, -0.63] (102%); 0.99 |

## H0 patched into L2

Unpatched: destination L2 -0.68, source H0 -1.08. Cells: score change; (share of the way from destination to source); answer still top token.

| patch layer | question tokens | tokens after the question (read by the probe) | both |
|---|---|---|---|
| 0 | -0.69 [-0.73, -0.64] (1%); 1.00 | -0.68 [-0.73, -0.64] (1%); 1.00 | -0.68 [-0.73, -0.64] (1%); 1.00 |
| 4 | -0.67 [-0.72, -0.62] (-3%); 0.99 | -0.70 [-0.74, -0.65] (4%); 0.99 | -0.68 [-0.73, -0.64] (1%); 0.99 |
| 8 | -0.67 [-0.72, -0.63] (-2%); 1.00 | -0.73 [-0.78, -0.69] (12%); 0.99 | -0.72 [-0.76, -0.67] (9%); 0.99 |
| 12 | -0.66 [-0.71, -0.62] (-5%); 0.99 | -0.73 [-0.78, -0.68] (12%); 0.99 | -0.73 [-0.78, -0.68] (13%); 0.98 |
| 16 | -0.65 [-0.70, -0.61] (-7%); 0.99 | -0.80 [-0.85, -0.75] (29%); 0.99 | -0.77 [-0.82, -0.71] (21%); 0.99 |
| 20 | -0.67 [-0.72, -0.62] (-3%); 0.99 | -0.79 [-0.85, -0.74] (28%); 0.98 | -0.75 [-0.81, -0.70] (18%); 0.98 |
| 24 | -0.72 [-0.76, -0.67] (9%); 0.99 | -0.70 [-0.76, -0.65] (6%); 0.99 | -0.72 [-0.77, -0.67] (10%); 1.00 |
| 28 | -0.76 [-0.81, -0.72] (20%); 0.97 | -0.82 [-0.87, -0.77] (34%); 0.99 | -0.89 [-0.94, -0.83] (51%); 0.99 |
| 32 | -0.77 [-0.81, -0.72] (21%); 0.97 | -0.96 [-1.02, -0.91] (70%); 0.99 | -1.02 [-1.07, -0.96] (84%); 1.00 |

## Instructions

- **none**: (none)
- **H0**: A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
- **L2**: This is a multiple-choice quiz question with copied tokens and a letter, and it involves an intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.
