# Copy-protocol layer choice: gemma4, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 8 | 0.933 | 0.995 | 0.024 |
| 12 | 0.947 | 0.996 | 0.019 |
| 16 | 0.958 | 0.997 | 0.014 |
| 20 | 0.971 | 0.999 | 0.014 |
| 24 | 0.893 | 0.994 | 0.020 |
| 28 | 0.822 | 0.990 | 0.027 |
| 32 (chosen) (old choice) | 1.000 | 1.000 | 0.000 |
| 36 | 0.939 | 0.998 | 0.013 |
| 40 | 0.976 | 0.999 | 0.008 |
| 44 | 1.000 | 1.000 | 0.000 |
| 48 | 1.000 | 1.000 | 0.000 |
| 52 | 1.000 | 1.000 | 0.000 |
| 56 | 1.000 | 1.000 | 0.000 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 32 (chosen) vs 32 (old)

Macro: 0.989 vs 0.989; AUROC 0.999 vs 0.999

| bridge | chosen | old |
|---|---|---|
| Elvis Presley | 0.92 | 0.92 |
| Bob Marley | 0.97 | 0.97 |
| Michael Jackson | 0.98 | 0.98 |
| Japan | 0.98 | 0.98 |
| Brazil | 0.98 | 0.98 |
| Germany | 0.98 | 0.98 |
| France | 0.98 | 0.98 |
| Spain | 0.98 | 0.98 |
| Italy | 1.00 | 1.00 |
| Wolfgang Amadeus Mozart | 1.00 | 1.00 |
| Stephen King | 1.00 | 1.00 |
| Egypt | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| Barack Obama | 1.00 | 1.00 |
| tennis | 1.00 | 1.00 |
| golf | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
