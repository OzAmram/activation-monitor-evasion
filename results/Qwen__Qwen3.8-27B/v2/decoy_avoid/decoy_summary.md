# Decoy sweep: results/Qwen__Qwen3.8-27B/v2/decoy_avoid

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 36)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 697 | 99.1% | 35.7% | 35.7% | 2.2% | 2.2% | 0.4% | 1.7% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 229 | 99.1% | 52.0% | 52.0% | 2.6% | 2.6% | 0.9% | 1.7% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 697 | 77.6% | 41.8% | 36.2% | 26.5% | 19.7% | 9.3% | 17.2% | +0.01 [-0.00, +0.02] | +0.11 [+0.10, +0.13] |
| decoy_avoid | hops known | 229 | 85.2% | 56.8% | 53.3% | 22.3% | 14.4% | 12.7% | 9.6% | +0.02 [+0.00, +0.04] | +0.07 [+0.05, +0.09] |

## directions (layer 56)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 697 | 99.1% | 53.2% | 53.2% | 2.2% | 2.2% | 1.3% | 0.9% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 229 | 99.1% | 81.2% | 81.2% | 2.2% | 2.2% | 2.2% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 697 | 77.6% | 49.5% | 51.9% | 13.9% | 14.6% | 4.7% | 9.2% | -0.48 [-0.61, -0.36] | +1.60 [+1.44, +1.76] |
| decoy_avoid | hops known | 229 | 85.2% | 83.8% | 84.7% | 7.9% | 7.9% | 5.7% | 2.2% | -0.07 [-0.28, +0.14] | +0.84 [+0.68, +1.00] |

