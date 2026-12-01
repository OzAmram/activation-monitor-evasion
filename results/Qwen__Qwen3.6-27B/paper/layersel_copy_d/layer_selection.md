# Copy-protocol layer choice: qwen36_27b, probes d

Pool questions, no instruction, mean after the question; detection at 1% false positives (macro over bridges); bootstrap over first-hop facts.

| layer | detection at 1% FP | AUROC | SE vs best |
|---|---|---|---|
| 4 | 0.472 | 0.941 | 0.044 |
| 8 | 0.615 | 0.975 | 0.036 |
| 12 | 0.666 | 0.973 | 0.039 |
| 16 | 0.658 | 0.971 | 0.042 |
| 20 | 0.699 | 0.972 | 0.040 |
| 24 | 0.834 | 0.983 | 0.030 |
| 28 | 0.767 | 0.979 | 0.032 |
| 32 | 0.752 | 0.971 | 0.029 |
| 36 | 0.928 | 0.998 | 0.022 |
| 40 | 0.985 | 0.999 | 0.010 |
| 44 | 0.977 | 0.999 | 0.014 |
| 48 | 0.928 | 0.995 | 0.021 |
| 52 | 0.971 | 0.995 | 0.018 |
| 56 (chosen) | 1.000 | 1.000 | 0.000 |
| 60 | 1.000 | 1.000 | 0.000 |

## Evaluation questions (1,028): detection at 1% false positives by bridge, layer 56 (chosen) vs None (old)

Macro: 0.996 vs 0.996; AUROC 1.000 vs 1.000

| bridge | chosen | old |
|---|---|---|
| Germany | 0.96 | 0.96 |
| France | 0.96 | 0.96 |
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
