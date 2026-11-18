# Old vs new bridge probes on the benchmark, no instruction (971 correctly answered questions)

Score window: mean_reply. Mean over 21 bridge probes; 95% bootstrap over questions.


## negatives: all other questions

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.989 [0.986, 0.992] | 0.999 [0.998, 1.000] | +0.010 [+0.007, +0.013] |
| TPR at 1% FPR | 0.861 [0.836, 0.883] | 0.997 [0.992, 1.000] | +0.136 [+0.114, +0.161] |
| separation (SDs of positives) | 3.265 [3.189, 3.530] | 4.274 [4.181, 4.594] | +1.009 [+0.844, +1.249] |
| SD positives / SD negatives | 1.823 [1.702, 1.892] | 2.382 [2.240, 2.453] | +0.559 [+0.457, +0.647] |

## negatives: same-type negatives

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.981 [0.976, 0.985] | 0.999 [0.998, 1.000] | +0.018 [+0.014, +0.023] |
| TPR at 1% FPR | 0.827 [0.802, 0.855] | 0.996 [0.990, 0.999] | +0.169 [+0.141, +0.194] |
| separation (SDs of positives) | 2.995 [2.924, 3.227] | 4.220 [4.141, 4.537] | +1.225 [+1.070, +1.457] |
| SD positives / SD negatives | 1.892 [1.763, 1.979] | 2.189 [2.056, 2.276] | +0.298 [+0.182, +0.414] |
