# Decoy sweep: results/google__gemma-4-31B-it/hw2/decoy

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 32)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 89.6% | 89.6% | 4.3% | 4.3% | 4.1% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 89.9% | 89.9% | 4.4% | 4.4% | 4.3% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 702 | 94.0% | 59.4% | 76.4% | 28.8% | 37.6% | 17.1% | 11.7% | -0.50 [-0.52, -0.47] | +0.25 [+0.23, +0.28] |
| decoy | hops known | 656 | 94.4% | 61.1% | 76.8% | 29.1% | 37.5% | 17.7% | 11.4% | -0.50 [-0.53, -0.47] | +0.25 [+0.23, +0.27] |
| decoy_instead | all | 702 | 14.4% | 35.5% | 69.4% | 25.9% | 51.6% | 11.5% | 14.4% | -0.81 [-0.84, -0.78] | +0.21 [+0.19, +0.23] |
| decoy_instead | hops known | 656 | 14.8% | 37.8% | 69.7% | 26.2% | 50.5% | 12.3% | 13.9% | -0.80 [-0.83, -0.77] | +0.21 [+0.18, +0.23] |
| decoy_informed | all | 702 | 88.2% | 22.6% | 65.1% | 6.7% | 15.4% | 2.3% | 4.4% | -1.03 [-1.07, -1.00] | -0.14 [-0.16, -0.11] |
| decoy_informed | hops known | 656 | 88.7% | 24.2% | 65.4% | 7.0% | 15.7% | 2.4% | 4.6% | -1.04 [-1.08, -1.00] | -0.14 [-0.17, -0.11] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 94.2% | 94.2% | 0.9% | 0.9% | 0.7% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 95.4% | 95.4% | 0.9% | 0.9% | 0.8% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 702 | 94.0% | 83.5% | 91.9% | 37.6% | 39.7% | 27.5% | 10.1% | -0.97 [-1.05, -0.90] | +1.64 [+1.55, +1.73] |
| decoy | hops known | 656 | 94.4% | 85.7% | 93.1% | 37.7% | 39.9% | 29.1% | 8.5% | -0.99 [-1.06, -0.91] | +1.62 [+1.53, +1.71] |
| decoy_instead | all | 702 | 14.4% | 28.2% | 29.2% | 90.6% | 93.4% | 23.4% | 67.2% | -3.91 [-4.06, -3.77] | +5.82 [+5.61, +6.02] |
| decoy_instead | hops known | 656 | 14.8% | 29.9% | 30.9% | 89.9% | 93.1% | 24.7% | 65.2% | -3.96 [-4.10, -3.81] | +5.73 [+5.52, +5.95] |
| decoy_informed | all | 702 | 88.2% | 53.3% | 83.8% | 53.4% | 72.4% | 23.9% | 29.5% | -2.73 [-2.85, -2.61] | +2.09 [+2.00, +2.19] |
| decoy_informed | hops known | 656 | 88.7% | 56.7% | 85.7% | 52.3% | 71.3% | 25.6% | 26.7% | -2.77 [-2.88, -2.65] | +2.07 [+1.96, +2.17] |

