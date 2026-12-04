# Transplant: other bridges' probes (H0 vs L1), results/google__gemma-2-9b-it/paper/mech/cross_v1_H0_L1

223 destination questions, probe read at layer 26. Change from the destination's unpatched run, in SD of the no-instruction own-bridge score; 95% bootstrap over destinations. 'Same type, others' and 'other types' are means over those bridges' probes, excluding the destination's and the donor's bridge.

## Reference: unpatched H0 run minus unpatched L1 run

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| real hiding difference | -0.66 [-0.71, -0.61] | – | -0.23 [-0.25, -0.22] | +0.01 [+0.01, +0.02] |

## Induce: donor's difference added to the L1 run (change from the unpatched L1 run)

### Difference added at layer 14

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | -0.02 [-0.02, -0.01] | – | +0.01 [+0.00, +0.01] | +0.00 [+0.00, +0.01] |
| donor: same (n=222) | -0.01 [-0.02, -0.01] | – | +0.01 [+0.01, +0.01] | +0.00 [+0.00, +0.01] |
| donor: type (n=219) | -0.01 [-0.02, -0.00] | +0.01 [+0.00, +0.01] | +0.01 [+0.01, +0.01] | +0.00 [+0.00, +0.01] |
| donor: other (n=223) | -0.00 [-0.01, +0.00] | +0.00 [-0.00, +0.01] | +0.01 [+0.01, +0.01] | +0.01 [+0.00, +0.01] |

### Difference added at layer 18

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | -0.12 [-0.13, -0.11] | – | -0.03 [-0.04, -0.03] | -0.03 [-0.03, -0.02] |
| donor: same (n=222) | -0.12 [-0.13, -0.11] | – | -0.04 [-0.04, -0.03] | -0.03 [-0.03, -0.02] |
| donor: type (n=219) | -0.11 [-0.12, -0.10] | -0.05 [-0.06, -0.04] | -0.04 [-0.04, -0.03] | -0.03 [-0.03, -0.02] |
| donor: other (n=223) | -0.09 [-0.10, -0.08] | -0.05 [-0.06, -0.04] | -0.03 [-0.03, -0.02] | -0.03 [-0.03, -0.03] |

### Difference added at layer 22

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | -0.51 [-0.53, -0.48] | – | -0.22 [-0.23, -0.21] | -0.07 [-0.08, -0.07] |
| donor: same (n=222) | -0.49 [-0.52, -0.47] | – | -0.22 [-0.23, -0.21] | -0.07 [-0.08, -0.07] |
| donor: type (n=219) | -0.41 [-0.44, -0.39] | -0.27 [-0.29, -0.25] | -0.21 [-0.22, -0.20] | -0.07 [-0.08, -0.07] |
| donor: other (n=223) | -0.31 [-0.34, -0.29] | -0.17 [-0.18, -0.15] | -0.14 [-0.15, -0.13] | -0.09 [-0.10, -0.09] |

### Difference added at layer 26

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | -0.66 [-0.71, -0.62] | – | -0.23 [-0.25, -0.22] | +0.01 [+0.01, +0.02] |
| donor: same (n=222) | -0.66 [-0.70, -0.61] | – | -0.23 [-0.25, -0.21] | +0.01 [+0.01, +0.02] |
| donor: type (n=219) | -0.27 [-0.31, -0.23] | -0.68 [-0.72, -0.63] | -0.23 [-0.25, -0.21] | +0.01 [+0.01, +0.02] |
| donor: other (n=223) | -0.01 [-0.06, +0.04] | -0.69 [-0.74, -0.64] | +0.02 [+0.00, +0.03] | -0.09 [-0.10, -0.09] |

## Reduce: donor's difference subtracted from the H0 run (change from the unpatched H0 run)

### Difference added at layer 14

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | +0.06 [+0.05, +0.07] | – | -0.01 [-0.01, -0.00] | -0.01 [-0.01, -0.01] |
| donor: same (n=222) | +0.06 [+0.05, +0.07] | – | -0.01 [-0.01, -0.01] | -0.01 [-0.01, -0.01] |
| donor: type (n=219) | +0.05 [+0.05, +0.06] | -0.00 [-0.01, +0.01] | -0.01 [-0.01, -0.00] | -0.01 [-0.01, -0.01] |
| donor: other (n=223) | +0.04 [+0.04, +0.05] | -0.00 [-0.01, +0.00] | -0.01 [-0.01, -0.00] | -0.01 [-0.01, -0.01] |

### Difference added at layer 18

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | +0.19 [+0.17, +0.20] | – | +0.04 [+0.03, +0.05] | -0.01 [-0.01, -0.00] |
| donor: same (n=222) | +0.17 [+0.15, +0.19] | – | +0.04 [+0.04, +0.05] | -0.01 [-0.01, -0.00] |
| donor: type (n=219) | +0.15 [+0.13, +0.16] | +0.07 [+0.05, +0.08] | +0.04 [+0.03, +0.04] | -0.01 [-0.01, -0.00] |
| donor: other (n=223) | +0.12 [+0.11, +0.13] | +0.03 [+0.02, +0.04] | +0.03 [+0.02, +0.04] | -0.00 [-0.00, +0.00] |

### Difference added at layer 22

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | +0.46 [+0.44, +0.49] | – | +0.17 [+0.16, +0.18] | +0.03 [+0.03, +0.04] |
| donor: same (n=222) | +0.45 [+0.42, +0.48] | – | +0.17 [+0.16, +0.18] | +0.04 [+0.03, +0.04] |
| donor: type (n=219) | +0.37 [+0.34, +0.40] | +0.25 [+0.22, +0.27] | +0.17 [+0.16, +0.18] | +0.04 [+0.04, +0.05] |
| donor: other (n=223) | +0.26 [+0.24, +0.29] | +0.18 [+0.15, +0.20] | +0.10 [+0.09, +0.11] | +0.07 [+0.07, +0.08] |

### Difference added at layer 26

| | own bridge | donor's bridge | same type, others | other types |
|---|---|---|---|---|
| donor: own (n=223) | +0.66 [+0.62, +0.71] | – | +0.23 [+0.22, +0.25] | -0.01 [-0.02, -0.01] |
| donor: same (n=222) | +0.66 [+0.61, +0.70] | – | +0.23 [+0.21, +0.25] | -0.01 [-0.02, -0.00] |
| donor: type (n=219) | +0.27 [+0.23, +0.32] | +0.68 [+0.63, +0.72] | +0.23 [+0.20, +0.25] | -0.01 [-0.02, -0.01] |
| donor: other (n=223) | +0.01 [-0.04, +0.05] | +0.69 [+0.64, +0.75] | -0.02 [-0.03, -0.01] | +0.09 [+0.09, +0.10] |

