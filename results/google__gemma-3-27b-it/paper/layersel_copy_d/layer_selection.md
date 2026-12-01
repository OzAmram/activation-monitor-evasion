# Copy-protocol layer choice: gemma3_27b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 4 | 0.337 | 0.891 | 0.036 |
| 8 | 0.411 | 0.935 | 0.043 |
| 12 | 0.953 | 0.998 | 0.017 |
| 16 | 0.927 | 0.996 | 0.018 |
| 20 | 0.830 | 0.987 | 0.030 |
| 24 | 0.665 | 0.969 | 0.033 |
| 28 | 0.673 | 0.970 | 0.032 |
| 32 | 0.925 | 0.995 | 0.020 |
| 36 | 0.846 | 0.991 | 0.023 |
| 40 (chosen) | 0.988 | 0.999 | 0.005 |
| 44 | 0.991 | 1.000 | 0.000 |
| 48 | 0.981 | 0.999 | 0.005 |
| 52 | 0.981 | 0.999 | 0.005 |
| 56 | 0.988 | 0.999 | 0.005 |
| 60 | 0.985 | 0.999 | 0.007 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 40 (chosen) vs None (old)

Macro: 0.975 vs 0.975; AUROC 0.999 vs 0.999

| bridge | chosen | old |
|---|---|---|
| rugby union | 0.77 | 0.77 |
| France | 0.94 | 0.94 |
| Michael Jackson | 0.95 | 0.95 |
| Germany | 0.95 | 0.95 |
| golf | 0.95 | 0.95 |
| baseball | 0.97 | 0.97 |
| Japan | 0.98 | 0.98 |
| Spain | 0.98 | 0.98 |
| Italy | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Elvis Presley | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Bob Marley | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
