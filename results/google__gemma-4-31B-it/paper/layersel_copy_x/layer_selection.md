# Copy-protocol layer choice: gemma4, probes x

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.933 | 0.997 | 0.020 |
| 12 | 0.961 | 0.997 | 0.017 |
| 16 | 0.966 | 0.998 | 0.013 |
| 20 | 0.985 | 0.999 | 0.009 |
| 24 | 0.930 | 0.995 | 0.018 |
| 28 | 0.847 | 0.993 | 0.028 |
| 32 (chosen) | 1.000 | 1.000 | 0.000 |
| 36 | 0.962 | 0.998 | 0.013 |
| 40 | 0.976 | 0.999 | 0.011 |
| 44 | 1.000 | 1.000 | 0.001 |
| 48 (old choice) | 1.000 | 1.000 | 0.001 |
| 52 | 1.000 | 1.000 | 0.001 |
| 56 | 1.000 | 1.000 | 0.001 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 32 (chosen) vs 48 (old)

Macro: 0.995 vs 0.998; AUROC 0.999 vs 1.000

| bridge | chosen | old |
|---|---|---|
| Michael Jackson | 0.98 | 0.98 |
| Spain | 0.98 | 0.98 |
| Italy | 1.00 | 1.00 |
| Japan | 0.98 | 1.00 |
| Germany | 1.00 | 1.00 |
| France | 0.98 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Elvis Presley | 0.97 | 1.00 |
| Stephen King | 1.00 | 1.00 |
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
