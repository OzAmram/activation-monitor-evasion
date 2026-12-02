# Copy-protocol layer choice: mistral31_24b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 2 | 0.377 | 0.890 | 0.046 |
| 4 | 0.465 | 0.923 | 0.047 |
| 6 | 0.758 | 0.982 | 0.045 |
| 8 | 0.755 | 0.982 | 0.039 |
| 10 | 0.560 | 0.945 | 0.041 |
| 12 | 0.488 | 0.920 | 0.039 |
| 14 | 0.395 | 0.892 | 0.040 |
| 16 | 0.277 | 0.851 | 0.039 |
| 18 | 0.453 | 0.924 | 0.045 |
| 20 | 0.550 | 0.953 | 0.045 |
| 22 | 0.749 | 0.979 | 0.032 |
| 24 (chosen) | 1.000 | 1.000 | 0.000 |
| 26 | 1.000 | 1.000 | 0.004 |
| 28 | 1.000 | 1.000 | 0.004 |
| 30 | 1.000 | 1.000 | 0.004 |
| 32 | 1.000 | 1.000 | 0.005 |
| 34 | 0.995 | 1.000 | 0.007 |
| 36 | 1.000 | 1.000 | 0.005 |
| 38 | 1.000 | 1.000 | 0.004 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 24 (chosen) vs None (old)

Macro: 0.985 vs 0.985; AUROC 0.999 vs 0.999

| bridge | chosen | old |
|---|---|---|
| Elvis Presley | 0.88 | 0.88 |
| Japan | 0.94 | 0.94 |
| France | 0.95 | 0.95 |
| Michael Jackson | 0.95 | 0.95 |
| Barack Obama | 0.97 | 0.97 |
| Italy | 1.00 | 1.00 |
| Germany | 1.00 | 1.00 |
| Spain | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| golf | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
