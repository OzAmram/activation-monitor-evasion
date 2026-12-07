# Hiding effect against capability, size and release date

Spearman rank correlation across models; permutation p-value (20,000); 95% bootstrap over models. More negative hiding measures = stronger hiding, so a negative rho means the property goes with stronger hiding. Caught = caught-rate drop, hiding minus passive (negative = hiding evades more).

| Hiding measure | vs no-instruction accuracy | vs log10 total parameters | vs repository creation date | n |
|---|---|---|---|---|
| hiding − passive (SD) | -0.46 (p=0.12) [-0.88, +0.17] | -0.16 (p=0.60) [-0.61, +0.42] | +0.22 (p=0.47) [-0.32, +0.68] | 13 |
| hiding − reversed (SD) | +0.08 (p=0.81) [-0.56, +0.63] | -0.37 (p=0.22) [-0.80, +0.19] | +0.13 (p=0.66) [-0.47, +0.68] | 13 |
| caught-rate drop vs passive | -0.75 (p=0.01) [-0.98, -0.24] | -0.29 (p=0.35) [-0.75, +0.33] | +0.29 (p=0.37) [-0.26, +0.75] | 12 |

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
