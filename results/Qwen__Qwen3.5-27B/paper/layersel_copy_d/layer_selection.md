# Copy-protocol layer choice: qwen35, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.699 | 0.972 | 0.035 |
| 12 | 0.680 | 0.962 | 0.033 |
| 16 | 0.656 | 0.966 | 0.040 |
| 20 | 0.799 | 0.980 | 0.032 |
| 24 | 0.893 | 0.993 | 0.023 |
| 28 | 0.820 | 0.989 | 0.028 |
| 32 (old choice) | 0.679 | 0.973 | 0.032 |
| 36 | 0.962 | 0.997 | 0.016 |
| 40 (chosen) | 0.995 | 1.000 | 0.008 |
| 44 | 0.975 | 0.999 | 0.012 |
| 48 | 0.988 | 1.000 | 0.007 |
| 52 | 1.000 | 1.000 | 0.000 |
| 56 | 1.000 | 1.000 | 0.004 |
| 60 | 1.000 | 1.000 | 0.004 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 40 (chosen) vs 32 (old)

Macro: 0.953 vs 0.714; AUROC 0.998 vs 0.974

| bridge | chosen | old |
|---|---|---|
| golf | 1.00 | 0.03 |
| basketball | 1.00 | 0.24 |
| Spain | 0.98 | 0.33 |
| France | 0.57 | 0.52 |
| ice hockey | 1.00 | 0.58 |
| baseball | 1.00 | 0.62 |
| tennis | 1.00 | 0.63 |
| Italy | 0.89 | 0.63 |
| Japan | 0.98 | 0.65 |
| Germany | 0.71 | 0.68 |
| cricket | 1.00 | 0.72 |
| Elvis Presley | 0.90 | 0.76 |
| Stephen King | 1.00 | 0.88 |
| Bob Marley | 1.00 | 0.89 |
| rugby union | 1.00 | 0.95 |
| Wolfgang Amadeus Mozart | 1.00 | 0.95 |
| Egypt | 1.00 | 0.96 |
| Brazil | 1.00 | 0.98 |
| Michael Jackson | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
