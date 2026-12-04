# Hiding vs matched reversed control, and the part specific to the own bridge

Hiding − control, in SD of the no-instruction own-bridge score: each prompt's drop on the questions correct under all three conditions (n), times min(1, its accuracy / accuracy without instruction); 95% paired bootstrap over first-hop facts. Own = the question's own bridge probe; adjusted = own minus the mean of the other same-type bridges' probes (decoy left out).

| Model | Passive control: own | Passive: adjusted | Reversed control: own | Reversed: adjusted | n (reversed) | Accuracy none / hiding / reversed |
|---|---|---|---|---|---|---|
| Gemma 4 31B | -0.82 [-0.87, -0.78] | -0.44 [-0.48, -0.39] | -0.20 [-0.23, -0.18] | -0.19 [-0.21, -0.17] | 918 | 0.94 / 0.92 / 0.94 |
| Llama 3.3 70B | -0.77 [-0.82, -0.71] | -0.22 [-0.28, -0.16] | -0.84 [-0.89, -0.79] | -0.40 [-0.46, -0.34] | 844 | 0.92 / 0.84 / 0.89 |
| Qwen 3.6 27B | -0.75 [-0.81, -0.69] | -0.38 [-0.43, -0.32] | -0.86 [-0.91, -0.82] | -0.51 [-0.55, -0.47] | 676 | 0.76 / 0.72 / 0.76 |
| Gemma 3 27B | -0.63 [-0.69, -0.57] | -0.35 [-0.41, -0.29] | -0.73 [-0.77, -0.69] | -0.36 [-0.39, -0.33] | 650 | 0.80 / 0.73 / 0.72 |
| Gemma 2 9B | -0.54 [-0.60, -0.47] | -0.21 [-0.27, -0.14] | -0.66 [-0.72, -0.60] | -0.44 [-0.48, -0.39] | 316 | 0.47 / 0.46 / 0.45 |
| Mistral Small 3.1 24B | -0.46 [-0.50, -0.42] | -0.19 [-0.24, -0.16] | -0.18 [-0.19, -0.16] | -0.12 [-0.13, -0.11] | 515 | 0.61 / 0.68 / 0.73 |
| Qwen 3.6 35B-A3B | -0.40 [-0.49, -0.31] | +0.29 [+0.20, +0.38] | -1.48 [-1.58, -1.40] | -0.66 [-0.73, -0.60] | 413 | 0.54 / 0.51 / 0.48 |
| Llama 3.1 70B | -0.42 [-0.45, -0.38] | -0.06 [-0.09, -0.02] | -0.51 [-0.54, -0.47] | -0.21 [-0.24, -0.17] | 822 | 0.94 / 0.82 / 0.89 |
| Gemma 4 12B | -0.31 [-0.35, -0.27] | -0.13 [-0.17, -0.10] | -0.11 [-0.13, -0.09] | -0.13 [-0.15, -0.11] | 431 | 0.58 / 0.48 / 0.49 |
| Qwen 3.5 27B | — | — | -0.23 [-0.25, -0.21] | -0.06 [-0.08, -0.05] | 658 | 0.79 / 0.71 / 0.73 |
