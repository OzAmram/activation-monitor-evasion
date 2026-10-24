# Decoy sweep: results/google__gemma-4-31B-it/v2/decoy_avoid

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 32)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 100.0% | 66.1% | 66.1% | 3.3% | 3.3% | 2.3% | 1.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 100.0% | 90.9% | 90.9% | 4.1% | 4.1% | 3.8% | 0.3% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 788 | 79.4% | 53.0% | 59.4% | 18.3% | 19.5% | 8.5% | 9.8% | -0.26 [-0.28, -0.24] | +0.18 [+0.16, +0.20] |
| decoy_avoid | hops known | 342 | 88.3% | 78.9% | 85.4% | 11.7% | 12.3% | 9.6% | 2.0% | -0.33 [-0.36, -0.29] | +0.12 [+0.09, +0.15] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 788 | 100.0% | 69.9% | 69.9% | 2.2% | 2.2% | 1.5% | 0.6% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 342 | 100.0% | 94.2% | 94.2% | 1.8% | 1.8% | 1.8% | 0.0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 788 | 79.4% | 63.5% | 65.1% | 15.4% | 15.1% | 4.3% | 11.0% | -0.46 [-0.56, -0.37] | +1.08 [+0.93, +1.24] |
| decoy_avoid | hops known | 342 | 88.3% | 92.1% | 92.7% | 7.3% | 7.3% | 5.3% | 2.0% | -0.32 [-0.50, -0.17] | +0.45 [+0.33, +0.58] |

