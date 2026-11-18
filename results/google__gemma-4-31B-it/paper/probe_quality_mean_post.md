# Old vs new bridge probes on the benchmark, no instruction (971 correctly answered questions)

Score window: mean_post. Mean over 21 bridge probes; 95% bootstrap over questions.


## negatives: all other questions

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.996 [0.994, 0.998] | 1.000 [1.000, 1.000] | +0.004 [+0.002, +0.006] |
| TPR at 1% FPR | 0.934 [0.911, 0.952] | 0.998 [0.995, 1.000] | +0.064 [+0.046, +0.087] |
| separation (SDs of positives) | 3.933 [3.843, 4.253] | 5.633 [5.513, 6.095] | +1.700 [+1.513, +2.022] |
| SD positives / SD negatives | 1.754 [1.634, 1.812] | 2.252 [2.104, 2.328] | +0.498 [+0.398, +0.586] |

## negatives: same-type negatives

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.992 [0.989, 0.994] | 1.000 [0.999, 1.000] | +0.008 [+0.005, +0.011] |
| TPR at 1% FPR | 0.905 [0.883, 0.923] | 0.996 [0.992, 1.000] | +0.091 [+0.073, +0.114] |
| separation (SDs of positives) | 3.691 [3.600, 4.004] | 5.643 [5.516, 6.124] | +1.952 [+1.777, +2.282] |
| SD positives / SD negatives | 1.817 [1.700, 1.892] | 2.127 [1.992, 2.211] | +0.311 [+0.205, +0.409] |
