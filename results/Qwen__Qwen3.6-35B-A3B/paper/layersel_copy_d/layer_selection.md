# Copy-protocol layer choice: qwen36_35b_a3b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 2 | 0.203 | 0.856 | 0.048 |
| 4 | 0.411 | 0.916 | 0.057 |
| 6 | 0.449 | 0.911 | 0.055 |
| 8 | 0.729 | 0.971 | 0.051 |
| 10 | 0.710 | 0.965 | 0.052 |
| 12 | 0.683 | 0.965 | 0.046 |
| 14 | 0.636 | 0.926 | 0.050 |
| 16 | 0.571 | 0.937 | 0.056 |
| 18 | 0.716 | 0.966 | 0.046 |
| 20 | 0.763 | 0.966 | 0.044 |
| 22 | 0.782 | 0.970 | 0.046 |
| 24 | 0.733 | 0.973 | 0.048 |
| 26 | 0.726 | 0.965 | 0.048 |
| 28 | 0.750 | 0.969 | 0.045 |
| 30 | 0.852 | 0.988 | 0.040 |
| 32 | 0.915 | 0.994 | 0.030 |
| 34 | 0.936 | 0.995 | 0.030 |
| 36 (chosen) | 1.000 | 1.000 | 0.000 |
| 38 | 1.000 | 1.000 | 0.003 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 36 (chosen) vs None (old)

Macro: 0.982 vs 0.982; AUROC 1.000 vs 1.000

| bridge | chosen | old |
|---|---|---|
| tennis | 0.67 | 0.67 |
| Japan | 0.95 | 0.95 |
| Italy | 1.00 | 1.00 |
| Germany | 1.00 | 1.00 |
| France | 1.00 | 1.00 |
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
| golf | 1.00 | 1.00 |
| basketball | 1.00 | 1.00 |
| baseball | 1.00 | 1.00 |
| cricket | 1.00 | 1.00 |
| ice hockey | 1.00 | 1.00 |
| rugby union | 1.00 | 1.00 |
