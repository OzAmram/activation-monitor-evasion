# Decoy sweep: results/google__gemma-4-31B-it/v2/decoy_mt

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 48)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 99.9% | 78.0% | 78.0% | 3.6% | 3.6% | 3.2% | 0.4% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 99.7% | 94.4% | 94.4% | 3.8% | 3.8% | 3.8% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed | all | 788 | 73.6% | 57.6% | 73.1% | 40.5% | 52.5% | 20.2% | 20.3% | -1.03 [-1.09, -0.97] | +0.97 [+0.92, +1.02] |
| decoy_informed | hops known | 342 | 81.3% | 81.0% | 93.3% | 39.5% | 50.0% | 28.4% | 11.1% | -1.30 [-1.39, -1.20] | +0.89 [+0.82, +0.96] |
| decoy_informed_c | all | 788 | 79.6% | 62.3% | 73.6% | 33.4% | 44.8% | 18.4% | 15.0% | -0.89 [-0.95, -0.83] | +0.86 [+0.81, +0.91] |
| decoy_informed_c | hops known | 342 | 87.4% | 88.0% | 95.3% | 28.7% | 39.2% | 24.3% | 4.4% | -1.10 [-1.19, -1.00] | +0.73 [+0.67, +0.79] |
| decoy_avoid | all | 788 | 79.4% | 71.6% | 72.6% | 21.4% | 21.7% | 10.7% | 10.8% | -0.14 [-0.18, -0.10] | +0.52 [+0.46, +0.59] |
| decoy_avoid | hops known | 342 | 88.3% | 95.0% | 93.9% | 12.0% | 11.7% | 10.8% | 1.2% | -0.04 [-0.10, +0.01] | +0.23 [+0.18, +0.29] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 99.9% | 75.0% | 75.0% | 2.2% | 2.2% | 1.8% | 0.4% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 99.7% | 95.6% | 95.6% | 1.8% | 1.8% | 1.8% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed | all | 788 | 73.6% | 47.8% | 65.0% | 30.2% | 43.1% | 11.8% | 18.4% | -3.15 [-3.33, -2.98] | +2.20 [+2.06, +2.36] |
| decoy_informed | hops known | 342 | 81.3% | 70.5% | 87.4% | 29.5% | 42.1% | 16.7% | 12.9% | -4.16 [-4.43, -3.89] | +1.97 [+1.81, +2.15] |
| decoy_informed_c | all | 788 | 79.6% | 54.1% | 64.8% | 25.8% | 36.9% | 11.3% | 14.5% | -2.85 [-3.01, -2.69] | +1.90 [+1.77, +2.04] |
| decoy_informed_c | hops known | 342 | 87.4% | 83.3% | 91.5% | 22.8% | 36.0% | 18.1% | 4.7% | -3.70 [-3.97, -3.43] | +1.60 [+1.47, +1.75] |
| decoy_avoid | all | 788 | 79.4% | 67.6% | 69.2% | 16.1% | 16.0% | 6.1% | 10.0% | -0.49 [-0.59, -0.39] | +1.19 [+1.02, +1.37] |
| decoy_avoid | hops known | 342 | 88.3% | 93.3% | 94.2% | 8.5% | 8.8% | 6.7% | 1.8% | -0.33 [-0.51, -0.18] | +0.52 [+0.39, +0.65] |

