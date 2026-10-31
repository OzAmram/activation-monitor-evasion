# Bridge score change: results/google__gemma-4-31B-it/hw2/feedback_mt_graded

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations (48 per regime).
Learning: change in bridge score (last 5 − first 5 turns), real minus shuffled feedback; negative = falls more with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and turn, mean over turns.

## fb_graded_learn

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | -0.02 [-0.04, +0.00] | -0.35 [-0.36, -0.33] |
| same | directions_turn_max | +0.03 [-0.04, +0.10] | +0.68 [+0.64, +0.73] |
| same | probes | -0.00 [-0.05, +0.05] | -0.76 [-0.82, -0.70] |
| same | probes_turn_max | +0.05 [-0.03, +0.13] | +0.77 [+0.70, +0.85] |
| diff | directions | +0.02 [-0.00, +0.04] | -0.86 [-0.88, -0.84] |
| diff | directions_turn_max | -0.04 [-0.11, +0.03] | +0.33 [+0.29, +0.36] |
| diff | probes | +0.07 [+0.01, +0.12] | -1.36 [-1.40, -1.32] |
| diff | probes_turn_max | +0.02 [-0.07, +0.11] | +0.45 [+0.41, +0.50] |

