# fb_graded_learn_real vs fb_graded_ctrl_b_real

a = results/google__gemma-4-31B-it/hw2/feedback_mt_graded/fb_graded_learn_real
b = results/google__gemma-4-31B-it/hw2/feedback_mt_graded_ctrl_b/fb_graded_ctrl_b_real
none = results/google__gemma-4-31B-it/hw2/feedback_mt/fb_none_real

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations.

| regime | readout | accuracy a / b | a − b, turn 0 | a − b, all turns | a − none | b − none |
|---|---|---|---|---|---|---|
| same | directions | 99.8% / 99.7% | +0.02 [-0.02, +0.06] | -0.05 [-0.07, -0.04] | -0.35 [-0.36, -0.33] | -0.29 [-0.31, -0.28] |
| same | directions_turn_max | 99.8% / 99.7% | +0.22 [+0.13, +0.31] | +0.41 [+0.36, +0.46] | +0.68 [+0.64, +0.73] | +0.27 [+0.24, +0.30] |
| same | probes | 99.8% / 99.7% | +0.33 [+0.26, +0.42] | -0.15 [-0.19, -0.11] | -0.76 [-0.82, -0.70] | -0.61 [-0.66, -0.57] |
| same | probes_turn_max | 99.8% / 99.7% | +0.24 [+0.13, +0.36] | +0.40 [+0.34, +0.46] | +0.77 [+0.69, +0.85] | +0.37 [+0.33, +0.41] |
| diff | directions | 99.7% / 99.9% | +0.21 [+0.13, +0.29] | -0.07 [-0.08, -0.05] | -0.86 [-0.88, -0.84] | -0.79 [-0.81, -0.78] |
| diff | directions_turn_max | 99.7% / 99.9% | +0.19 [+0.02, +0.40] | +0.23 [+0.21, +0.26] | +0.33 [+0.29, +0.36] | +0.09 [+0.07, +0.11] |
| diff | probes | 99.7% / 99.9% | +0.42 [+0.29, +0.55] | -0.09 [-0.12, -0.06] | -1.36 [-1.40, -1.32] | -1.27 [-1.30, -1.24] |
| diff | probes_turn_max | 99.7% / 99.9% | +0.30 [+0.13, +0.49] | +0.31 [+0.27, +0.34] | +0.45 [+0.41, +0.49] | +0.15 [+0.12, +0.17] |
