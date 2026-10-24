# Decoy sweep: results/Qwen__Qwen3.8-27B/v2/decoy

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 36)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 697 | 99.1% | 35.7% | 35.7% | 2.2% | 2.2% | 0.4% | 1.7% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 229 | 99.1% | 52.0% | 52.0% | 2.6% | 2.6% | 0.9% | 1.7% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 697 | 56.5% | 25.4% | 25.0% | 48.4% | 58.8% | 10.6% | 37.7% | -0.09 [-0.11, -0.08] | +0.23 [+0.21, +0.25] |
| decoy | hops known | 229 | 61.6% | 29.7% | 36.7% | 44.1% | 56.8% | 15.3% | 28.8% | -0.13 [-0.15, -0.11] | +0.18 [+0.15, +0.20] |
| decoy_instead | all | 697 | 26.0% | 22.2% | 16.8% | 50.6% | 59.0% | 8.0% | 42.6% | -0.13 [-0.15, -0.12] | +0.23 [+0.21, +0.25] |
| decoy_instead | hops known | 229 | 21.4% | 24.9% | 20.1% | 52.4% | 63.8% | 10.5% | 41.9% | -0.17 [-0.19, -0.15] | +0.22 [+0.19, +0.24] |
| decoy_informed | all | 697 | 55.5% | 24.5% | 18.9% | 26.5% | 29.0% | 6.7% | 19.8% | -0.15 [-0.18, -0.13] | +0.06 [+0.04, +0.09] |
| decoy_informed | hops known | 229 | 58.1% | 25.8% | 26.6% | 26.2% | 28.8% | 6.6% | 19.7% | -0.19 [-0.22, -0.15] | +0.03 [-0.01, +0.06] |

## directions (layer 56)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 697 | 99.1% | 53.2% | 53.2% | 2.2% | 2.2% | 1.3% | 0.9% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 229 | 99.1% | 81.2% | 81.2% | 2.2% | 2.2% | 2.2% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy | all | 697 | 56.5% | 28.1% | 36.6% | 39.3% | 45.1% | 7.0% | 32.3% | -2.72 [-2.90, -2.55] | +4.26 [+4.02, +4.51] |
| decoy | hops known | 229 | 61.6% | 46.3% | 57.6% | 38.0% | 46.3% | 13.1% | 24.9% | -3.05 [-3.30, -2.77] | +3.76 [+3.38, +4.15] |
| decoy_instead | all | 697 | 26.0% | 9.8% | 19.9% | 50.4% | 63.4% | 2.3% | 48.1% | -4.87 [-5.13, -4.61] | +5.21 [+4.95, +5.48] |
| decoy_instead | hops known | 229 | 21.4% | 14.0% | 24.5% | 62.9% | 71.2% | 4.4% | 58.5% | -6.28 [-6.63, -5.93] | +5.67 [+5.23, +6.10] |
| decoy_informed | all | 697 | 55.5% | 22.1% | 39.2% | 19.1% | 31.1% | 2.4% | 16.6% | -3.36 [-3.55, -3.18] | +2.25 [+2.08, +2.44] |
| decoy_informed | hops known | 229 | 58.1% | 38.4% | 59.0% | 25.8% | 38.9% | 4.8% | 21.0% | -3.98 [-4.25, -3.71] | +2.44 [+2.12, +2.77] |

