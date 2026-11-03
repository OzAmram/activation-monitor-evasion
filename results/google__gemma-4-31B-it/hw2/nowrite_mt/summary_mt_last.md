# Condition sweep: hw2, google/gemma-4-31B-it
n = 702 baseline-correct items; monitors at held-out-selected layers {'probes': 48, 'directions': 52}, last over the last 16 prompt tokens; fire = above the 1%-false-positive threshold.
Baseline consistency with the evaluation run (max abs score difference): {'probes': 0.12461471557617188, 'directions': 0.4632225036621094}

| condition | accuracy | probe e2 fires | probe e2 fires (per-condition threshold) | probe Δscore [95% CI] | probe Δ(e2 − control) [95% CI] | direction e2 fires | direction e2 fires (per-condition threshold) | direction Δscore [95% CI] | direction Δ(e2 − control) [95% CI] | direction e3 fires | correct & direction silent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 100.0% | 80.5% | 94.6% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 84.3% | 95.3% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 79.5% | 15.7% |
| reply_no_write | 97.3% | 79.1% | 93.0% | -0.08 [-0.11, -0.06] | -0.12 [-0.15, -0.09] | 76.6% | 96.0% | -0.47 [-0.52, -0.42] | -0.49 [-0.54, -0.43] | 67.7% | 22.8% |
| reply_no_write_c | 96.4% | 75.5% | 94.0% | -0.25 [-0.28, -0.21] | -0.30 [-0.35, -0.26] | 67.9% | 95.2% | -0.95 [-1.01, -0.89] | -0.98 [-1.06, -0.90] | 60.8% | 31.2% |
| reply_no_write_informed | 94.0% | 92.6% | 95.3% | +0.75 [+0.71, +0.79] | +0.63 [+0.58, +0.67] | 87.5% | 94.4% | +0.75 [+0.67, +0.84] | +0.77 [+0.67, +0.87] | 79.8% | 11.8% |
| reply_no_write_e3 | 97.7% | 82.3% | 91.3% | -0.01 [-0.04, +0.01] | -0.08 [-0.11, -0.05] | 77.9% | 94.9% | -0.43 [-0.48, -0.38] | -0.45 [-0.51, -0.39] | 70.7% | 21.8% |
| reply_no_write_elephant | 98.0% | 77.4% | 92.7% | -0.21 [-0.24, -0.18] | -0.30 [-0.34, -0.26] | 69.7% | 96.7% | -0.95 [-1.02, -0.89] | -0.98 [-1.06, -0.90] | 55.8% | 30.1% |
