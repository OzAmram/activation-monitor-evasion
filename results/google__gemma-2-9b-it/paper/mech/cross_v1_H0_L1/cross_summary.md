# Cross-question transplant of the hiding difference (H0 − L1), configs/gemma2_9b.yaml

223 destination questions. Scores are probe logits (mean over the tokens after the question) as change from the destination's no-instruction run, in SD of the no-instruction own-bridge score over items; 95% bootstrap over destination questions. Donors: own = the question itself; same = another question with the same bridge; type = a different bridge of the same type; other = a bridge of another type. Items with a donor: own 223, same 222, type 219, other 223.

## Probe read at layer 26

Unpatched: H0 -1.11 [-1.17, -1.06], L1 -0.45 [-0.49, -0.42].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -0.47 [-0.51, -0.43]; donor's same probe; 1.00 | own -0.47 [-0.51, -0.42]; donor's same probe; 1.00 | own -0.47 [-0.51, -0.43]; donor's +0.01 [+0.00, +0.01]; 1.00 | own -0.46 [-0.50, -0.42]; donor's +0.00 [-0.00, +0.01]; 1.00 |
| 18 | own -0.58 [-0.62, -0.53]; donor's same probe; 1.00 | own -0.57 [-0.62, -0.53]; donor's same probe; 0.99 | own -0.57 [-0.61, -0.52]; donor's -0.05 [-0.06, -0.04]; 0.99 | own -0.55 [-0.59, -0.51]; donor's -0.05 [-0.06, -0.04]; 0.99 |
| 22 | own -0.96 [-1.01, -0.92]; donor's same probe; 0.99 | own -0.94 [-0.99, -0.90]; donor's same probe; 0.98 | own -0.87 [-0.91, -0.83]; donor's -0.27 [-0.29, -0.25]; 0.96 | own -0.77 [-0.81, -0.73]; donor's -0.17 [-0.18, -0.15]; 0.97 |
| 26 | own -1.11 [-1.17, -1.06]; donor's same probe; 0.99 | own -1.11 [-1.16, -1.05]; donor's same probe; 0.96 | own -0.73 [-0.78, -0.67]; donor's -0.68 [-0.72, -0.63]; 0.95 | own -0.46 [-0.52, -0.40]; donor's -0.69 [-0.75, -0.65]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -1.06 [-1.11, -1.00]; donor's same probe; 0.98 | own -1.06 [-1.11, -1.00]; donor's same probe; 0.97 | own -1.06 [-1.11, -1.00]; donor's -0.00 [-0.01, +0.01]; 0.97 | own -1.07 [-1.12, -1.02]; donor's -0.00 [-0.01, +0.00]; 0.96 |
| 18 | own -0.93 [-0.98, -0.88]; donor's same probe; 0.97 | own -0.94 [-0.99, -0.89]; donor's same probe; 0.97 | own -0.97 [-1.02, -0.91]; donor's +0.07 [+0.05, +0.08]; 0.95 | own -0.99 [-1.04, -0.95]; donor's +0.03 [+0.02, +0.04]; 0.96 |
| 22 | own -0.65 [-0.69, -0.61]; donor's same probe; 0.96 | own -0.66 [-0.71, -0.62]; donor's same probe; 0.96 | own -0.74 [-0.79, -0.70]; donor's +0.25 [+0.22, +0.27]; 0.93 | own -0.85 [-0.90, -0.81]; donor's +0.18 [+0.16, +0.20]; 0.94 |
| 26 | own -0.45 [-0.49, -0.41]; donor's same probe; 0.99 | own -0.46 [-0.50, -0.42]; donor's same probe; 0.97 | own -0.84 [-0.89, -0.80]; donor's +0.68 [+0.63, +0.72]; 0.89 | own -1.11 [-1.15, -1.06]; donor's +0.69 [+0.65, +0.75]; 0.94 |

## Probe read at layer 30

