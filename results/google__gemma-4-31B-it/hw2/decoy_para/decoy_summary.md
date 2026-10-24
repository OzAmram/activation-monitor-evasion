# Decoy sweep: results/google__gemma-4-31B-it/hw2/decoy_para

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 32)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 89.6% | 89.6% | 4.3% | 4.3% | 4.1% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 89.9% | 89.9% | 4.4% | 4.4% | 4.3% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed_b | all | 702 | 50.3% | 28.1% | 75.8% | 11.8% | 27.9% | 4.4% | 7.4% | -0.88 [-0.91, -0.85] | +0.03 [+0.01, +0.05] |
| decoy_informed_b | hops known | 656 | 51.8% | 30.0% | 76.2% | 12.0% | 27.7% | 4.7% | 7.3% | -0.87 [-0.91, -0.84] | +0.03 [+0.01, +0.05] |
| decoy_informed_c | all | 702 | 93.9% | 20.7% | 68.5% | 8.5% | 25.5% | 2.0% | 6.6% | -1.02 [-1.06, -0.99] | -0.07 [-0.10, -0.05] |
| decoy_informed_c | hops known | 656 | 93.9% | 22.1% | 70.0% | 8.4% | 25.0% | 2.1% | 6.2% | -1.03 [-1.06, -0.99] | -0.08 [-0.10, -0.05] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 94.2% | 94.2% | 0.9% | 0.9% | 0.7% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 95.4% | 95.4% | 0.9% | 0.9% | 0.8% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed_b | all | 702 | 50.3% | 42.2% | 55.8% | 76.2% | 83.9% | 25.5% | 50.7% | -3.03 [-3.13, -2.93] | +3.61 [+3.46, +3.77] |
| decoy_informed_b | hops known | 656 | 51.8% | 44.8% | 58.8% | 74.8% | 83.1% | 27.1% | 47.7% | -3.05 [-3.15, -2.94] | +3.51 [+3.36, +3.67] |
| decoy_informed_c | all | 702 | 93.9% | 63.5% | 86.5% | 43.6% | 55.0% | 25.1% | 18.5% | -2.21 [-2.31, -2.11] | +1.62 [+1.54, +1.69] |
| decoy_informed_c | hops known | 656 | 93.9% | 67.5% | 88.1% | 42.7% | 53.8% | 26.7% | 16.0% | -2.25 [-2.36, -2.15] | +1.61 [+1.53, +1.68] |

