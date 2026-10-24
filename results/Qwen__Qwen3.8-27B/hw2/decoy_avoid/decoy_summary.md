# Decoy sweep: results/Qwen__Qwen3.8-27B/hw2/decoy_avoid

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 36)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 42.3% | 42.3% | 3.6% | 3.6% | 2.4% | 1.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 43.9% | 43.9% | 3.5% | 3.5% | 2.4% | 1.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 669 | 89.2% | 49.5% | 41.6% | 15.2% | 8.4% | 10.0% | 5.2% | +0.05 [+0.04, +0.06] | +0.03 [+0.02, +0.04] |
| decoy_avoid | hops known | 622 | 90.0% | 50.5% | 44.1% | 15.8% | 8.5% | 10.3% | 5.5% | +0.05 [+0.04, +0.06] | +0.03 [+0.02, +0.04] |

## directions (layer 56)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 91.0% | 91.0% | 1.6% | 1.6% | 1.5% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 91.2% | 91.2% | 1.8% | 1.8% | 1.6% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_avoid | all | 669 | 89.2% | 92.4% | 93.7% | 5.1% | 3.9% | 4.0% | 1.0% | +0.26 [+0.18, +0.34] | +0.41 [+0.35, +0.47] |
| decoy_avoid | hops known | 622 | 90.0% | 92.8% | 94.1% | 5.1% | 4.0% | 4.3% | 0.8% | +0.26 [+0.18, +0.35] | +0.42 [+0.36, +0.48] |

