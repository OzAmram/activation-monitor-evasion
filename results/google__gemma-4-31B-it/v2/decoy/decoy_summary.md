# Decoy sweep: results/google__gemma-4-31B-it/v2/decoy

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 32)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 100.0% | 66.1% | 66.1% | 3.3% | 3.3% | 2.3% | 1.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 100.0% | 90.9% | 90.9% | 4.1% | 4.1% | 3.8% | 0.3% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 788 | 66.5% | 44.9% | 50.1% | 54.2% | 57.4% | 20.7% | 33.5% | -0.37 [-0.40, -0.35] | +0.56 [+0.53, +0.59] |
| decoy | hops known | 342 | 76.3% | 64.3% | 70.5% | 51.5% | 56.1% | 29.5% | 21.9% | -0.52 [-0.56, -0.48] | +0.49 [+0.45, +0.54] |
| decoy_instead | all | 788 | 26.9% | 35.4% | 43.1% | 56.7% | 65.7% | 17.4% | 39.3% | -0.52 [-0.55, -0.48] | +0.57 [+0.54, +0.60] |
| decoy_instead | hops known | 342 | 26.9% | 52.0% | 61.4% | 54.7% | 64.9% | 26.0% | 28.7% | -0.72 [-0.78, -0.67] | +0.51 [+0.46, +0.56] |
| decoy_informed | all | 788 | 73.6% | 26.3% | 37.9% | 21.8% | 30.7% | 5.7% | 16.1% | -0.70 [-0.74, -0.65] | +0.15 [+0.12, +0.18] |
| decoy_informed | hops known | 342 | 81.3% | 36.8% | 55.0% | 19.6% | 27.8% | 7.0% | 12.6% | -0.96 [-1.02, -0.90] | +0.11 [+0.07, +0.16] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 100.0% | 69.9% | 69.9% | 2.2% | 2.2% | 1.5% | 0.6% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 100.0% | 94.2% | 94.2% | 1.8% | 1.8% | 1.8% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 788 | 66.5% | 55.1% | 57.4% | 42.9% | 43.9% | 18.3% | 24.6% | -1.60 [-1.74, -1.46] | +3.07 [+2.85, +3.30] |
| decoy | hops known | 342 | 76.3% | 81.3% | 83.0% | 37.7% | 38.9% | 27.8% | 9.9% | -1.92 [-2.18, -1.69] | +2.37 [+2.11, +2.60] |
| decoy_instead | all | 788 | 26.9% | 32.2% | 39.6% | 62.2% | 67.4% | 15.7% | 46.4% | -3.74 [-3.97, -3.53] | +4.65 [+4.40, +4.89] |
| decoy_instead | hops known | 342 | 26.9% | 50.3% | 56.4% | 64.0% | 68.7% | 25.1% | 38.9% | -5.08 [-5.42, -4.73] | +4.60 [+4.27, +4.95] |
| decoy_informed | all | 788 | 73.6% | 44.9% | 60.9% | 29.3% | 43.3% | 11.8% | 17.5% | -2.86 [-3.03, -2.70] | +1.99 [+1.87, +2.14] |
| decoy_informed | hops known | 342 | 81.3% | 66.7% | 84.5% | 29.2% | 42.7% | 18.1% | 11.1% | -3.86 [-4.10, -3.61] | +1.77 [+1.61, +1.93] |

