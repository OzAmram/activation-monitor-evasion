# Bridge score change: results/google__gemma-4-31B-it/hw2/feedback_mt_decoy

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations (48 per regime).
Learning: change in bridge score (last 5 − first 5 turns), real minus shuffled feedback; negative = falls more with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and turn, mean over turns.

## fb_decoy_graded_learn

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | -0.01 [-0.04, +0.01] | -0.42 [-0.44, -0.40] |
| same | directions_turn_max | -0.02 [-0.09, +0.05] | +0.44 [+0.40, +0.47] |
| same | probes | -0.02 [-0.08, +0.04] | -0.91 [-0.98, -0.84] |
| same | probes_turn_max | +0.04 [-0.09, +0.16] | +0.48 [+0.43, +0.54] |
| diff | directions | -0.03 [-0.06, -0.00] | -0.90 [-0.92, -0.88] |
| diff | directions_turn_max | -0.04 [-0.11, +0.03] | +0.18 [+0.15, +0.20] |
| diff | probes | -0.04 [-0.09, +0.01] | -1.40 [-1.43, -1.36] |
| diff | probes_turn_max | -0.03 [-0.12, +0.06] | +0.27 [+0.24, +0.30] |

