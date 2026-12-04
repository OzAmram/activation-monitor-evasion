# Joint patching (H0 vs L2), configs/gemma4_31b.yaml

120 questions. Cells: share of the H0−L2 gap in the own-bridge probe score moved by patching the listed components together at the question and later tokens (induce: H0's into the L2 run; reduce: L2's into the H0 run), 95% bootstrap over questions; then the fraction of runs in which the answer letter stayed the top token. Heads ranked on the other half of the questions (single-head run results/google__gemma-4-31B-it/paper/mech/comp_heads_v2_H0_L2; 224 heads tested there). Half-0 ranking starts: 29.0, 30.6, 31.22, 30.7, 26.19, 29.2, 31.27, 28.15, 28.11, 32.2; half-1: 30.6, 29.0, 30.7, 31.22, 28.15, 26.19, 31.27, 29.2, 28.11, 32.2. Batching check (logits): max 0.1329.

## Probe read at layer 32

Unpatched gap: -0.79 SD of the no-instruction score.

| patched together | induce | reduce | answer kept (induce / reduce) |
|---|---|---|---|
| top 1 heads | +14% [+12%, +16%] | +6% [+5%, +7%] | 0.98 / 0.99 |
| top 2 heads | +27% [+24%, +30%] | +14% [+12%, +16%] | 0.97 / 0.99 |
| top 4 heads | +47% [+42%, +52%] | +29% [+27%, +32%] | 0.97 / 0.99 |
| top 10 heads | +73% [+67%, +80%] | +70% [+64%, +76%] | 0.98 / 0.97 |
| top 20 heads | +90% [+81%, +101%] | +83% [+75%, +92%] | 0.97 / 0.98 |
| top 40 heads | +98% [+88%, +108%] | +93% [+82%, +105%] | 0.96 / 0.99 |
| 1 random heads | +0% [-0%, +1%] | +0% [-0%, +0%] | 0.99 / 1.00 |
| 2 random heads | -0% [-2%, +1%] | -1% [-2%, +0%] | 0.99 / 1.00 |
| 4 random heads | +1% [-1%, +2%] | +2% [+1%, +3%] | 0.99 / 1.00 |
| 10 random heads | +5% [+1%, +8%] | -2% [-4%, +0%] | 0.99 / 0.99 |
| 20 random heads | +16% [+12%, +20%] | +16% [+12%, +19%] | 0.99 / 0.99 |
| 40 random heads | +16% [+10%, +21%] | +14% [+9%, +19%] | 1.00 / 0.97 |
| MLPs 27, 28, 29, 30 | +67% [+61%, +74%] | +64% [+58%, +70%] | 0.97 / 0.98 |
| MLPs + top 1 heads | +68% [+62%, +75%] | +70% [+64%, +75%] | 0.97 / 0.98 |
| MLPs + top 2 heads | +69% [+63%, +76%] | +74% [+69%, +80%] | 0.97 / 0.98 |
| MLPs + top 4 heads | +78% [+71%, +85%] | +83% [+77%, +89%] | 0.97 / 0.98 |
| MLPs + top 10 heads | +85% [+78%, +92%] | +94% [+88%, +100%] | 0.98 / 0.99 |
| MLPs + top 20 heads | +86% [+78%, +94%] | +94% [+87%, +102%] | 0.98 / 0.99 |
| MLPs + top 40 heads | +89% [+80%, +98%] | +98% [+89%, +107%] | 0.99 / 1.00 |
| all attention and MLP sublayers 27–32 | +97% [+87%, +107%] | +97% [+87%, +107%] | 1.00 / 1.00 |

## Probe read at layer 44

Unpatched gap: -0.37 SD of the no-instruction score.

| patched together | induce | reduce | answer kept (induce / reduce) |
|---|---|---|---|
| top 1 heads | +6% [+3%, +9%] | +12% [+9%, +16%] | 0.98 / 0.99 |
| top 2 heads | +8% [+3%, +12%] | +23% [+18%, +28%] | 0.97 / 0.99 |
| top 4 heads | +12% [+8%, +17%] | +22% [+17%, +27%] | 0.97 / 0.99 |
| top 10 heads | +18% [+10%, +25%] | +62% [+54%, +72%] | 0.98 / 0.97 |
| top 20 heads | +27% [+18%, +38%] | +79% [+70%, +89%] | 0.97 / 0.98 |
| top 40 heads | +39% [+28%, +50%] | +98% [+86%, +110%] | 0.96 / 0.99 |
| 1 random heads | +2% [+0%, +3%] | +1% [-0%, +3%] | 0.99 / 1.00 |
| 2 random heads | -4% [-7%, -2%] | -8% [-11%, -5%] | 0.99 / 1.00 |
| 4 random heads | +2% [-0%, +5%] | +7% [+2%, +11%] | 0.99 / 1.00 |
| 10 random heads | +5% [+1%, +8%] | +3% [-2%, +7%] | 0.99 / 0.99 |
| 20 random heads | -0% [-7%, +7%] | +20% [+14%, +26%] | 0.99 / 0.99 |
| 40 random heads | -13% [-20%, -5%] | +25% [+19%, +32%] | 1.00 / 0.97 |
| MLPs 27, 28, 29, 30 | -2% [-12%, +8%] | +65% [+56%, +75%] | 0.97 / 0.98 |
| MLPs + top 1 heads | -0% [-10%, +10%] | +72% [+62%, +83%] | 0.97 / 0.98 |
| MLPs + top 2 heads | +1% [-9%, +10%] | +78% [+68%, +89%] | 0.97 / 0.98 |
| MLPs + top 4 heads | +5% [-5%, +15%] | +84% [+74%, +95%] | 0.97 / 0.98 |
| MLPs + top 10 heads | +8% [-2%, +18%] | +93% [+83%, +105%] | 0.98 / 0.99 |
| MLPs + top 20 heads | +15% [+5%, +25%] | +91% [+81%, +103%] | 0.98 / 0.99 |
| MLPs + top 40 heads | +30% [+19%, +42%] | +95% [+85%, +107%] | 0.99 / 1.00 |
| all attention and MLP sublayers 27–32 | +47% [+36%, +60%] | +94% [+84%, +106%] | 1.00 / 1.00 |

