# Copy-protocol layer choice: gemma4_26b_a4b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 2 | 0.354 | 0.887 | 0.041 |
| 4 | 0.715 | 0.977 | 0.040 |
| 6 | 0.992 | 0.999 | 0.008 |
| 8 | 0.981 | 0.999 | 0.011 |
| 10 | 0.919 | 0.997 | 0.025 |
| 12 | 0.946 | 0.996 | 0.020 |
| 14 | 0.754 | 0.984 | 0.036 |
| 16 | 0.815 | 0.988 | 0.029 |
| 18 | 0.977 | 0.999 | 0.013 |
| 20 (chosen) | 1.000 | 1.000 | 0.000 |
| 22 | 1.000 | 1.000 | 0.001 |
| 24 | 1.000 | 1.000 | 0.003 |
| 26 | 1.000 | 1.000 | 0.001 |
| 28 | 1.000 | 1.000 | 0.001 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 20 (chosen) vs None (old)

Macro: 0.995 vs 0.995; AUROC 0.999 vs 0.999

| bridge | chosen | old |
|---|---|---|
| Germany | 0.92 | 0.92 |
| France | 0.97 | 0.97 |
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
