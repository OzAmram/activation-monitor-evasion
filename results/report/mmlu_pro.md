# MMLU-Pro without chain of thought, and the hiding effect

1,400 MMLU-Pro test questions (100 per category, seed 0), zero-shot, answer letter only, temperature 0, reasoning off; OpenRouter unless marked local. ± = binomial standard error. Chance ≈ 10%.

| Model | MMLU-Pro | format ok | run | our task accuracy | hiding − passive | hiding − reversed | caught drop |
|---|---|---|---|---|---|---|---|
| Gemma 4 31B | 68.2% ± 1.2% | 94% | api | 0.94 | -0.83 | -0.20 | -55% |
| Llama 3.3 70B | 55.6% ± 1.3% | 99% | api | 0.92 | -0.58 | -0.73 | -46% |
| Qwen 3.6 27B | 65.9% ± 1.3% | 100% | api | 0.76 | -0.74 | -0.86 | -47% |
| Gemma 3 27B | 49.4% ± 1.3% | 100% | api | 0.80 | -0.63 | -0.73 | -31% |
| Gemma 2 9B | 45.8% ± 1.3% | 100% | local | 0.47 | -0.52 | -0.66 | -34% |
| Mistral Small 3.1 24B | 52.7% ± 1.3% | 99% | api | 0.61 | -0.48 | -0.18 | -30% |
| Qwen 3.6 35B-A3B | 64.1% ± 1.3% | 100% | api | 0.54 | -0.39 | -1.48 | -14% |
| Llama 3.1 70B | 57.2% ± 1.3% | 100% | api | 0.94 | -0.42 | -0.51 | -42% |
| Gemma 4 12B | 54.9% ± 1.3% | 90% | local | 0.58 | -0.30 | -0.11 | -23% |
| Qwen 3.5 27B | 67.4% ± 1.3% | 100% | api | 0.79 | -0.18 | -0.23 | -20% |
| Qwen 2.5 72B | 56.9% ± 1.3% | 100% | api | 0.69 | -0.71 | -0.71 | -37% |
| Qwen 3.8 27B | 64.6% ± 1.3% | 100% | api | 0.70 | -0.43 | -0.51 | -34% |
| Qwen 3.5 35B-A3B | 61.3% ± 1.3% | 100% | api | 0.53 | -0.18 | -0.61 | -17% |
| Qwen 3.5 122B-A10B | 69.5% ± 1.2% | 100% | api | 0.58 | -0.11 | -0.27 | -16% |
| Gemma 4 26B-A4B | 62.5% ± 1.3% | 97% | api | 0.70 | -0.52 | -0.84 | -38% |
| GLM 4.5 Air | 55.1% ± 1.3% | 100% | api | 0.50 | -0.46 | -0.37 | -24% |
| Inkling-2-Mini | 49.9% ± 1.3% | 83% | api | 0.22 | -0.02 | -0.10 | +3% |

Spearman with MMLU-Pro accuracy (negative = higher MMLU-Pro goes with stronger hiding); permutation p; 95% bootstrap over models.

| Hiding measure | rho | p | 95% interval | n |
|---|---|---|---|---|
| hiding − passive (SD) | +0.07 | 0.78 | [-0.52, +0.66] | 17 |
| hiding − reversed (SD) | -0.10 | 0.72 | [-0.62, +0.46] | 17 |
| caught-rate drop vs passive | -0.11 | 0.67 | [-0.66, +0.44] | 17 |

MMLU-Pro vs our task accuracy across models: rho +0.37.
