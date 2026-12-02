# Copy-protocol layer choice: llama31_70b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 4 | 0.487 | 0.940 | 0.040 |
| 8 | 0.722 | 0.979 | 0.034 |
| 12 | 0.915 | 0.993 | 0.024 |
| 16 | 0.868 | 0.991 | 0.024 |
| 20 | 0.723 | 0.976 | 0.032 |
| 24 | 0.807 | 0.989 | 0.026 |
| 28 | 0.889 | 0.993 | 0.021 |
| 32 | 0.967 | 0.998 | 0.011 |
| 36 | 0.968 | 0.999 | 0.011 |
| 40 (chosen) | 1.000 | 1.000 | 0.000 |
| 44 | 1.000 | 1.000 | 0.003 |
| 48 | 0.996 | 1.000 | 0.004 |
| 52 | 1.000 | 1.000 | 0.002 |
| 56 | 1.000 | 1.000 | 0.002 |
| 60 | 1.000 | 1.000 | 0.002 |
| 64 | 1.000 | 1.000 | 0.002 |
| 68 | 1.000 | 1.000 | 0.002 |
| 72 | 1.000 | 1.000 | 0.003 |
| 76 | 1.000 | 1.000 | 0.002 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 40 (chosen) vs None (old)

Macro: 0.997 vs 0.997; AUROC 1.000 vs 1.000

| bridge | chosen | old |
|---|---|---|
| France | 0.96 | 0.96 |
| Germany | 0.98 | 0.98 |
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
