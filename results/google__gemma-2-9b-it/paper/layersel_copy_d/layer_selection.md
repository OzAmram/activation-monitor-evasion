# Copy-protocol layer choice: gemma2_9b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 2 | 0.387 | 0.909 | 0.055 |
| 4 | 0.823 | 0.991 | 0.047 |
| 6 | 0.942 | 0.997 | 0.031 |
| 8 | 0.957 | 0.997 | 0.023 |
| 10 | 0.892 | 0.988 | 0.034 |
| 12 | 0.702 | 0.975 | 0.044 |
| 14 | 0.633 | 0.958 | 0.047 |
| 16 | 0.464 | 0.941 | 0.051 |
| 18 | 0.450 | 0.945 | 0.050 |
| 20 | 0.642 | 0.967 | 0.051 |
| 22 | 0.672 | 0.968 | 0.048 |
| 24 | 0.609 | 0.964 | 0.050 |
| 26 (chosen) | 0.993 | 0.999 | 0.013 |
| 28 | 1.000 | 1.000 | 0.000 |
| 30 | 1.000 | 1.000 | 0.012 |
| 32 | 1.000 | 1.000 | 0.011 |
| 34 | 1.000 | 1.000 | 0.008 |
| 36 | 1.000 | 1.000 | 0.010 |
| 38 | 1.000 | 1.000 | 0.010 |
| 40 | 1.000 | 1.000 | 0.010 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 26 (chosen) vs None (old)

Macro: 0.946 vs 0.946; AUROC 0.997 vs 0.997

| bridge | chosen | old |
|---|---|---|
| Spain | 0.48 | 0.48 |
| tennis | 0.66 | 0.66 |
| golf | 0.90 | 0.90 |
| France | 0.92 | 0.92 |
| Brazil | 0.94 | 0.94 |
| basketball | 0.97 | 0.97 |
| Italy | 1.00 | 1.00 |
| Japan | 1.00 | 1.00 |
| Germany | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Elvis Presley | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Michael Jackson | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
