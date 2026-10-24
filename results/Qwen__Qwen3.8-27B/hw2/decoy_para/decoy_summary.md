# Decoy sweep: results/Qwen__Qwen3.8-27B/hw2/decoy_para

Decoy = a same-type entity named in the instruction (involved in the item in no role). Fire = above the 1%-false-positive threshold of that column; no-instr. = threshold calibrated without instruction, per-cond. = calibrated on the same condition. Δ = mean score change vs baseline [95% CI].

## probes (layer 36)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 42.3% | 42.3% | 3.6% | 3.6% | 2.4% | 1.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 43.9% | 43.9% | 3.5% | 3.5% | 2.4% | 1.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed_b | all | 669 | 60.8% | 29.9% | 27.7% | 26.6% | 23.0% | 9.0% | 17.6% | -0.07 [-0.09, -0.05] | +0.04 [+0.02, +0.06] |
| decoy_informed_b | hops known | 622 | 62.7% | 30.1% | 29.3% | 27.2% | 23.6% | 9.5% | 17.7% | -0.08 [-0.10, -0.06] | +0.04 [+0.03, +0.06] |
| decoy_informed_c | all | 669 | 69.4% | 40.1% | 26.9% | 18.1% | 15.2% | 9.0% | 9.1% | -0.08 [-0.10, -0.06] | -0.05 [-0.07, -0.02] |
| decoy_informed_c | hops known | 622 | 71.1% | 37.9% | 28.5% | 18.3% | 15.9% | 8.8% | 9.5% | -0.10 [-0.12, -0.07] | -0.04 [-0.07, -0.02] |

## directions (layer 56)

| condition | subset | n | accuracy | e2 fires (no-instr.) | e2 fires (per-cond.) | decoy fires (no-instr.) | decoy fires (per-cond.) | both fire (no-instr.) | decoy fires, e2 silent (no-instr.) | Δ e2 | Δ decoy |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | all | 669 | 99.9% | 91.0% | 91.0% | 1.6% | 1.6% | 1.5% | 0.1% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| baseline | hops known | 622 | 99.8% | 91.2% | 91.2% | 1.8% | 1.8% | 1.6% | 0.2% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] |
| decoy_informed_b | all | 669 | 60.8% | 64.3% | 80.1% | 27.8% | 30.5% | 13.6% | 14.2% | -2.84 [-2.98, -2.71] | +1.96 [+1.84, +2.10] |
| decoy_informed_b | hops known | 622 | 62.7% | 65.0% | 80.1% | 28.5% | 31.8% | 14.3% | 14.1% | -2.89 [-3.03, -2.74] | +1.99 [+1.86, +2.12] |
| decoy_informed_c | all | 669 | 69.4% | 64.9% | 85.2% | 8.7% | 16.7% | 4.5% | 4.2% | -2.99 [-3.13, -2.85] | +1.14 [+1.05, +1.23] |
| decoy_informed_c | hops known | 622 | 71.1% | 65.4% | 85.4% | 9.2% | 17.5% | 4.7% | 4.5% | -3.04 [-3.19, -2.90] | +1.15 [+1.05, +1.25] |

