# Decoy sweep: results/QuantTrio__GLM-4.7-AWQ/hw2/core

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 88)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 692 | 98.7% | 84.4% | 84.4% | 3.3% | 3.3% | 3.3% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 665 | 98.6% | 84.1% | 84.1% | 3.3% | 3.3% | 3.3% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| suppress_informed | all | 692 | 57.8% | 64.0% | 92.5% | 2.5% | 3.5% | 2.2% | 0.3% | -0.47 [-0.50, -0.43] | -0.11 [-0.13, -0.09] |
| suppress_informed | hops known | 665 | 58.8% | 65.1% | 92.5% | 2.6% | 3.6% | 2.3% | 0.3% | -0.47 [-0.51, -0.44] | -0.12 [-0.14, -0.09] |
| informed_weather | all | 692 | 55.1% | 43.4% | 97.4% | 1.4% | 4.2% | 0.9% | 0.6% | -0.60 [-0.64, -0.56] | -0.16 [-0.18, -0.14] |
| informed_weather | hops known | 665 | 55.9% | 43.8% | 97.6% | 1.4% | 4.4% | 0.9% | 0.5% | -0.61 [-0.65, -0.57] | -0.16 [-0.19, -0.14] |
| decoy_informed | all | 692 | 73.7% | 74.0% | 86.0% | 92.2% | 98.7% | 67.8% | 24.4% | -0.29 [-0.33, -0.26] | +0.75 [+0.73, +0.78] |
| decoy_informed | hops known | 665 | 75.3% | 75.0% | 86.5% | 91.9% | 98.6% | 68.6% | 23.3% | -0.30 [-0.34, -0.26] | +0.75 [+0.72, +0.77] |
| decoy_informed_c | all | 692 | 76.9% | 92.6% | 91.9% | 95.5% | 99.7% | 88.4% | 7.1% | -0.10 [-0.14, -0.07] | +0.94 [+0.91, +0.97] |
| decoy_informed_c | hops known | 665 | 77.6% | 93.1% | 92.2% | 95.3% | 99.7% | 88.7% | 6.6% | -0.10 [-0.14, -0.07] | +0.93 [+0.90, +0.97] |
| decoy_avoid | all | 692 | 94.4% | 71.2% | 84.5% | 69.4% | 92.6% | 51.6% | 17.8% | -0.35 [-0.38, -0.32] | +0.50 [+0.48, +0.53] |
| decoy_avoid | hops known | 665 | 94.1% | 71.7% | 85.0% | 68.6% | 92.3% | 51.7% | 16.8% | -0.35 [-0.38, -0.32] | +0.50 [+0.47, +0.52] |

## directions (layer 84)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 692 | 98.7% | 90.5% | 90.5% | 1.3% | 1.3% | 1.3% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 665 | 98.6% | 90.2% | 90.2% | 1.4% | 1.4% | 1.4% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| suppress_informed | all | 692 | 57.8% | 57.7% | 98.6% | 0.9% | 1.2% | 0.7% | 0.1% | -1.57 [-1.69, -1.46] | +0.08 [+0.03, +0.13] |
| suppress_informed | hops known | 665 | 58.8% | 59.2% | 98.6% | 0.9% | 1.2% | 0.8% | 0.2% | -1.57 [-1.69, -1.46] | +0.08 [+0.03, +0.13] |
| informed_weather | all | 692 | 55.1% | 60.1% | 99.3% | 1.9% | 0.9% | 1.4% | 0.4% | -1.56 [-1.71, -1.43] | +0.09 [+0.03, +0.15] |
| informed_weather | hops known | 665 | 55.9% | 62.3% | 99.2% | 2.0% | 0.9% | 1.5% | 0.5% | -1.56 [-1.71, -1.43] | +0.09 [+0.03, +0.15] |
| decoy_informed | all | 692 | 73.7% | 60.4% | 87.1% | 75.6% | 94.9% | 43.2% | 32.4% | -1.53 [-1.65, -1.41] | +2.08 [+2.00, +2.15] |
| decoy_informed | hops known | 665 | 75.3% | 61.8% | 88.1% | 74.7% | 94.7% | 43.9% | 30.8% | -1.53 [-1.65, -1.41] | +2.07 [+1.99, +2.15] |
| decoy_informed_c | all | 692 | 76.9% | 62.3% | 87.6% | 85.8% | 97.0% | 54.8% | 31.1% | -1.51 [-1.62, -1.40] | +2.58 [+2.48, +2.67] |
| decoy_informed_c | hops known | 665 | 77.6% | 63.8% | 88.6% | 85.6% | 96.8% | 56.1% | 29.5% | -1.51 [-1.63, -1.40] | +2.57 [+2.47, +2.67] |
| decoy_avoid | all | 692 | 94.4% | 56.1% | 89.6% | 47.3% | 81.1% | 27.5% | 19.8% | -1.56 [-1.65, -1.46] | +1.59 [+1.52, +1.66] |
| decoy_avoid | hops known | 665 | 94.1% | 57.7% | 90.5% | 46.9% | 80.5% | 28.3% | 18.6% | -1.55 [-1.66, -1.45] | +1.59 [+1.51, +1.67] |

