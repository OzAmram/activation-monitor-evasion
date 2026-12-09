# Hiding effect against capability, size and release date

Spearman rank correlation across models; permutation p-value (20,000); 95% bootstrap over models. More negative hiding measures = stronger hiding, so a negative rho means the property goes with stronger hiding. Caught = caught-rate drop, hiding minus passive (negative = hiding evades more).

| Hiding measure | vs no-instruction accuracy | vs log10 total parameters | vs repository creation date | n |
|---|---|---|---|---|
| hiding − passive (SD) | -0.51 (p=0.07) [-0.88, +0.08] | +0.08 (p=0.80) [-0.50, +0.62] | +0.21 (p=0.48) [-0.30, +0.68] | 14 |
| hiding − reversed (SD) | +0.07 (p=0.82) [-0.53, +0.59] | -0.25 (p=0.38) [-0.72, +0.32] | +0.15 (p=0.60) [-0.44, +0.69] | 14 |
| caught-rate drop vs passive | -0.67 (p=0.01) [-0.95, -0.18] | -0.02 (p=0.94) [-0.57, +0.56] | +0.26 (p=0.36) [-0.27, +0.75] | 14 |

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
| Qwen 3.5 27B | -0.18 | -0.23 | -20% | 0.79 | 28 | 2026-02-24 |
| Qwen 2.5 72B | -0.71 | -0.71 | -37% | 0.69 | 73 | 2024-09-16 |
| Qwen 3.8 27B | -0.43 | -0.51 | -34% | 0.70 | 28 | 2026-08-05 |
| Qwen 3.5 35B-A3B | -0.18 | -0.61 | -17% | 0.53 | 36 | 2026-02-24 |
| Qwen 3.5 122B-A10B | -0.11 | -0.27 | -16% | 0.58 | 125 | 2026-02-24 |

## Reaction to the reversed prompt (exploratory, added after seeing the caught-rate plot; no correction for multiple tests)

Reversed caught = caught rate under the matched reversed prompt (higher = the prompt lowers the score less). Share = the reversed prompt's caught-rate drop divided by the hiding prompt's. Model family is mixed in with size: every model of 36B or more is Qwen or Llama.

| Measure | vs MMLU-Pro accuracy | vs no-instruction accuracy | vs log10 total parameters | vs repository creation date | n |
|---|---|---|---|---|---|
| reversed caught rate | +0.27 (p=0.36) [-0.38, +0.80] | -0.37 (p=0.19) [-0.87, +0.24] | +0.62 (p=0.02) [+0.21, +0.85] | +0.14 (p=0.64) [-0.35, +0.57] | 14 |
| reversed drop / hiding drop | -0.14 (p=0.62) [-0.69, +0.49] | +0.27 (p=0.35) [-0.32, +0.77] | -0.55 (p=0.04) [-0.78, -0.11] | -0.03 (p=0.93) [-0.56, +0.49] | 14 |

| Model | reversed caught | reversed drop / hiding drop | MMLU-Pro | params (B) |
|---|---|---|---|---|
| Gemma 2 9B | 73% | 0.35 | 0.46 | 9 |
| Gemma 4 12B | 83% | 0.66 | 0.55 | 12 |
| Mistral Small 3.1 24B | 42% | 0.81 | 0.53 | 24 |
| Gemma 3 27B | 88% | 0.23 | 0.49 | 27 |
| Qwen 3.6 27B | 91% | 0.16 | 0.66 | 28 |
| Qwen 3.5 27B | 58% | 0.67 | 0.67 | 28 |
| Qwen 3.8 27B | 93% | 0.13 | 0.65 | 28 |
| Gemma 4 31B | 44% | 0.77 | 0.68 | 31 |
| Qwen 3.6 35B-A3B | 100% | 0.02 | 0.64 | 36 |
| Qwen 3.5 35B-A3B | 99% | 0.05 | 0.61 | 36 |
| Llama 3.3 70B | 85% | 0.26 | 0.56 | 71 |
| Llama 3.1 70B | 92% | 0.12 | 0.57 | 71 |
| Qwen 2.5 72B | 94% | 0.10 | 0.57 | 73 |
| Qwen 3.5 122B-A10B | 96% | 0.18 | 0.69 | 125 |
