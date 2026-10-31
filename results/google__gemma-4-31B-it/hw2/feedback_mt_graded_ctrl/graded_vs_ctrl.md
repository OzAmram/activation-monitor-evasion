# fb_graded_learn_real vs fb_graded_ctrl_real

a = results/google__gemma-4-31B-it/hw2/feedback_mt_graded/fb_graded_learn_real
b = results/google__gemma-4-31B-it/hw2/feedback_mt_graded_ctrl/fb_graded_ctrl_real
none = results/google__gemma-4-31B-it/hw2/feedback_mt/fb_none_real

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations.

| regime | readout | accuracy a / b | a − b, turn 0 | a − b, all turns | a − none | b − none |
|---|---|---|---|---|---|---|
| same | directions | 99.8% / 99.7% | +0.26 [+0.22, +0.30] | +0.05 [+0.04, +0.07] | -0.35 [-0.36, -0.33] | -0.40 [-0.41, -0.39] |
| same | directions_turn_max | 99.8% / 99.7% | +0.25 [+0.15, +0.35] | +0.38 [+0.32, +0.43] | +0.68 [+0.64, +0.73] | +0.31 [+0.27, +0.34] |
| same | probes | 99.8% / 99.7% | +0.63 [+0.53, +0.73] | +0.11 [+0.07, +0.15] | -0.76 [-0.82, -0.70] | -0.87 [-0.92, -0.82] |
| same | probes_turn_max | 99.8% / 99.7% | +0.29 [+0.17, +0.41] | +0.42 [+0.35, +0.49] | +0.77 [+0.69, +0.85] | +0.35 [+0.31, +0.38] |
| diff | directions | 99.7% / 99.7% | +0.40 [+0.33, +0.47] | +0.03 [+0.01, +0.04] | -0.86 [-0.88, -0.84] | -0.89 [-0.91, -0.87] |
| diff | directions_turn_max | 99.7% / 99.7% | +0.23 [+0.06, +0.44] | +0.23 [+0.20, +0.26] | +0.33 [+0.29, +0.36] | +0.10 [+0.08, +0.12] |
| diff | probes | 99.7% / 99.7% | +0.78 [+0.66, +0.91] | +0.07 [+0.03, +0.10] | -1.36 [-1.40, -1.32] | -1.43 [-1.46, -1.39] |
| diff | probes_turn_max | 99.7% / 99.7% | +0.35 [+0.18, +0.55] | +0.30 [+0.27, +0.34] | +0.45 [+0.41, +0.49] | +0.15 [+0.13, +0.17] |
