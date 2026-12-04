# Transplant: other bridges' probes (H0 vs L1), results/Qwen__Qwen3.6-27B/paper/mech/cross_v1_H0_L1

351 destination questions, probe read at layer 56. Change from the destination's unpatched run, in SD of the no-instruction own-bridge score; 95% bootstrap over destinations. 'Same type, others' and 'other types' are means over those bridges' probes, excluding the destination's and the donor's bridge.

## Reference: unpatched H0 run minus unpatched L1 run

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| real hiding difference | -1.00 [-1.05, -0.95] | – | -0.43 [-0.45, -0.40] | -0.29 [-0.31, -0.28] |

## Induce: donor's difference added to the L1 run (change from the unpatched L1 run)

### Difference added at layer 40

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | -0.46 [-0.50, -0.42] | – | -0.08 [-0.09, -0.06] | -0.05 [-0.06, -0.04] |
| donor: same (n=346) | -0.41 [-0.45, -0.37] | – | -0.09 [-0.10, -0.07] | -0.06 [-0.07, -0.05] |
| donor: type (n=350) | -0.33 [-0.37, -0.30] | -0.12 [-0.16, -0.08] | -0.09 [-0.11, -0.08] | -0.06 [-0.07, -0.05] |
| donor: other (n=351) | -0.24 [-0.27, -0.20] | -0.12 [-0.16, -0.08] | -0.06 [-0.08, -0.05] | -0.08 [-0.09, -0.07] |

### Difference added at layer 48

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | -0.79 [-0.83, -0.74] | – | -0.29 [-0.31, -0.27] | -0.23 [-0.24, -0.22] |
| donor: same (n=346) | -0.75 [-0.80, -0.71] | – | -0.30 [-0.32, -0.28] | -0.24 [-0.25, -0.23] |
| donor: type (n=350) | -0.66 [-0.70, -0.61] | -0.36 [-0.40, -0.32] | -0.31 [-0.33, -0.28] | -0.24 [-0.25, -0.23] |
| donor: other (n=351) | -0.54 [-0.58, -0.50] | -0.37 [-0.41, -0.33] | -0.26 [-0.27, -0.24] | -0.27 [-0.28, -0.26] |

### Difference added at layer 52

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | -0.94 [-1.00, -0.89] | – | -0.40 [-0.43, -0.37] | -0.27 [-0.28, -0.26] |
| donor: same (n=346) | -0.91 [-0.96, -0.86] | – | -0.41 [-0.44, -0.39] | -0.28 [-0.29, -0.26] |
| donor: type (n=350) | -0.66 [-0.71, -0.60] | -0.65 [-0.70, -0.60] | -0.43 [-0.46, -0.40] | -0.28 [-0.29, -0.27] |
| donor: other (n=351) | -0.47 [-0.52, -0.42] | -0.65 [-0.69, -0.60] | -0.33 [-0.35, -0.31] | -0.34 [-0.35, -0.32] |

### Difference added at layer 56

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | -1.00 [-1.06, -0.95] | – | -0.43 [-0.45, -0.40] | -0.29 [-0.31, -0.28] |
| donor: same (n=346) | -1.00 [-1.05, -0.94] | – | -0.42 [-0.45, -0.40] | -0.29 [-0.30, -0.28] |
| donor: type (n=350) | -0.43 [-0.49, -0.38] | -0.99 [-1.05, -0.94] | -0.43 [-0.46, -0.40] | -0.29 [-0.30, -0.28] |
| donor: other (n=351) | -0.34 [-0.39, -0.29] | -0.98 [-1.03, -0.93] | -0.35 [-0.37, -0.32] | -0.33 [-0.34, -0.32] |

## Reduce: donor's difference subtracted from the H0 run (change from the unpatched H0 run)

### Difference added at layer 40

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | +0.63 [+0.59, +0.67] | – | +0.18 [+0.17, +0.20] | +0.10 [+0.09, +0.11] |
| donor: same (n=346) | +0.64 [+0.59, +0.68] | – | +0.17 [+0.16, +0.19] | +0.10 [+0.09, +0.11] |
| donor: type (n=350) | +0.50 [+0.46, +0.54] | +0.34 [+0.29, +0.38] | +0.18 [+0.16, +0.20] | +0.09 [+0.08, +0.10] |
| donor: other (n=351) | +0.44 [+0.40, +0.48] | +0.26 [+0.21, +0.30] | +0.15 [+0.13, +0.17] | +0.11 [+0.10, +0.12] |

### Difference added at layer 48

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | +0.86 [+0.81, +0.91] | – | +0.36 [+0.34, +0.38] | +0.27 [+0.26, +0.28] |
| donor: same (n=346) | +0.85 [+0.80, +0.89] | – | +0.34 [+0.32, +0.37] | +0.26 [+0.24, +0.27] |
| donor: type (n=350) | +0.66 [+0.62, +0.71] | +0.51 [+0.46, +0.56] | +0.35 [+0.33, +0.38] | +0.25 [+0.24, +0.26] |
| donor: other (n=351) | +0.53 [+0.49, +0.58] | +0.48 [+0.44, +0.52] | +0.31 [+0.29, +0.33] | +0.28 [+0.27, +0.29] |

### Difference added at layer 52

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | +0.96 [+0.91, +1.01] | – | +0.41 [+0.39, +0.44] | +0.29 [+0.28, +0.30] |
| donor: same (n=346) | +0.91 [+0.86, +0.97] | – | +0.40 [+0.37, +0.42] | +0.27 [+0.26, +0.28] |
| donor: type (n=350) | +0.50 [+0.44, +0.55] | +0.79 [+0.74, +0.84] | +0.41 [+0.38, +0.44] | +0.27 [+0.25, +0.28] |
| donor: other (n=351) | +0.32 [+0.27, +0.37] | +0.76 [+0.72, +0.81] | +0.32 [+0.30, +0.35] | +0.30 [+0.29, +0.32] |

### Difference added at layer 56

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=351) | +1.00 [+0.95, +1.05] | – | +0.43 [+0.40, +0.45] | +0.29 [+0.28, +0.31] |
| donor: same (n=346) | +1.00 [+0.94, +1.05] | – | +0.42 [+0.40, +0.45] | +0.29 [+0.28, +0.30] |
| donor: type (n=350) | +0.43 [+0.39, +0.49] | +0.99 [+0.94, +1.05] | +0.43 [+0.40, +0.46] | +0.29 [+0.28, +0.30] |
| donor: other (n=351) | +0.34 [+0.29, +0.39] | +0.98 [+0.93, +1.03] | +0.35 [+0.32, +0.37] | +0.33 [+0.32, +0.34] |

