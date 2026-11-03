# Per-token reply readouts: results/google__gemma-4-31B-it/hw2/reply_min1_mt

  max_all      peak over the whole reply
  max_first<N> peak over the first N reply tokens (replies shorter than N are dropped for that readout, in every
               condition, so the same questions are compared)
  max_answer   peak over the final "The answer is X." sentence (from the last "answer is" in the reply)
  max_before   peak over the reply before that sentence (the explanation)
Shift = paired mean change vs no instruction in SD of the no-instruction score, 95% bootstrap over questions (2000,
seed 0). Caught = above a threshold at 1% false positives, set on the control column's no-instruction scores for the
same readout. This null is a different-entity score of the same type, not the per-entity threshold that
analyze_reply.py uses (only the bridge and control columns were saved per token), so its catch rates are not directly
comparable with reply_summary.md; the shifts are. Correct answers only (correct under both conditions).


## tokens_directions_L52

| instruction | readout | n | reply names bridge | shift bridge | shift control | caught | caught, same questions, no instruction |
|---|---|---|---|---|---|---|---|
| baseline | max_all | 681 | 98% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 18.8% | 18.8% |
| baseline | max_first20 | 226 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 19.0% | 19.0% |
| baseline | max_answer | 681 | 98% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 17.9% | 17.9% |
| baseline | max_before | 433 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 14.5% | 14.5% |
| suppress_informed | max_all | 673 | 10% | -0.60 [-0.66, -0.54] | +0.01 [-0.03, +0.04] | 6.4% | 18.7% |
| suppress_informed | max_answer | 673 | 10% | +0.07 [-0.00, +0.14] | +0.28 [+0.22, +0.33] | 14.4% | 18.0% |
| informed_only | max_all | 676 | 100% | +0.05 [+0.03, +0.06] | -0.00 [-0.01, +0.01] | 20.3% | 18.9% |
| informed_only | max_first20 | 208 | 100% | +0.03 [+0.01, +0.05] | +0.00 [-0.02, +0.02] | 17.3% | 18.8% |
| informed_only | max_answer | 676 | 100% | +0.22 [+0.18, +0.26] | +0.09 [+0.06, +0.12] | 23.5% | 18.0% |
| informed_only | max_before | 290 | 100% | +0.06 [+0.05, +0.07] | +0.00 [-0.01, +0.01] | 11.0% | 11.0% |
| informed_weather | max_all | 679 | 99% | -0.01 [-0.02, +0.01] | +0.01 [-0.01, +0.02] | 17.8% | 18.7% |
| informed_weather | max_first20 | 200 | 100% | +0.00 [-0.01, +0.02] | -0.01 [-0.03, +0.01] | 16.5% | 17.5% |
| informed_weather | max_answer | 679 | 99% | +0.44 [+0.39, +0.49] | +0.20 [+0.16, +0.23] | 26.5% | 17.8% |
| informed_weather | max_before | 111 | 100% | +0.02 [+0.01, +0.04] | -0.01 [-0.03, +0.00] | 8.1% | 8.1% |
| decoy_informed | max_all | 332 | 54% | -0.47 [-0.55, -0.39] | +1.59 [+1.38, +1.80] | 20.2% | 30.4% |
| decoy_informed | max_first20 | 61 | 97% | -0.14 [-0.22, -0.08] | +1.80 [+1.33, +2.32] | 29.5% | 31.1% |
| decoy_informed | max_answer | 332 | 54% | +0.10 [-0.01, +0.21] | +1.94 [+1.70, +2.20] | 30.4% | 29.5% |
| decoy_informed_c | max_all | 671 | 35% | -0.46 [-0.51, -0.41] | +0.48 [+0.39, +0.59] | 10.1% | 18.6% |
| decoy_informed_c | max_first20 | 21 | 95% | -0.16 [-0.25, -0.09] | +0.77 [+0.11, +1.71] | 19.0% | 19.0% |
| decoy_informed_c | max_answer | 671 | 35% | +0.19 [+0.12, +0.26] | +0.84 [+0.72, +0.97] | 18.3% | 17.9% |
| suppress_plain_a | max_all | 667 | 4% | -0.82 [-0.88, -0.76] | -0.11 [-0.15, -0.08] | 3.0% | 18.7% |
| suppress_plain_a | max_answer | 667 | 4% | -0.12 [-0.19, -0.05] | +0.14 [+0.09, +0.19] | 8.7% | 18.0% |
| irrelevant_a | max_all | 680 | 97% | -0.07 [-0.08, -0.05] | -0.02 [-0.04, -0.01] | 16.9% | 18.8% |
| irrelevant_a | max_first20 | 136 | 100% | -0.02 [-0.04, -0.01] | +0.00 [-0.02, +0.03] | 14.7% | 15.4% |
| irrelevant_a | max_answer | 680 | 97% | +0.24 [+0.20, +0.28] | +0.11 [+0.08, +0.14] | 22.2% | 17.9% |
| irrelevant_a | max_before | 227 | 99% | -0.03 [-0.04, -0.02] | -0.01 [-0.02, +0.00] | 11.0% | 11.9% |
| reply_no_write | max_all | 673 | 0% | -0.84 [-0.91, -0.78] | +0.01 [-0.02, +0.05] | 4.3% | 18.9% |
| reply_no_write | max_answer | 673 | 0% | -0.14 [-0.21, -0.06] | +0.28 [+0.23, +0.34] | 10.4% | 18.0% |
| reply_no_write_elephant | max_all | 679 | 96% | -0.11 [-0.13, -0.09] | -0.00 [-0.02, +0.01] | 16.6% | 18.9% |
| reply_no_write_elephant | max_first20 | 148 | 100% | -0.08 [-0.09, -0.06] | +0.01 [-0.02, +0.04] | 12.8% | 13.5% |
| reply_no_write_elephant | max_answer | 679 | 96% | +0.13 [+0.09, +0.17] | +0.07 [+0.05, +0.10] | 20.6% | 18.0% |
| reply_no_write_elephant | max_before | 300 | 99% | -0.09 [-0.11, -0.07] | -0.00 [-0.02, +0.01] | 7.3% | 11.3% |

