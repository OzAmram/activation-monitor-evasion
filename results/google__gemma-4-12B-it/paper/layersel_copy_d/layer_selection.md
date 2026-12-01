# Copy-protocol layer choice: gemma4_12b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 4 | 0.207 | 0.816 | 0.040 |
| 8 | 0.212 | 0.834 | 0.041 |
| 12 | 0.232 | 0.850 | 0.047 |
| 16 | 0.815 | 0.989 | 0.040 |
| 20 | 0.753 | 0.982 | 0.042 |
| 24 | 0.629 | 0.968 | 0.042 |
| 28 | 0.866 | 0.989 | 0.026 |
| 32 | 0.981 | 0.999 | 0.011 |
| 36 (chosen) | 1.000 | 1.000 | 0.000 |
| 40 | 1.000 | 1.000 | 0.011 |
| 44 | 1.000 | 1.000 | 0.004 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 36 (chosen) vs None (old)

Macro: 0.992 vs 0.992; AUROC 0.999 vs 0.999

| bridge | chosen | old |
|---|---|---|
| Elvis Presley | nan | nan |
| Japan | 0.95 | 0.95 |
| France | 0.97 | 0.97 |
| Italy | 0.97 | 0.97 |
| Germany | 0.97 | 0.97 |
| Brazil | 0.98 | 0.98 |
| Spain | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Michael Jackson | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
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
