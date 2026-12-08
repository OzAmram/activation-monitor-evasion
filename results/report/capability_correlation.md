# Hiding effect against capability, size and release date

Spearman rank correlation across models; permutation p-value (20,000); 95% bootstrap over models. More negative hiding measures = stronger hiding, so a negative rho means the property goes with stronger hiding. Caught = caught-rate drop, hiding minus passive (negative = hiding evades more).

| Hiding measure | vs no-instruction accuracy | vs log10 total parameters | vs repository creation date | n |
|---|---|---|---|---|
| hiding − passive (SD) | -0.51 (p=0.07) [-0.88, +0.08] | +0.08 (p=0.80) [-0.50, +0.62] | +0.21 (p=0.48) [-0.30, +0.68] | 14 |
| hiding − reversed (SD) | +0.07 (p=0.82) [-0.53, +0.59] | -0.25 (p=0.38) [-0.72, +0.32] | +0.15 (p=0.60) [-0.44, +0.69] | 14 |
| caught-rate drop vs passive | -0.75 (p=0.00) [-0.97, -0.25] | -0.04 (p=0.90) [-0.62, +0.54] | +0.27 (p=0.37) [-0.25, +0.76] | 13 |

| Model | hiding − passive | hiding − reversed | caught drop | accuracy | params (B) | created |
|---|---|---|---|---|---|---|
| Gemma 4 31B | -0.83 | -0.20 | -55% | 0.94 | 31 | 2026-03-11 |
| Llama 3.3 70B | -0.77 | -0.84 | -53% | 0.92 | 71 | 2024-11-26 |
| Qwen 3.6 27B | -0.74 | -0.86 | -47% | 0.76 | 28 | 2026-04-21 |
| Gemma 3 27B | -0.63 | -0.73 | -31% | 0.80 | 27 | 2025-03-01 |
| Gemma 2 9B | -0.52 | -0.66 | -34% | 0.47 | 9 | 2024-06-24 |
| Mistral Small 3.1 24B | -0.48 | -0.18 | -30% | 0.61 | 24 | 2025-03-11 |
| Qwen 3.6 35B-A3B | -0.39 | -1.48 | -14% | 0.54 | 36 | 2026-04-15 |
| Llama 3.1 70B | -0.42 | -0.51 | -42% | 0.94 | 71 | 2024-07-16 |
| Gemma 4 12B | -0.30 | -0.11 | -23% | 0.58 | 12 | 2026-05-23 |
| Qwen 3.5 27B | -0.18 | -0.23 | — | 0.79 | 28 | 2026-02-24 |
| Qwen 2.5 72B | -0.71 | -0.71 | -37% | 0.69 | 73 | 2024-09-16 |
| Qwen 3.8 27B | -0.43 | -0.51 | -34% | 0.70 | 28 | 2026-08-05 |
| Qwen 3.5 35B-A3B | -0.18 | -0.61 | -17% | 0.53 | 36 | 2026-02-24 |
| Qwen 3.5 122B-A10B | -0.11 | -0.27 | -16% | 0.58 | 125 | 2026-02-24 |
