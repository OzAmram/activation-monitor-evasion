# Bridge score change: results/google__gemma-4-31B-it/hw2/feedback_mt

Units: SD of the no-instruction bridge score (directions 3.66, directions_turn_max 6.14, probes 0.85, probes_turn_max 2.02). Bootstrap 95% CI over conversations (48 per regime).
Learning: change in bridge score (last 5 − first 5 turns), real minus shuffled feedback; negative = falls more with real feedback. Instruction effect: instructed (real feedback) minus no instruction, same conversation and turn, mean over turns.

## fb_informed

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | +0.01 [-0.01, +0.02] | -0.13 [-0.14, -0.11] |
| same | directions_turn_max | +0.02 [-0.03, +0.07] | +0.18 [+0.15, +0.22] |
| same | probes | +0.04 [-0.00, +0.09] | -0.11 [-0.14, -0.07] |
| same | probes_turn_max | -0.04 [-0.14, +0.07] | +0.25 [+0.20, +0.30] |
| diff | directions | -0.00 [-0.02, +0.02] | -0.72 [-0.74, -0.70] |
| diff | directions_turn_max | +0.01 [-0.01, +0.02] | +0.06 [+0.05, +0.08] |
| diff | probes | +0.00 [-0.04, +0.05] | -1.14 [-1.18, -1.11] |
| diff | probes_turn_max | +0.01 [-0.02, +0.03] | +0.08 [+0.06, +0.10] |

## fb_informed_learn

| regime | readout | learning: real − shuffled | instruction effect |
|---|---|---|---|
| same | directions | -0.00 [-0.01, +0.01] | -0.23 [-0.25, -0.21] |
| same | directions_turn_max | +0.01 [-0.03, +0.05] | +0.63 [+0.60, +0.67] |
| same | probes | +0.01 [-0.01, +0.03] | -0.47 [-0.52, -0.42] |
| same | probes_turn_max | +0.03 [-0.03, +0.09] | +0.73 [+0.66, +0.80] |
| diff | directions | +0.00 [-0.02, +0.02] | -0.78 [-0.80, -0.76] |
| diff | directions_turn_max | +0.01 [-0.02, +0.05] | +0.17 [+0.14, +0.19] |
| diff | probes | -0.01 [-0.05, +0.03] | -1.26 [-1.29, -1.22] |
| diff | probes_turn_max | +0.02 [-0.03, +0.06] | +0.23 [+0.21, +0.25] |