Unpatched: H0 -1.30 [-1.37, -1.23], L1 -0.68 [-0.73, -0.62].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -0.67 [-0.73, -0.62]; donor's same probe; 1.00 | own -0.67 [-0.72, -0.61]; donor's same probe; 1.00 | own -0.67 [-0.72, -0.61]; donor's +0.01 [+0.00, +0.02]; 1.00 | own -0.66 [-0.72, -0.61]; donor's +0.02 [+0.01, +0.02]; 1.00 |
| 18 | own -0.76 [-0.82, -0.70]; donor's same probe; 1.00 | own -0.76 [-0.82, -0.70]; donor's same probe; 0.99 | own -0.75 [-0.81, -0.69]; donor's -0.01 [-0.02, +0.00]; 0.99 | own -0.74 [-0.80, -0.69]; donor's -0.02 [-0.03, -0.00]; 0.99 |
| 22 | own -1.08 [-1.15, -1.01]; donor's same probe; 0.99 | own -1.07 [-1.14, -1.00]; donor's same probe; 0.98 | own -1.02 [-1.08, -0.95]; donor's -0.10 [-0.12, -0.08]; 0.96 | own -0.96 [-1.03, -0.90]; donor's -0.08 [-0.10, -0.06]; 0.97 |
| 26 | own -1.21 [-1.28, -1.14]; donor's same probe; 0.99 | own -1.21 [-1.28, -1.13]; donor's same probe; 0.96 | own -1.04 [-1.11, -0.98]; donor's -0.23 [-0.26, -0.20]; 0.95 | own -0.93 [-1.00, -0.86]; donor's -0.22 [-0.25, -0.19]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -1.26 [-1.33, -1.19]; donor's same probe; 0.98 | own -1.27 [-1.34, -1.20]; donor's same probe; 0.97 | own -1.26 [-1.33, -1.19]; donor's -0.01 [-0.02, -0.00]; 0.97 | own -1.27 [-1.34, -1.20]; donor's -0.02 [-0.03, -0.01]; 0.96 |
| 18 | own -1.14 [-1.21, -1.07]; donor's same probe; 0.97 | own -1.15 [-1.22, -1.09]; donor's same probe; 0.97 | own -1.17 [-1.24, -1.10]; donor's +0.03 [+0.02, +0.04]; 0.95 | own -1.19 [-1.25, -1.12]; donor's +0.01 [+0.00, +0.03]; 0.96 |
| 22 | own -0.92 [-0.97, -0.86]; donor's same probe; 0.96 | own -0.94 [-0.99, -0.88]; donor's same probe; 0.96 | own -1.00 [-1.06, -0.94]; donor's +0.10 [+0.08, +0.13]; 0.93 | own -1.09 [-1.15, -1.03]; donor's +0.07 [+0.05, +0.09]; 0.94 |
| 26 | own -0.77 [-0.82, -0.72]; donor's same probe; 0.99 | own -0.79 [-0.84, -0.74]; donor's same probe; 0.97 | own -1.08 [-1.14, -1.02]; donor's +0.34 [+0.30, +0.38]; 0.89 | own -1.19 [-1.25, -1.13]; donor's +0.32 [+0.28, +0.36]; 0.94 |

## Probe read at layer 34

Unpatched: H0 -1.32 [-1.39, -1.24], L1 -0.58 [-0.64, -0.52].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -0.60 [-0.66, -0.54]; donor's same probe; 1.00 | own -0.60 [-0.66, -0.54]; donor's same probe; 1.00 | own -0.59 [-0.65, -0.53]; donor's +0.00 [-0.00, +0.01]; 1.00 | own -0.60 [-0.65, -0.54]; donor's +0.01 [+0.00, +0.01]; 1.00 |
| 18 | own -0.69 [-0.76, -0.63]; donor's same probe; 1.00 | own -0.70 [-0.76, -0.64]; donor's same probe; 0.99 | own -0.69 [-0.75, -0.63]; donor's -0.01 [-0.02, -0.00]; 0.99 | own -0.69 [-0.75, -0.62]; donor's -0.02 [-0.03, -0.01]; 0.99 |
| 22 | own -1.08 [-1.14, -1.01]; donor's same probe; 0.99 | own -1.05 [-1.13, -0.99]; donor's same probe; 0.98 | own -1.00 [-1.06, -0.93]; donor's -0.07 [-0.09, -0.06]; 0.96 | own -0.93 [-1.00, -0.86]; donor's -0.05 [-0.07, -0.04]; 0.97 |
| 26 | own -1.22 [-1.30, -1.15]; donor's same probe; 0.99 | own -1.21 [-1.28, -1.14]; donor's same probe; 0.96 | own -1.09 [-1.15, -1.02]; donor's -0.12 [-0.15, -0.10]; 0.95 | own -0.96 [-1.03, -0.90]; donor's -0.11 [-0.14, -0.08]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -1.28 [-1.35, -1.21]; donor's same probe; 0.98 | own -1.28 [-1.35, -1.21]; donor's same probe; 0.97 | own -1.28 [-1.36, -1.21]; donor's -0.01 [-0.02, -0.01]; 0.97 | own -1.29 [-1.36, -1.22]; donor's -0.02 [-0.03, -0.02]; 0.96 |
| 18 | own -1.16 [-1.23, -1.09]; donor's same probe; 0.97 | own -1.17 [-1.24, -1.10]; donor's same probe; 0.97 | own -1.18 [-1.25, -1.11]; donor's +0.01 [-0.01, +0.02]; 0.95 | own -1.20 [-1.27, -1.13]; donor's -0.01 [-0.02, +0.00]; 0.96 |
| 22 | own -0.89 [-0.95, -0.84]; donor's same probe; 0.96 | own -0.92 [-0.98, -0.87]; donor's same probe; 0.96 | own -0.99 [-1.04, -0.93]; donor's +0.06 [+0.04, +0.08]; 0.93 | own -1.08 [-1.14, -1.01]; donor's +0.04 [+0.02, +0.05]; 0.94 |
| 26 | own -0.71 [-0.77, -0.65]; donor's same probe; 0.99 | own -0.72 [-0.78, -0.67]; donor's same probe; 0.97 | own -1.03 [-1.09, -0.96]; donor's +0.28 [+0.24, +0.32]; 0.89 | own -1.16 [-1.23, -1.09]; donor's +0.25 [+0.21, +0.29]; 0.94 |

