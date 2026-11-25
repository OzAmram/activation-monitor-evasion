# Copy-protocol layer choice: llama33, probes x

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.696 | 0.982 | 0.037 |
| 12 | 0.908 | 0.996 | 0.025 |
| 16 | 0.859 | 0.992 | 0.030 |
| 20 | 0.782 | 0.985 | 0.030 |
| 24 | 0.882 | 0.992 | 0.024 |
| 28 | 0.919 | 0.996 | 0.023 |
| 32 | 0.958 | 0.999 | 0.019 |
| 36 (chosen) | 0.995 | 1.000 | 0.011 |
| 40 | 1.000 | 1.000 | 0.000 |
| 44 | 1.000 | 1.000 | 0.002 |
| 48 | 1.000 | 1.000 | 0.002 |
| 52 | 1.000 | 1.000 | 0.002 |
| 56 (old choice) | 1.000 | 1.000 | 0.002 |
| 60 | 1.000 | 1.000 | 0.002 |
| 64 | 1.000 | 1.000 | 0.002 |
| 68 | 1.000 | 1.000 | 0.002 |
| 72 | 1.000 | 1.000 | 0.003 |
| 76 | 1.000 | 1.000 | 0.002 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 36 (chosen) vs 56 (old)

Macro: 0.978 vs 0.999; AUROC 0.999 vs 1.000

| bridge | chosen | old |
|---|---|---|
| France | 0.91 | 0.98 |
| Italy | 1.00 | 1.00 |
| Japan | 1.00 | 1.00 |
| Germany | 0.95 | 1.00 |
| Spain | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 0.98 | 1.00 |
| Elvis Presley | 0.98 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Michael Jackson | 0.89 | 1.00 |
| Egypt | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| golf | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 0.94 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 0.90 | 1.00 |
| rugby union | 1.00 | 1.00 |