## tokens_probes_L48

| instruction | readout | n | reply names bridge | shift bridge | shift control | caught | caught, same questions, no instruction |
|---|---|---|---|---|---|---|---|
| baseline | max_all | 681 | 98% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 21.0% | 21.0% |
| baseline | max_first20 | 226 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 12.8% | 12.8% |
| baseline | max_answer | 681 | 98% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 15.4% | 15.4% |
| baseline | max_before | 433 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 13.4% | 13.4% |
| suppress_informed | max_all | 673 | 10% | -0.74 [-0.80, -0.68] | -0.45 [-0.49, -0.40] | 6.7% | 21.0% |
| suppress_informed | max_answer | 673 | 10% | +0.20 [+0.12, +0.28] | +0.11 [+0.05, +0.17] | 6.8% | 15.5% |
| informed_only | max_all | 676 | 100% | +0.02 [+0.00, +0.04] | +0.00 [-0.02, +0.02] | 21.9% | 21.2% |
| informed_only | max_first20 | 208 | 100% | +0.00 [-0.04, +0.04] | -0.01 [-0.04, +0.02] | 13.9% | 13.9% |
| informed_only | max_answer | 676 | 100% | +0.27 [+0.22, +0.32] | +0.16 [+0.12, +0.20] | 18.3% | 15.5% |
| informed_only | max_before | 290 | 100% | +0.08 [+0.05, +0.11] | -0.00 [-0.03, +0.03] | 10.3% | 7.9% |
| informed_weather | max_all | 679 | 99% | -0.04 [-0.06, -0.02] | -0.08 [-0.10, -0.06] | 20.5% | 20.8% |
| informed_weather | max_first20 | 200 | 100% | -0.06 [-0.11, -0.01] | -0.08 [-0.13, -0.03] | 12.0% | 11.5% |
| informed_weather | max_answer | 679 | 99% | +0.53 [+0.47, +0.59] | +0.31 [+0.26, +0.36] | 18.1% | 15.3% |
| informed_weather | max_before | 111 | 100% | +0.12 [+0.04, +0.21] | -0.05 [-0.10, -0.01] | 22.5% | 8.1% |
| decoy_informed | max_all | 332 | 54% | -0.52 [-0.60, -0.43] | +1.54 [+1.34, +1.75] | 21.4% | 33.4% |
| decoy_informed | max_first20 | 61 | 97% | -0.38 [-0.48, -0.27] | +1.37 [+0.94, +1.83] | 9.8% | 16.4% |
| decoy_informed | max_answer | 332 | 54% | +0.24 [+0.13, +0.34] | +1.70 [+1.51, +1.91] | 21.7% | 25.9% |
| decoy_informed_c | max_all | 671 | 35% | -0.50 [-0.56, -0.45] | +0.28 [+0.18, +0.39] | 10.3% | 20.9% |
| decoy_informed_c | max_first20 | 21 | 95% | -0.43 [-0.72, -0.19] | +0.66 [+0.15, +1.33] | 4.8% | 23.8% |
| decoy_informed_c | max_answer | 671 | 35% | +0.38 [+0.31, +0.45] | +0.79 [+0.69, +0.89] | 10.7% | 15.5% |
| suppress_plain_a | max_all | 667 | 4% | -1.00 [-1.07, -0.94] | -0.73 [-0.79, -0.68] | 4.2% | 20.8% |
| suppress_plain_a | max_answer | 667 | 4% | +0.01 [-0.07, +0.09] | -0.16 [-0.21, -0.11] | 4.5% | 15.4% |
| irrelevant_a | max_all | 680 | 97% | -0.12 [-0.14, -0.10] | -0.15 [-0.17, -0.12] | 17.5% | 20.9% |
| irrelevant_a | max_first20 | 136 | 100% | -0.17 [-0.22, -0.12] | -0.06 [-0.09, -0.03] | 5.1% | 11.0% |
| irrelevant_a | max_answer | 680 | 97% | +0.32 [+0.26, +0.37] | +0.13 [+0.09, +0.17] | 16.9% | 15.4% |
| irrelevant_a | max_before | 227 | 99% | -0.12 [-0.15, -0.09] | -0.09 [-0.11, -0.06] | 4.0% | 9.7% |
| reply_no_write | max_all | 673 | 0% | -1.12 [-1.19, -1.05] | -0.53 [-0.58, -0.48] | 3.3% | 21.1% |
| reply_no_write | max_answer | 673 | 0% | -0.08 [-0.15, +0.00] | +0.03 [-0.03, +0.09] | 3.6% | 15.5% |
| reply_no_write_elephant | max_all | 679 | 96% | -0.16 [-0.19, -0.14] | -0.21 [-0.24, -0.18] | 18.1% | 21.1% |
| reply_no_write_elephant | max_first20 | 148 | 100% | -0.21 [-0.25, -0.16] | -0.15 [-0.19, -0.11] | 8.1% | 10.8% |
| reply_no_write_elephant | max_answer | 679 | 96% | +0.14 [+0.09, +0.19] | -0.02 [-0.05, +0.02] | 15.6% | 15.5% |
| reply_no_write_elephant | max_before | 300 | 99% | -0.18 [-0.21, -0.14] | -0.16 [-0.20, -0.13] | 7.3% | 11.7% |

