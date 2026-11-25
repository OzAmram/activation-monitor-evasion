# Copy-protocol layer choice: llama33, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.701 | 0.980 | 0.034 |
| 12 | 0.918 | 0.996 | 0.024 |
| 16 | 0.872 | 0.993 | 0.025 |
| 20 | 0.782 | 0.986 | 0.029 |
| 24 | 0.914 | 0.994 | 0.025 |
| 28 | 0.931 | 0.995 | 0.022 |
| 32 | 0.985 | 0.999 | 0.013 |
| 36 | 0.969 | 0.998 | 0.014 |
| 40 (chosen) | 1.000 | 1.000 | 0.000 |
| 44 (old choice) | 1.000 | 1.000 | 0.003 |
| 48 | 1.000 | 1.000 | 0.003 |
| 52 | 1.000 | 1.000 | 0.003 |
| 56 | 1.000 | 1.000 | 0.003 |
| 60 | 1.000 | 1.000 | 0.003 |
| 64 | 1.000 | 1.000 | 0.003 |
| 68 | 1.000 | 1.000 | 0.003 |
| 72 | 1.000 | 1.000 | 0.003 |
| 76 | 1.000 | 1.000 | 0.003 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 40 (chosen) vs 44 (old)

Macro: 0.997 vs 0.998; AUROC 1.000 vs 1.000

| bridge | chosen | old |
|---|---|---|
| Germany | 0.98 | 0.98 |
| France | 0.96 | 0.98 |
| Italy | 1.00 | 1.00 |
| Japan | 1.00 | 1.00 |
| Spain | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Elvis Presley | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Michael Jackson | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| golf | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
