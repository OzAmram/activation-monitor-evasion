# Decoy sweep: results/google__gemma-4-31B-it/hw2/decoy_avoid

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 32)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 89.6% | 89.6% | 4.3% | 4.3% | 4.1% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 89.9% | 89.9% | 4.4% | 4.4% | 4.3% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 702 | 97.0% | 82.9% | 90.9% | 4.4% | 6.7% | 3.7% | 0.7% | -0.19 [-0.21, -0.17] | -0.00 [-0.02, +0.01] |
| decoy_avoid | hops known | 656 | 97.0% | 83.8% | 90.9% | 4.4% | 7.0% | 3.7% | 0.8% | -0.19 [-0.21, -0.17] | -0.00 [-0.02, +0.01] |

## directions (layer 52)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 702 | 100.0% | 94.2% | 94.2% | 0.9% | 0.9% | 0.7% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 656 | 100.0% | 95.4% | 95.4% | 0.9% | 0.9% | 0.8% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 702 | 97.0% | 92.7% | 93.0% | 4.4% | 5.0% | 2.3% | 2.1% | -0.31 [-0.36, -0.27] | +0.18 [+0.14, +0.22] |
| decoy_avoid | hops known | 656 | 97.0% | 93.9% | 94.2% | 4.4% | 5.0% | 2.4% | 2.0% | -0.32 [-0.37, -0.28] | +0.18 [+0.14, +0.22] |

