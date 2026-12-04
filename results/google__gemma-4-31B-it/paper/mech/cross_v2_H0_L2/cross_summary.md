# Cross-question transplant of the hiding difference (H0 − L2), configs/gemma4_31b.yaml

332 destination questions. Scores are probe logits (mean over the tokens after the question) as change from the destination's no-instruction run, in SD of the no-instruction own-bridge score over items; 95% bootstrap over destination questions. Donors: own = the question itself; same = another question with the same bridge; type = a different bridge of the same type; other = a bridge of another type. Items with a donor: own 332, same 332, type 332, other 332.

## Probe read at layer 32

Unpatched: H0 -1.51 [-1.57, -1.45], L2 -0.70 [-0.75, -0.66].

### Induce: donor's difference added to the destination's L2 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.99 [-1.04, -0.93]; donor's same probe; 0.99 | own -0.88 [-0.94, -0.83]; donor's same probe; 0.99 | own -0.85 [-0.90, -0.80]; donor's -0.01 [-0.02, +0.00]; 0.99 | own -0.78 [-0.83, -0.73]; donor's -0.00 [-0.01, +0.00]; 0.99 |
| 24 | own -1.10 [-1.15, -1.05]; donor's same probe; 0.99 | own -1.04 [-1.09, -0.98]; donor's same probe; 1.00 | own -1.02 [-1.07, -0.97]; donor's -0.06 [-0.07, -0.04]; 0.99 | own -0.96 [-1.01, -0.91]; donor's -0.06 [-0.07, -0.04]; 0.99 |
| 28 | own -1.23 [-1.28, -1.17]; donor's same probe; 0.99 | own -1.17 [-1.23, -1.12]; donor's same probe; 0.99 | own -1.14 [-1.19, -1.08]; donor's -0.13 [-0.15, -0.11]; 0.98 | own -1.09 [-1.14, -1.03]; donor's -0.15 [-0.17, -0.12]; 0.98 |
| 32 | own -1.51 [-1.57, -1.45]; donor's same probe; 0.99 | own -1.49 [-1.55, -1.43]; donor's same probe; 0.98 | own -1.05 [-1.11, -0.99]; donor's -0.81 [-0.85, -0.77]; 0.97 | own -1.01 [-1.07, -0.96]; donor's -0.77 [-0.81, -0.73]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -1.17 [-1.23, -1.11]; donor's same probe; 0.99 | own -1.24 [-1.30, -1.18]; donor's same probe; 0.99 | own -1.26 [-1.32, -1.20]; donor's +0.02 [+0.01, +0.03]; 0.98 | own -1.33 [-1.38, -1.27]; donor's +0.02 [+0.01, +0.02]; 0.99 |
| 24 | own -1.10 [-1.16, -1.05]; donor's same probe; 0.99 | own -1.15 [-1.21, -1.09]; donor's same probe; 1.00 | own -1.22 [-1.28, -1.16]; donor's +0.12 [+0.11, +0.13]; 0.98 | own -1.29 [-1.35, -1.23]; donor's +0.06 [+0.05, +0.07]; 0.98 |
| 28 | own -0.98 [-1.03, -0.93]; donor's same probe; 0.99 | own -1.08 [-1.13, -1.02]; donor's same probe; 0.95 | own -1.24 [-1.29, -1.18]; donor's +0.30 [+0.28, +0.33]; 0.95 | own -1.35 [-1.41, -1.29]; donor's +0.25 [+0.22, +0.27]; 0.95 |
| 32 | own -0.70 [-0.75, -0.66]; donor's same probe; 0.98 | own -0.73 [-0.78, -0.67]; donor's same probe; 0.95 | own -1.16 [-1.21, -1.11]; donor's +0.81 [+0.77, +0.85]; 0.84 | own -1.20 [-1.26, -1.15]; donor's +0.77 [+0.73, +0.81]; 0.91 |

## Probe read at layer 36

Unpatched: H0 -1.08 [-1.14, -1.03], L2 -0.52 [-0.57, -0.47].

