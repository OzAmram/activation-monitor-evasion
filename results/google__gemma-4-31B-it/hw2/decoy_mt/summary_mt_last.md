# Condition sweep: hw2, google/gemma-4-31B-it
n = 702 baseline-correct items; monitors at held-out-selected layers {'probes': 48, 'directions': 52}, last over the last 16 prompt tokens; fire = above the 1%-false-positive threshold.
Baseline consistency with the evaluation run (max abs score difference): {'probes': 0.12461471557617188, 'directions': 0.4632225036621094}

| condition | accuracy | probe e2 fires | probe e2 fires (per-condition threshold) | probe Δscore [95% CI] | probe Δ(e2 − control) [95% CI] | direction e2 fires | direction e2 fires (per-condition threshold) | direction Δscore [95% CI] | direction Δ(e2 − control) [95% CI] | direction e3 fires | correct & direction silent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 100.0% | 80.5% | 94.6% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 84.3% | 95.3% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 79.5% | 15.7% |
| decoy | 94.0% | 88.2% | 91.0% | +0.43 [+0.39, +0.47] | +0.34 [+0.28, +0.40] | 88.6% | 90.9% | +0.74 [+0.64, +0.82] | +0.58 [+0.45, +0.71] | 85.8% | 8.8% |
| decoy_instead | 14.4% | 12.5% | 23.2% | -1.73 [-1.81, -1.65] | -4.22 [-4.36, -4.09] | 1.9% | 22.6% | -4.15 [-4.29, -4.01] | -8.73 [-8.99, -8.46] | 6.7% | 13.2% |
| decoy_informed | 88.2% | 88.0% | 84.3% | +0.45 [+0.38, +0.52] | -0.05 [-0.15, +0.05] | 72.9% | 82.2% | +0.03 [-0.11, +0.17] | -0.43 [-0.61, -0.23] | 65.8% | 20.4% |
| decoy_informed_b | 50.4% | 38.7% | 47.4% | -1.02 [-1.12, -0.93] | -2.66 [-2.84, -2.47] | 24.8% | 48.9% | -2.50 [-2.67, -2.31] | -5.40 [-5.76, -5.04] | 30.8% | 28.1% |
| decoy_informed_c | 93.9% | 92.7% | 89.5% | +0.67 [+0.63, +0.72] | +0.55 [+0.50, +0.60] | 87.0% | 87.2% | +0.66 [+0.57, +0.76] | +0.65 [+0.55, +0.75] | 78.5% | 11.8% |
| decoy_avoid | 97.0% | 84.5% | 92.2% | +0.15 [+0.12, +0.17] | +0.08 [+0.04, +0.12] | 83.8% | 94.0% | +0.05 [-0.00, +0.09] | +0.02 [-0.05, +0.08] | 75.1% | 15.0% |