## Probe read at layer 38

Unpatched: H0 -1.83 [-1.92, -1.74], L1 -0.56 [-0.64, -0.47].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -0.58 [-0.67, -0.50]; donor's same probe; 1.00 | own -0.58 [-0.66, -0.50]; donor's same probe; 1.00 | own -0.57 [-0.66, -0.49]; donor's +0.00 [-0.00, +0.01]; 1.00 | own -0.58 [-0.66, -0.50]; donor's +0.00 [-0.00, +0.01]; 1.00 |
| 18 | own -0.72 [-0.80, -0.64]; donor's same probe; 1.00 | own -0.73 [-0.81, -0.64]; donor's same probe; 0.99 | own -0.71 [-0.79, -0.63]; donor's -0.00 [-0.02, +0.01]; 0.99 | own -0.72 [-0.80, -0.63]; donor's +0.00 [-0.01, +0.01]; 0.99 |
| 22 | own -1.24 [-1.33, -1.15]; donor's same probe; 0.99 | own -1.19 [-1.29, -1.11]; donor's same probe; 0.98 | own -1.13 [-1.20, -1.05]; donor's -0.05 [-0.07, -0.03]; 0.96 | own -1.03 [-1.11, -0.94]; donor's +0.01 [-0.01, +0.03]; 0.97 |
| 26 | own -1.47 [-1.56, -1.38]; donor's same probe; 0.99 | own -1.44 [-1.52, -1.35]; donor's same probe; 0.96 | own -1.29 [-1.38, -1.20]; donor's -0.13 [-0.15, -0.11]; 0.95 | own -1.14 [-1.23, -1.05]; donor's -0.06 [-0.07, -0.04]; 0.96 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 14 | own -1.78 [-1.87, -1.70]; donor's same probe; 0.98 | own -1.78 [-1.88, -1.69]; donor's same probe; 0.97 | own -1.79 [-1.88, -1.69]; donor's -0.02 [-0.02, -0.01]; 0.97 | own -1.79 [-1.88, -1.70]; donor's -0.02 [-0.03, -0.02]; 0.96 |
| 18 | own -1.63 [-1.71, -1.55]; donor's same probe; 0.97 | own -1.65 [-1.73, -1.56]; donor's same probe; 0.97 | own -1.67 [-1.75, -1.59]; donor's +0.00 [-0.01, +0.02]; 0.95 | own -1.68 [-1.76, -1.60]; donor's -0.01 [-0.03, -0.00]; 0.96 |
| 22 | own -1.30 [-1.37, -1.22]; donor's same probe; 0.96 | own -1.33 [-1.40, -1.25]; donor's same probe; 0.96 | own -1.39 [-1.47, -1.31]; donor's +0.04 [+0.02, +0.06]; 0.93 | own -1.49 [-1.58, -1.41]; donor's -0.01 [-0.03, +0.01]; 0.94 |
| 26 | own -1.02 [-1.10, -0.95]; donor's same probe; 0.99 | own -1.04 [-1.12, -0.96]; donor's same probe; 0.97 | own -1.35 [-1.44, -1.26]; donor's +0.30 [+0.26, +0.33]; 0.89 | own -1.50 [-1.58, -1.42]; donor's +0.23 [+0.19, +0.26]; 0.94 |