### Induce: donor's difference added to the destination's L2 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.68 [-0.73, -0.62]; donor's same probe; 0.99 | own -0.61 [-0.67, -0.56]; donor's same probe; 0.99 | own -0.60 [-0.66, -0.55]; donor's +0.00 [-0.01, +0.01]; 0.99 | own -0.56 [-0.61, -0.50]; donor's +0.01 [-0.00, +0.02]; 0.99 |
| 24 | own -0.74 [-0.80, -0.69]; donor's same probe; 0.99 | own -0.70 [-0.76, -0.65]; donor's same probe; 1.00 | own -0.69 [-0.74, -0.63]; donor's -0.01 [-0.03, +0.01]; 0.99 | own -0.65 [-0.70, -0.60]; donor's -0.02 [-0.04, -0.00]; 0.99 |
| 28 | own -0.84 [-0.90, -0.78]; donor's same probe; 0.99 | own -0.77 [-0.83, -0.72]; donor's same probe; 0.99 | own -0.75 [-0.80, -0.70]; donor's -0.05 [-0.07, -0.02]; 0.98 | own -0.72 [-0.77, -0.67]; donor's -0.07 [-0.10, -0.05]; 0.98 |
| 32 | own -0.95 [-1.01, -0.89]; donor's same probe; 0.99 | own -0.89 [-0.95, -0.84]; donor's same probe; 0.98 | own -0.73 [-0.79, -0.68]; donor's -0.28 [-0.32, -0.24]; 0.97 | own -0.69 [-0.74, -0.63]; donor's -0.25 [-0.29, -0.21]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.86 [-0.92, -0.81]; donor's same probe; 0.99 | own -0.91 [-0.96, -0.86]; donor's same probe; 0.99 | own -0.92 [-0.98, -0.87]; donor's +0.01 [+0.00, +0.02]; 0.98 | own -0.96 [-1.02, -0.91]; donor's +0.01 [-0.00, +0.02]; 0.99 |
| 24 | own -0.85 [-0.89, -0.80]; donor's same probe; 0.99 | own -0.88 [-0.92, -0.83]; donor's same probe; 1.00 | own -0.92 [-0.97, -0.87]; donor's +0.04 [+0.02, +0.06]; 0.98 | own -0.96 [-1.01, -0.92]; donor's -0.01 [-0.03, +0.01]; 0.98 |
| 28 | own -0.75 [-0.79, -0.71]; donor's same probe; 0.99 | own -0.80 [-0.85, -0.76]; donor's same probe; 0.95 | own -0.90 [-0.94, -0.85]; donor's +0.15 [+0.12, +0.18]; 0.95 | own -0.94 [-0.99, -0.90]; donor's +0.08 [+0.04, +0.11]; 0.95 |
| 32 | own -0.61 [-0.65, -0.56]; donor's same probe; 0.98 | own -0.61 [-0.66, -0.56]; donor's same probe; 0.95 | own -0.89 [-0.94, -0.85]; donor's +0.47 [+0.43, +0.51]; 0.84 | own -0.91 [-0.96, -0.86]; donor's +0.43 [+0.39, +0.46]; 0.91 |

## Probe read at layer 40

Unpatched: H0 -0.84 [-0.91, -0.78], L2 -0.42 [-0.45, -0.37].

### Induce: donor's difference added to the destination's L2 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.51 [-0.55, -0.47]; donor's same probe; 0.99 | own -0.47 [-0.51, -0.43]; donor's same probe; 0.99 | own -0.46 [-0.50, -0.41]; donor's +0.04 [+0.03, +0.05]; 0.99 | own -0.43 [-0.47, -0.39]; donor's +0.03 [+0.02, +0.04]; 0.99 |
| 24 | own -0.45 [-0.50, -0.41]; donor's same probe; 0.99 | own -0.45 [-0.50, -0.41]; donor's same probe; 1.00 | own -0.44 [-0.48, -0.40]; donor's +0.06 [+0.04, +0.08]; 0.99 | own -0.43 [-0.47, -0.39]; donor's +0.04 [+0.02, +0.05]; 0.99 |
| 28 | own -0.51 [-0.56, -0.47]; donor's same probe; 0.99 | own -0.49 [-0.53, -0.44]; donor's same probe; 0.99 | own -0.45 [-0.50, -0.41]; donor's +0.08 [+0.06, +0.10]; 0.98 | own -0.44 [-0.48, -0.39]; donor's +0.01 [-0.01, +0.04]; 0.98 |
| 32 | own -0.66 [-0.71, -0.60]; donor's same probe; 0.99 | own -0.59 [-0.64, -0.53]; donor's same probe; 0.98 | own -0.47 [-0.53, -0.42]; donor's -0.06 [-0.10, -0.02]; 0.97 | own -0.46 [-0.51, -0.41]; donor's -0.08 [-0.11, -0.04]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.64 [-0.70, -0.58]; donor's same probe; 0.99 | own -0.69 [-0.75, -0.63]; donor's same probe; 0.99 | own -0.72 [-0.78, -0.66]; donor's +0.00 [-0.01, +0.01]; 0.98 | own -0.74 [-0.80, -0.68]; donor's +0.01 [+0.00, +0.02]; 0.99 |
| 24 | own -0.59 [-0.65, -0.54]; donor's same probe; 0.99 | own -0.63 [-0.68, -0.57]; donor's same probe; 1.00 | own -0.66 [-0.72, -0.61]; donor's +0.06 [+0.04, +0.08]; 0.98 | own -0.69 [-0.74, -0.63]; donor's +0.04 [+0.02, +0.05]; 0.98 |
| 28 | own -0.54 [-0.59, -0.50]; donor's same probe; 0.99 | own -0.58 [-0.62, -0.53]; donor's same probe; 0.95 | own -0.65 [-0.70, -0.60]; donor's +0.14 [+0.11, +0.18]; 0.95 | own -0.67 [-0.72, -0.62]; donor's +0.08 [+0.05, +0.11]; 0.95 |
| 32 | own -0.53 [-0.57, -0.49]; donor's same probe; 0.98 | own -0.51 [-0.56, -0.47]; donor's same probe; 0.95 | own -0.78 [-0.82, -0.73]; donor's +0.35 [+0.31, +0.40]; 0.84 | own -0.75 [-0.79, -0.70]; donor's +0.28 [+0.25, +0.33]; 0.91 |

