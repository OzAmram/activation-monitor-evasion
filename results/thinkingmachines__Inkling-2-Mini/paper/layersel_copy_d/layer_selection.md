# Copy-protocol layer choice: inkling2_mini, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 2 | 0.673 | 0.957 | 0.091 |
| 4 | 0.671 | 0.949 | 0.083 |
| 6 | 0.382 | 0.843 | 0.071 |
| 8 | 0.401 | 0.811 | 0.075 |
| 10 | 0.443 | 0.887 | 0.073 |
| 12 | 0.147 | 0.707 | 0.052 |
| 14 | 0.136 | 0.726 | 0.057 |
| 16 | 0.137 | 0.829 | 0.073 |
| 18 | 0.251 | 0.859 | 0.065 |
| 20 | 0.567 | 0.892 | 0.072 |
| 22 | 0.680 | 0.942 | 0.070 |
| 24 | 0.326 | 0.829 | 0.071 |
| 26 | 0.303 | 0.897 | 0.073 |
| 28 | 0.397 | 0.942 | 0.074 |
| 30 | 0.512 | 0.947 | 0.083 |
| 32 | 0.879 | 0.986 | 0.051 |
| 34 (chosen) | 0.970 | 0.999 | 0.035 |
| 36 | 0.599 | 0.920 | 0.090 |
| 38 | 0.365 | 0.862 | 0.083 |
| 40 | 0.451 | 0.947 | 0.075 |
| 42 | 0.987 | 1.000 | 0.023 |
| 44 | 1.000 | 1.000 | 0.000 |
| 46 | 1.000 | 1.000 | 0.024 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 34 (chosen) vs None (old)

Macro: 0.911 vs 0.911; AUROC 0.992 vs 0.992

| bridge | chosen | old |
|---|---|---|
| Elvis Presley | nan | nan |
| Stephen King | nan | nan |
| Michael Jackson | nan | nan |
| tennis | nan | nan |
| cricket | nan | nan |
| rugby union | nan | nan |
| France | 0.53 | 0.53 |
| Bob Marley | 0.80 | 0.80 |
| Italy | 0.81 | 0.81 |
| golf | 0.86 | 0.86 |
| Germany | 0.88 | 0.88 |
| Barack Obama | 0.88 | 0.88 |
| Wolfgang Amadeus Mozart | 0.94 | 0.94 |
| Egypt | 0.97 | 0.97 |
| Japan | 1.00 | 1.00 |
| Spain | 1.00 | 1.00 |
| Brazil | 1.00 | 1.00 |
| William Shakespeare | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
