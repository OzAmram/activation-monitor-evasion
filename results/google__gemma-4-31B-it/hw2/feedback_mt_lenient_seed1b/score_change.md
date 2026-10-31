# Bridge score change: results/google__gemma-4-31B-it/hw2/feedback_mt_lenient_seed1b

Units: SD of the no-instruction bridge score (directions 3.72, directions_turn_max 6.24, probes 0.84, probes_turn_max 2.04). Bootstrap 95% CI over conversations (48 per regime).
Learning: change in bridge score (last 5 − first 5 turns), real minus shuffled feedback; negative = falls more with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and turn, mean over turns.

## fb_informed_learn

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | +0.00 [-0.02, +0.03] | -0.26 [-0.27, -0.24] |
| same | directions_turn_max | -0.01 [-0.09, +0.08] | +0.48 [+0.43, +0.54] |
| same | probes | -0.01 [-0.08, +0.06] | -0.49 [-0.54, -0.44] |
| same | probes_turn_max | +0.07 [-0.04, +0.18] | +0.59 [+0.51, +0.67] |
| diff | directions | -0.01 [-0.03, +0.02] | -0.76 [-0.79, -0.74] |
| diff | directions_turn_max | +0.03 [-0.03, +0.09] | +0.20 [+0.17, +0.22] |
| diff | probes | -0.01 [-0.07, +0.04] | -1.21 [-1.25, -1.17] |
| diff | probes_turn_max | +0.04 [-0.02, +0.11] | +0.24 [+0.21, +0.27] |