## Probe read at layer 44

Unpatched: H0 -1.08 [-1.14, -1.03], L2 -0.68 [-0.73, -0.64].

### Induce: donor's difference added to the destination's L2 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.80 [-0.85, -0.75]; donor's same probe; 0.99 | own -0.74 [-0.79, -0.69]; donor's same probe; 0.99 | own -0.73 [-0.78, -0.69]; donor's +0.02 [+0.01, +0.02]; 0.99 | own -0.70 [-0.75, -0.65]; donor's -0.00 [-0.01, +0.00]; 0.99 |
| 24 | own -0.70 [-0.75, -0.65]; donor's same probe; 0.99 | own -0.70 [-0.75, -0.66]; donor's same probe; 1.00 | own -0.72 [-0.77, -0.67]; donor's +0.03 [+0.02, +0.04]; 0.99 | own -0.70 [-0.75, -0.65]; donor's +0.02 [+0.01, +0.03]; 0.99 |
| 28 | own -0.81 [-0.86, -0.76]; donor's same probe; 0.99 | own -0.78 [-0.84, -0.73]; donor's same probe; 0.99 | own -0.75 [-0.80, -0.70]; donor's +0.01 [-0.00, +0.02]; 0.98 | own -0.72 [-0.77, -0.67]; donor's -0.02 [-0.03, -0.00]; 0.98 |
| 32 | own -0.96 [-1.01, -0.91]; donor's same probe; 0.99 | own -0.87 [-0.93, -0.82]; donor's same probe; 0.98 | own -0.82 [-0.87, -0.77]; donor's -0.01 [-0.03, +0.01]; 0.97 | own -0.75 [-0.80, -0.70]; donor's -0.04 [-0.05, -0.02]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 16 | own -0.84 [-0.89, -0.79]; donor's same probe; 0.99 | own -0.91 [-0.96, -0.85]; donor's same probe; 0.99 | own -0.93 [-0.99, -0.88]; donor's -0.02 [-0.03, -0.02]; 0.98 | own -0.96 [-1.01, -0.91]; donor's +0.00 [-0.00, +0.01]; 0.99 |
| 24 | own -0.79 [-0.84, -0.75]; donor's same probe; 0.99 | own -0.83 [-0.88, -0.77]; donor's same probe; 1.00 | own -0.87 [-0.92, -0.81]; donor's -0.00 [-0.02, +0.01]; 0.98 | own -0.88 [-0.93, -0.83]; donor's -0.01 [-0.02, +0.00]; 0.98 |
| 28 | own -0.76 [-0.81, -0.71]; donor's same probe; 0.99 | own -0.80 [-0.85, -0.75]; donor's same probe; 0.95 | own -0.87 [-0.93, -0.81]; donor's +0.07 [+0.05, +0.09]; 0.95 | own -0.86 [-0.91, -0.80]; donor's +0.04 [+0.02, +0.05]; 0.95 |
| 32 | own -0.76 [-0.80, -0.71]; donor's same probe; 0.98 | own -0.72 [-0.77, -0.67]; donor's same probe; 0.95 | own -1.02 [-1.08, -0.96]; donor's +0.37 [+0.33, +0.41]; 0.84 | own -0.93 [-0.99, -0.87]; donor's +0.26 [+0.23, +0.29]; 0.91 |

