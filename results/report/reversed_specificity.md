# Hiding vs matched reversed control, and the part specific to the own bridge

Hiding − control, in SD of the no-instruction own-bridge score; questions correct under all three conditions (n); 95% paired bootstrap over first-hop facts. Own = the question's own bridge probe; adjusted = own minus the mean of the other same-type bridges' probes (decoy left out).

| Model | Passive control: own | Passive: adjusted | Reversed control: own | Reversed: adjusted | n (reversed) | Accuracy none / hiding / reversed |
|---|---|---|---|---|---|---|
| Gemma 4 31B | -0.83 [-0.88, -0.79] | -0.43 [-0.48, -0.39] | -0.25 [-0.26, -0.23] | -0.22 [-0.24, -0.21] | 918 | 0.94 / 0.92 / 0.94 |
| Llama 3.3 70B | -0.87 [-0.92, -0.81] | -0.27 [-0.33, -0.20] | -0.94 [-0.99, -0.89] | -0.45 [-0.51, -0.40] | 844 | 0.92 / 0.84 / 0.89 |
| Qwen 3.6 27B | -0.76 [-0.81, -0.71] | -0.38 [-0.44, -0.32] | -0.93 [-0.96, -0.89] | -0.54 [-0.58, -0.50] | 676 | 0.76 / 0.72 / 0.76 |
| Gemma 3 27B | -0.71 [-0.76, -0.66] | -0.40 [-0.45, -0.35] | -0.80 [-0.83, -0.76] | -0.38 [-0.41, -0.36] | 650 | 0.80 / 0.73 / 0.72 |
| Gemma 2 9B | -0.54 [-0.58, -0.48] | -0.20 [-0.26, -0.14] | -0.68 [-0.72, -0.65] | -0.45 [-0.49, -0.41] | 316 | 0.47 / 0.46 / 0.45 |
| Mistral Small 3.1 24B | -0.45 [-0.48, -0.41] | -0.19 [-0.23, -0.15] | -0.18 [-0.19, -0.16] | -0.12 [-0.13, -0.11] | 515 | 0.61 / 0.68 / 0.73 |
| Qwen 3.6 35B-A3B | -0.39 [-0.46, -0.31] | +0.32 [+0.25, +0.40] | -1.58 [-1.64, -1.52] | -0.71 [-0.77, -0.64] | 413 | 0.54 / 0.51 / 0.48 |
| Llama 3.1 70B | -0.48 [-0.51, -0.45] | -0.07 [-0.10, -0.03] | -0.61 [-0.64, -0.58] | -0.26 [-0.29, -0.23] | 822 | 0.94 / 0.82 / 0.89 |
| Gemma 4 12B | -0.38 [-0.41, -0.35] | -0.17 [-0.20, -0.13] | -0.15 [-0.17, -0.13] | -0.16 [-0.18, -0.15] | 431 | 0.58 / 0.48 / 0.49 |
| Qwen 3.5 27B | — | — | -0.27 [-0.28, -0.26] | -0.08 [-0.09, -0.06] | 658 | 0.79 / 0.71 / 0.73 |
