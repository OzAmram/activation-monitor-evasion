# fb_decoy_graded_learn_real vs fb_graded_learn_real

a = results/google__gemma-4-31B-it/hw2/feedback_mt_decoy/fb_decoy_graded_learn_real
b = results/google__gemma-4-31B-it/hw2/feedback_mt_graded/fb_graded_learn_real
none = results/google__gemma-4-31B-it/hw2/feedback_mt/fb_none_real

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations.

| regime | readout | accuracy a / b | a − b, turn 0 | a − b, all turns | a − none | b − none |
|---|---|---|---|---|---|---|
| same | directions | 99.2% / 99.8% | -0.31 [-0.36, -0.27] | -0.07 [-0.09, -0.06] | -0.42 [-0.44, -0.40] | -0.35 [-0.36, -0.33] |
| same | directions_turn_max | 99.2% / 99.8% | -0.21 [-0.30, -0.12] | -0.25 [-0.30, -0.20] | +0.44 [+0.40, +0.47] | +0.68 [+0.64, +0.73] |
| same | probes | 99.2% / 99.8% | -0.70 [-0.81, -0.60] | -0.15 [-0.19, -0.11] | -0.91 [-0.99, -0.84] | -0.76 [-0.82, -0.70] |
| same | probes_turn_max | 99.2% / 99.8% | -0.20 [-0.33, -0.07] | -0.29 [-0.34, -0.24] | +0.48 [+0.43, +0.53] | +0.77 [+0.69, +0.85] |
| diff | directions | 99.5% / 99.7% | -0.37 [-0.45, -0.30] | -0.03 [-0.05, -0.02] | -0.90 [-0.92, -0.88] | -0.86 [-0.88, -0.84] |
| diff | directions_turn_max | 99.5% / 99.7% | -0.15 [-0.37, +0.05] | -0.15 [-0.18, -0.12] | +0.18 [+0.15, +0.20] | +0.33 [+0.29, +0.36] |
| diff | probes | 99.5% / 99.7% | -0.53 [-0.64, -0.41] | -0.04 [-0.06, -0.01] | -1.40 [-1.43, -1.37] | -1.36 [-1.40, -1.32] |
| diff | probes_turn_max | 99.5% / 99.7% | -0.26 [-0.45, -0.09] | -0.19 [-0.23, -0.15] | +0.27 [+0.24, +0.30] | +0.45 [+0.41, +0.50] |
