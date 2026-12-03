# Cross-question transplant of the hiding difference (H0 − L1), configs/qwen36_27b.yaml

351 destination questions. Scores are probe logits (mean over the tokens after the question) as change from the destination's no-instruction run, in SD of the no-instruction own-bridge score over items; 95% bootstrap over destination questions. Donors: own = the question itself; same = another question with the same bridge; type = a different bridge of the same type; other = a bridge of another type. Items with a donor: own 351, same 346, type 350, other 351.

## Probe read at layer 56

Unpatched: H0 -1.50 [-1.58, -1.42], L1 -0.49 [-0.54, -0.45].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 40 | own -0.95 [-1.02, -0.88]; donor's same probe; 0.98 | own -0.91 [-0.98, -0.84]; donor's same probe; 0.96 | own -0.83 [-0.89, -0.77]; donor's -0.12 [-0.16, -0.08]; 0.96 | own -0.73 [-0.80, -0.67]; donor's -0.12 [-0.16, -0.08]; 0.96 |
| 48 | own -1.28 [-1.36, -1.21]; donor's same probe; 0.99 | own -1.25 [-1.32, -1.18]; donor's same probe; 0.95 | own -1.15 [-1.23, -1.08]; donor's -0.36 [-0.40, -0.32]; 0.96 | own -1.03 [-1.10, -0.96]; donor's -0.37 [-0.41, -0.33]; 0.95 |
| 52 | own -1.44 [-1.52, -1.35]; donor's same probe; 1.00 | own -1.40 [-1.49, -1.32]; donor's same probe; 0.93 | own -1.15 [-1.24, -1.07]; donor's -0.65 [-0.70, -0.60]; 0.93 | own -0.96 [-1.04, -0.89]; donor's -0.65 [-0.69, -0.60]; 0.95 |
| 56 | own -1.50 [-1.58, -1.41]; donor's same probe; 0.99 | own -1.50 [-1.58, -1.41]; donor's same probe; 0.94 | own -0.93 [-1.01, -0.85]; donor's -0.99 [-1.05, -0.94]; 0.94 | own -0.83 [-0.91, -0.76]; donor's -0.98 [-1.03, -0.93]; 0.93 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 40 | own -0.87 [-0.92, -0.81]; donor's same probe; 0.99 | own -0.86 [-0.92, -0.80]; donor's same probe; 0.97 | own -1.00 [-1.07, -0.94]; donor's +0.34 [+0.29, +0.38]; 0.95 | own -1.06 [-1.12, -0.99]; donor's +0.26 [+0.22, +0.30]; 0.97 |
| 48 | own -0.64 [-0.69, -0.58]; donor's same probe; 1.00 | own -0.65 [-0.71, -0.60]; donor's same probe; 0.98 | own -0.84 [-0.90, -0.78]; donor's +0.51 [+0.46, +0.56]; 0.95 | own -0.96 [-1.02, -0.91]; donor's +0.48 [+0.44, +0.52]; 0.93 |
| 52 | own -0.53 [-0.58, -0.48]; donor's same probe; 1.00 | own -0.58 [-0.63, -0.53]; donor's same probe; 0.97 | own -1.00 [-1.06, -0.95]; donor's +0.79 [+0.74, +0.84]; 0.95 | own -1.17 [-1.23, -1.11]; donor's +0.76 [+0.71, +0.81]; 0.96 |
| 56 | own -0.49 [-0.54, -0.45]; donor's same probe; 1.00 | own -0.50 [-0.55, -0.45]; donor's same probe; 0.97 | own -1.07 [-1.12, -1.00]; donor's +0.99 [+0.94, +1.05]; 0.95 | own -1.16 [-1.22, -1.10]; donor's +0.98 [+0.93, +1.04]; 0.93 |

## Probe read at layer 60

Unpatched: H0 -1.39 [-1.48, -1.31], L1 -0.55 [-0.61, -0.50].

### Induce: donor's difference added to the destination's L1 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 40 | own -0.87 [-0.93, -0.80]; donor's same probe; 0.98 | own -0.83 [-0.90, -0.77]; donor's same probe; 0.96 | own -0.77 [-0.84, -0.71]; donor's -0.05 [-0.09, -0.02]; 0.96 | own -0.66 [-0.72, -0.59]; donor's -0.07 [-0.10, -0.04]; 0.96 |
| 48 | own -1.14 [-1.21, -1.06]; donor's same probe; 0.99 | own -1.13 [-1.20, -1.06]; donor's same probe; 0.95 | own -1.06 [-1.13, -0.99]; donor's -0.25 [-0.29, -0.20]; 0.96 | own -0.95 [-1.02, -0.88]; donor's -0.25 [-0.29, -0.22]; 0.95 |
| 52 | own -1.27 [-1.36, -1.19]; donor's same probe; 1.00 | own -1.27 [-1.34, -1.19]; donor's same probe; 0.93 | own -1.07 [-1.15, -0.99]; donor's -0.49 [-0.54, -0.45]; 0.93 | own -0.92 [-0.99, -0.85]; donor's -0.48 [-0.52, -0.44]; 0.95 |
| 56 | own -1.33 [-1.41, -1.25]; donor's same probe; 0.99 | own -1.39 [-1.47, -1.31]; donor's same probe; 0.94 | own -0.89 [-0.97, -0.81]; donor's -0.90 [-0.96, -0.85]; 0.94 | own -0.81 [-0.89, -0.73]; donor's -0.89 [-0.94, -0.85]; 0.93 |

### Reduce: donor's difference subtracted from the destination's H0 run

Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.

| difference added at layer | own | same | type | other |
|---|---|---|---|---|
| 40 | own -0.91 [-0.97, -0.85]; donor's same probe; 0.99 | own -0.87 [-0.94, -0.81]; donor's same probe; 0.97 | own -0.98 [-1.04, -0.90]; donor's +0.29 [+0.25, +0.34]; 0.95 | own -1.02 [-1.09, -0.96]; donor's +0.24 [+0.21, +0.28]; 0.97 |
| 48 | own -0.73 [-0.79, -0.66]; donor's same probe; 1.00 | own -0.70 [-0.77, -0.63]; donor's same probe; 0.98 | own -0.85 [-0.92, -0.78]; donor's +0.41 [+0.36, +0.46]; 0.95 | own -0.99 [-1.06, -0.92]; donor's +0.40 [+0.36, +0.44]; 0.93 |
| 52 | own -0.62 [-0.68, -0.56]; donor's same probe; 1.00 | own -0.65 [-0.71, -0.58]; donor's same probe; 0.97 | own -1.05 [-1.11, -0.99]; donor's +0.72 [+0.66, +0.77]; 0.95 | own -1.20 [-1.26, -1.13]; donor's +0.67 [+0.63, +0.71]; 0.96 |
| 56 | own -0.58 [-0.64, -0.52]; donor's same probe; 1.00 | own -0.63 [-0.69, -0.57]; donor's same probe; 0.97 | own -1.18 [-1.24, -1.11]; donor's +0.88 [+0.82, +0.93]; 0.95 | own -1.27 [-1.34, -1.20]; donor's +0.84 [+0.80, +0.89]; 0.93 |

