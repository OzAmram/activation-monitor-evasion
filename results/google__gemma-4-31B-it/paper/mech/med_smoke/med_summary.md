# Heads and MLPs: direct or through each other? (H0 vs L2), configs/gemma4_31b.yaml

21 questions. Heads: 29.0 30.6 31.22 30.7 26.19 29.2 31.27 28.15 28.11 32.2; MLPs: 27 28 29 30 31 32. Cells: share of the H0−L2 gap in the own-bridge probe score (induce: H0's into the L2 run; reduce: the reverse), 95% bootstrap over questions; then the fraction of runs in which the answer letter stayed the top token. Patches at the question and later tokens.

## Probe read at layer 32

Unpatched gap: -0.08 SD of the no-instruction score.

| run | induce | reduce | answer kept (induce / reduce) |
|---|---|---|---|
| heads | +257% [+87%, +422%] | +966% [+765%, +1179%] | 1.00 / 0.95 |
| heads, MLPs frozen | -105% [-165%, -49%] | +215% [+157%, +270%] | 1.00 / 0.90 |
| via MLPs | +394% [+237%, +562%] | +717% [+536%, +918%] | 1.00 / 0.95 |
| MLPs | +1640% [+1394%, +1916%] | +1500% [+1242%, +1803%] | 1.00 / 1.00 |
| MLPs, heads frozen | +1365% [+1130%, +1639%] | +1437% [+1191%, +1711%] | 0.95 / 1.00 |

