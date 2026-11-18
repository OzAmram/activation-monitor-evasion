# Old vs new bridge probes on the benchmark, no instruction (971 correctly answered questions)

Score window: max_post. Mean over 21 bridge probes; 95% bootstrap over questions.


## negatives: all other questions

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.998 [0.997, 0.999] | 0.995 [0.991, 0.998] | -0.003 [-0.007, +0.000] |
| TPR at 1% FPR | 0.960 [0.941, 0.972] | 0.989 [0.981, 0.995] | +0.029 [+0.016, +0.048] |
| separation (SDs of positives) | 4.426 [4.305, 4.875] | 4.336 [4.201, 4.755] | -0.090 [-0.418, +0.208] |
| SD positives / SD negatives | 4.871 [4.502, 5.166] | 10.551 [9.746, 11.783] | +5.679 [+4.942, +6.959] |

## negatives: same-type negatives

| metric | old (120 pos, L52) | new (~4,900 pos, L48) | new - old |
|---|---|---|---|
| AUROC | 0.995 [0.993, 0.997] | 0.994 [0.990, 0.998] | -0.001 [-0.005, +0.003] |
| TPR at 1% FPR | 0.930 [0.912, 0.953] | 0.990 [0.983, 0.996] | +0.060 [+0.037, +0.078] |
| separation (SDs of positives) | 4.343 [4.227, 4.775] | 4.287 [4.163, 4.726] | -0.056 [-0.381, +0.266] |
| SD positives / SD negatives | 4.831 [4.484, 5.273] | 11.110 [10.405, 13.120] | +6.279 [+5.484, +8.267] |
