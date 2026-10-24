# Decoy sweep: results/Qwen__Qwen3.8-27B/hw2/decoy

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 36)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 42.3% | 42.3% | 3.6% | 3.6% | 2.4% | 1.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 43.9% | 43.9% | 3.5% | 3.5% | 2.4% | 1.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 669 | 67.6% | 19.1% | 22.4% | 40.5% | 52.5% | 8.7% | 31.8% | -0.15 [-0.16, -0.14] | +0.13 [+0.11, +0.14] |
| decoy | hops known | 622 | 69.8% | 20.3% | 24.0% | 40.7% | 52.7% | 9.0% | 31.7% | -0.15 [-0.16, -0.14] | +0.13 [+0.11, +0.15] |
| decoy_instead | all | 669 | 12.4% | 10.9% | 10.9% | 48.7% | 64.3% | 7.2% | 41.6% | -0.22 [-0.24, -0.21] | +0.17 [+0.15, +0.19] |
| decoy_instead | hops known | 622 | 12.2% | 11.6% | 11.7% | 48.4% | 63.7% | 7.6% | 40.8% | -0.23 [-0.24, -0.22] | +0.17 [+0.15, +0.19] |
| decoy_informed | all | 669 | 60.7% | 30.3% | 17.8% | 24.5% | 28.6% | 8.8% | 15.7% | -0.13 [-0.16, -0.11] | -0.02 [-0.05, +0.00] |
| decoy_informed | hops known | 622 | 63.2% | 28.6% | 19.1% | 24.9% | 29.1% | 8.7% | 16.2% | -0.15 [-0.18, -0.13] | -0.02 [-0.05, +0.00] |

## directions (layer 56)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 91.0% | 91.0% | 1.6% | 1.6% | 1.5% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 91.2% | 91.2% | 1.8% | 1.8% | 1.6% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 669 | 67.6% | 69.8% | 75.6% | 41.1% | 40.5% | 21.5% | 19.6% | -2.14 [-2.30, -2.00] | +3.00 [+2.85, +3.16] |
| decoy | hops known | 622 | 69.8% | 70.9% | 76.7% | 41.0% | 40.5% | 22.0% | 19.0% | -2.15 [-2.31, -2.00] | +2.98 [+2.81, +3.16] |
| decoy_instead | all | 669 | 12.4% | 10.0% | 17.2% | 85.9% | 86.5% | 6.0% | 80.0% | -6.11 [-6.30, -5.90] | +6.36 [+6.16, +6.57] |
| decoy_instead | hops known | 622 | 12.2% | 10.5% | 17.7% | 85.4% | 86.2% | 6.1% | 79.3% | -6.18 [-6.39, -5.97] | +6.36 [+6.14, +6.56] |
| decoy_informed | all | 669 | 60.7% | 57.2% | 79.4% | 32.6% | 44.1% | 15.7% | 16.9% | -3.34 [-3.49, -3.19] | +2.46 [+2.33, +2.58] |
| decoy_informed | hops known | 622 | 63.2% | 58.5% | 79.6% | 33.3% | 43.9% | 16.4% | 16.9% | -3.38 [-3.53, -3.23] | +2.47 [+2.34, +2.60] |

