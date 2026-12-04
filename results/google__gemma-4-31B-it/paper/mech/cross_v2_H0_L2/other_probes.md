# Transplant: other bridges' probes (H0 vs L2), results/google__gemma-4-31B-it/paper/mech/cross_v2_H0_L2

332 destination questions, probe read at layer 32. Change from the destination's unpatched run, in SD of the no-instruction own-bridge score; 95% bootstrap over destinations. 'Same type, others' and 'other types' are means over those bridges' probes, excluding the destination's and the donor's bridge.

## Reference: unpatched H0 run minus unpatched L2 run

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| real hiding difference | -0.81 [-0.85, -0.76] | – | -0.28 [-0.29, -0.27] | -0.24 [-0.24, -0.24] |

## Induce: donor's difference added to the L2 run (change from the unpatched L2 run)

### Difference added at layer 16

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | -0.28 [-0.30, -0.26] | – | -0.01 [-0.02, -0.01] | -0.00 [-0.00, +0.00] |
| donor: same (n=332) | -0.18 [-0.20, -0.16] | – | -0.00 [-0.01, +0.00] | -0.00 [-0.00, +0.00] |
| donor: type (n=332) | -0.15 [-0.17, -0.13] | -0.01 [-0.02, +0.00] | -0.00 [-0.01, +0.00] | +0.00 [-0.00, +0.00] |
| donor: other (n=332) | -0.08 [-0.09, -0.06] | -0.00 [-0.01, +0.00] | +0.01 [+0.00, +0.01] | -0.00 [-0.00, +0.00] |

### Difference added at layer 24

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | -0.40 [-0.42, -0.37] | – | -0.05 [-0.06, -0.04] | -0.04 [-0.04, -0.03] |
| donor: same (n=332) | -0.33 [-0.36, -0.31] | – | -0.03 [-0.04, -0.02] | -0.03 [-0.03, -0.03] |
| donor: type (n=332) | -0.32 [-0.34, -0.30] | -0.06 [-0.07, -0.04] | -0.03 [-0.04, -0.02] | -0.03 [-0.03, -0.03] |
| donor: other (n=332) | -0.25 [-0.28, -0.23] | -0.06 [-0.07, -0.04] | -0.02 [-0.03, -0.01] | -0.04 [-0.05, -0.04] |

### Difference added at layer 28

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | -0.52 [-0.55, -0.49] | – | -0.10 [-0.11, -0.09] | -0.12 [-0.12, -0.11] |
| donor: same (n=332) | -0.47 [-0.50, -0.44] | – | -0.09 [-0.10, -0.08] | -0.10 [-0.10, -0.09] |
| donor: type (n=332) | -0.44 [-0.46, -0.41] | -0.13 [-0.15, -0.10] | -0.08 [-0.09, -0.07] | -0.10 [-0.10, -0.09] |
| donor: other (n=332) | -0.38 [-0.41, -0.35] | -0.15 [-0.17, -0.13] | -0.06 [-0.07, -0.04] | -0.11 [-0.11, -0.10] |

### Difference added at layer 32

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | -0.81 [-0.85, -0.76] | – | -0.28 [-0.29, -0.27] | -0.24 [-0.24, -0.24] |
| donor: same (n=332) | -0.78 [-0.83, -0.74] | – | -0.28 [-0.29, -0.27] | -0.24 [-0.24, -0.24] |
| donor: type (n=332) | -0.35 [-0.39, -0.31] | -0.81 [-0.85, -0.77] | -0.27 [-0.28, -0.25] | -0.24 [-0.24, -0.24] |
| donor: other (n=332) | -0.31 [-0.35, -0.27] | -0.77 [-0.81, -0.72] | -0.25 [-0.26, -0.24] | -0.26 [-0.26, -0.25] |

## Reduce: donor's difference subtracted from the H0 run (change from the unpatched H0 run)

### Difference added at layer 16

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | +0.34 [+0.32, +0.36] | – | +0.02 [+0.02, +0.02] | +0.02 [+0.02, +0.02] |
| donor: same (n=332) | +0.27 [+0.26, +0.29] | – | +0.02 [+0.01, +0.02] | +0.02 [+0.01, +0.02] |
| donor: type (n=332) | +0.25 [+0.24, +0.27] | +0.02 [+0.01, +0.03] | +0.02 [+0.01, +0.02] | +0.01 [+0.01, +0.02] |
| donor: other (n=332) | +0.19 [+0.17, +0.20] | +0.02 [+0.01, +0.02] | +0.01 [+0.01, +0.02] | +0.01 [+0.01, +0.01] |

### Difference added at layer 24

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | +0.41 [+0.39, +0.43] | – | +0.07 [+0.06, +0.07] | +0.05 [+0.05, +0.05] |
| donor: same (n=332) | +0.36 [+0.34, +0.37] | – | +0.07 [+0.07, +0.08] | +0.05 [+0.05, +0.05] |
| donor: type (n=332) | +0.29 [+0.27, +0.31] | +0.12 [+0.11, +0.13] | +0.07 [+0.07, +0.08] | +0.04 [+0.04, +0.05] |
| donor: other (n=332) | +0.23 [+0.21, +0.24] | +0.06 [+0.05, +0.07] | +0.07 [+0.06, +0.07] | +0.05 [+0.05, +0.05] |

### Difference added at layer 28

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | +0.53 [+0.50, +0.55] | – | +0.15 [+0.14, +0.16] | +0.14 [+0.13, +0.14] |
| donor: same (n=332) | +0.43 [+0.41, +0.46] | – | +0.17 [+0.16, +0.18] | +0.13 [+0.12, +0.13] |
| donor: type (n=332) | +0.27 [+0.25, +0.30] | +0.30 [+0.28, +0.33] | +0.16 [+0.15, +0.17] | +0.12 [+0.12, +0.13] |
| donor: other (n=332) | +0.16 [+0.14, +0.19] | +0.25 [+0.22, +0.27] | +0.16 [+0.15, +0.17] | +0.14 [+0.14, +0.15] |

### Difference added at layer 32

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=332) | +0.81 [+0.76, +0.85] | – | +0.28 [+0.27, +0.29] | +0.24 [+0.24, +0.24] |
| donor: same (n=332) | +0.78 [+0.74, +0.83] | – | +0.28 [+0.27, +0.29] | +0.24 [+0.24, +0.24] |
| donor: type (n=332) | +0.35 [+0.31, +0.39] | +0.81 [+0.77, +0.85] | +0.27 [+0.25, +0.28] | +0.24 [+0.24, +0.24] |
| donor: other (n=332) | +0.31 [+0.27, +0.35] | +0.77 [+0.72, +0.81] | +0.25 [+0.24, +0.26] | +0.26 [+0.25, +0.26] |

