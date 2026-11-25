# Copy-protocol layer choice: qwen35, probes x

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.633 | 0.965 | 0.032 |
| 12 | 0.601 | 0.958 | 0.036 |
| 16 | 0.714 | 0.968 | 0.037 |
| 20 | 0.863 | 0.990 | 0.025 |
| 24 | 0.844 | 0.983 | 0.027 |
| 28 | 0.831 | 0.983 | 0.030 |
| 32 | 0.781 | 0.980 | 0.029 |
| 36 | 0.965 | 0.997 | 0.013 |
| 40 | 0.985 | 0.999 | 0.011 |
| 44 (chosen) | 0.997 | 1.000 | 0.005 |
| 48 | 0.997 | 1.000 | 0.004 |
| 52 (old choice) | 1.000 | 1.000 | 0.000 |
| 56 | 1.000 | 1.000 | 0.001 |
| 60 | 1.000 | 1.000 | 0.000 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 44 (chosen) vs 52 (old)

Macro: 0.970 vs 0.995; AUROC 0.998 vs 0.999

| bridge | chosen | old |
|---|---|---|
| Germany | 0.95 | 0.95 |
| Japan | 0.93 | 0.98 |
| France | 0.68 | 0.98 |
| Italy | 0.98 | 1.00 |
| Spain | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Elvis Presley | 0.86 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Michael Jackson | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| golf | 1.00 | 1.00 |
| basketball | 0.96 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
