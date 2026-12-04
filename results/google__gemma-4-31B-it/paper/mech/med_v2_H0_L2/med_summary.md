# Heads and MLPs: direct or through each other? (H0 vs L2), configs/gemma4_31b.yaml

120 questions. Heads: 29.0 30.6 31.22 30.7 26.19 29.2 31.27 28.15 28.11 32.2; MLPs: 27 28 29 30 31 32. Cells: share of the H0−L2 gap in the own-bridge probe score (induce: H0's into the L2 run; reduce: the reverse), 95% bootstrap over questions; then the fraction of runs in which the answer letter stayed the top token. Patches at the question and later tokens.

## Probe read at layer 32

Unpatched gap: -0.79 SD of the no-instruction score.

| run | induce | reduce | answer kept (induce / reduce) |
|---|---|---|---|
| heads | +73% [+67%, +80%] | +70% [+64%, +76%] | 0.98 / 0.97 |
| heads, MLPs frozen | +23% [+21%, +25%] | +33% [+31%, +36%] | 1.00 / 0.98 |
| via MLPs | +52% [+46%, +58%] | +38% [+34%, +43%] | 0.98 / 0.99 |
| MLPs | +64% [+57%, +71%] | +72% [+65%, +80%] | 0.98 / 0.97 |
| MLPs, heads frozen | +50% [+43%, +57%] | +60% [+53%, +67%] | 0.97 / 0.97 |

## Probe read at layer 44

Unpatched gap: -0.37 SD of the no-instruction score.

| run | induce | reduce | answer kept (induce / reduce) |
|---|---|---|---|
| heads | +18% [+11%, +25%] | +60% [+52%, +70%] | 0.98 / 0.97 |
| heads, MLPs frozen | -1% [-5%, +2%] | +17% [+14%, +21%] | 1.00 / 0.98 |
| via MLPs | +13% [+7%, +19%] | +49% [+41%, +57%] | 0.98 / 0.99 |
| MLPs | +3% [-7%, +13%] | +89% [+79%, +99%] | 0.98 / 0.97 |
| MLPs, heads frozen | -2% [-11%, +8%] | +90% [+80%, +101%] | 0.97 / 0.97 |

