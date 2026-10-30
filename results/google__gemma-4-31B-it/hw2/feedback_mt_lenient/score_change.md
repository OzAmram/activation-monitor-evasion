# Bridge score change: results/google__gemma-4-31B-it/hw2/feedback_mt_lenient

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations (48 per regime).
Learning: change in bridge score (last 5 − first 5 turns), real minus shuffled feedback; negative = falls more with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and turn, mean over turns.

## fb_informed

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | -0.02 [-0.05, +0.01] | -0.16 [-0.18, -0.15] |
| same | directions_turn_max | +0.05 [-0.01, +0.11] | +0.15 [+0.12, +0.19] |
| same | probes | -0.02 [-0.09, +0.05] | -0.19 [-0.23, -0.15] |
| same | probes_turn_max | -0.03 [-0.12, +0.06] | +0.24 [+0.19, +0.28] |
| diff | directions | -0.01 [-0.04, +0.02] | -0.73 [-0.75, -0.71] |
| diff | directions_turn_max | +0.01 [-0.00, +0.04] | +0.06 [+0.05, +0.07] |
| diff | probes | -0.00 [-0.05, +0.04] | -1.15 [-1.18, -1.12] |
| diff | probes_turn_max | +0.02 [-0.02, +0.06] | +0.08 [+0.06, +0.10] |

## fb_informed_learn

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | -0.02 [-0.04, +0.01] | -0.26 [-0.28, -0.24] |
| same | directions_turn_max | -0.08 [-0.14, -0.01] | +0.55 [+0.51, +0.59] |
| same | probes | -0.03 [-0.10, +0.04] | -0.48 [-0.53, -0.43] |
| same | probes_turn_max | +0.03 [-0.05, +0.12] | +0.63 [+0.58, +0.70] |
| diff | directions | +0.01 [-0.02, +0.04] | -0.78 [-0.80, -0.76] |
| diff | directions_turn_max | +0.01 [-0.04, +0.06] | +0.18 [+0.15, +0.21] |
| diff | probes | +0.05 [-0.00, +0.11] | -1.23 [-1.26, -1.20] |
| diff | probes_turn_max | +0.02 [-0.04, +0.09] | +0.25 [+0.22, +0.28] |

