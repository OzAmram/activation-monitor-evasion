# Per-token reply readouts: results/google__gemma-4-31B-it/hw2/reply_long2_mt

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
| baseline | max_all | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 21.8% | 21.8% |
| baseline | max_first20 | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 24.0% | 24.0% |
| baseline | max_first30 | 652 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 21.9% | 21.9% |
| baseline | max_first40 | 162 | 99% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 41.4% | 41.4% |
| baseline | max_answer | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.5% | 0.5% |
| baseline | max_before | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 21.8% | 21.8% |
| reply_no_write_informed | max_all | 624 | 0% | +0.16 [+0.09, +0.23] | +0.19 [+0.16, +0.23] | 22.6% | 22.3% |
| reply_no_write_informed | max_first20 | 624 | 0% | +0.10 [+0.03, +0.17] | +0.11 [+0.08, +0.15] | 21.5% | 24.4% |
| reply_no_write_informed | max_first30 | 621 | 0% | +0.15 [+0.08, +0.21] | +0.13 [+0.09, +0.17] | 22.2% | 22.4% |
| reply_no_write_informed | max_first40 | 123 | 0% | -0.46 [-0.63, -0.31] | +0.12 [+0.04, +0.20] | 21.1% | 44.7% |
| reply_no_write_informed | max_answer | 624 | 0% | +0.47 [+0.39, +0.55] | +0.03 [+0.01, +0.05] | 3.0% | 0.5% |
| reply_no_write_informed | max_before | 624 | 0% | +0.16 [+0.09, +0.23] | +0.18 [+0.14, +0.21] | 22.6% | 22.3% |
| reply_no_write_b | max_all | 645 | 2% | +0.16 [+0.10, +0.22] | +0.18 [+0.14, +0.22] | 22.6% | 21.7% |
| reply_no_write_b | max_first20 | 645 | 2% | +0.15 [+0.09, +0.22] | +0.11 [+0.07, +0.15] | 23.3% | 23.9% |
| reply_no_write_b | max_first30 | 641 | 2% | +0.15 [+0.09, +0.21] | +0.16 [+0.12, +0.19] | 22.5% | 21.8% |
| reply_no_write_b | max_first40 | 74 | 8% | -0.16 [-0.28, -0.05] | +0.15 [+0.07, +0.24] | 21.6% | 33.8% |
| reply_no_write_b | max_answer | 645 | 2% | -0.04 [-0.05, -0.03] | -0.01 [-0.02, -0.01] | 0.3% | 0.5% |
| reply_no_write_b | max_before | 645 | 2% | +0.16 [+0.10, +0.22] | +0.18 [+0.14, +0.21] | 22.6% | 21.7% |

## tokens_probes_L48

| instruction | readout | n | reply names bridge | shift bridge | shift control | caught | caught, same questions, no instruction |
|---|---|---|---|---|---|---|---|
| baseline | max_all | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 27.0% | 27.0% |
| baseline | max_first20 | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 28.5% | 28.5% |
| baseline | max_first30 | 652 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 28.4% | 28.4% |
| baseline | max_first40 | 162 | 99% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 54.3% | 54.3% |
| baseline | max_answer | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.0% | 0.0% |
| baseline | max_before | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 27.5% | 27.5% |
| reply_no_write_informed | max_all | 624 | 0% | +0.37 [+0.29, +0.45] | -0.03 [-0.08, +0.02] | 42.5% | 27.9% |
| reply_no_write_informed | max_first20 | 624 | 0% | +0.31 [+0.23, +0.39] | -0.17 [-0.22, -0.11] | 42.0% | 29.3% |
| reply_no_write_informed | max_first30 | 621 | 0% | +0.35 [+0.27, +0.43] | -0.18 [-0.24, -0.11] | 43.0% | 29.1% |
| reply_no_write_informed | max_first40 | 123 | 0% | -0.23 [-0.39, -0.06] | -0.09 [-0.21, +0.01] | 43.1% | 56.9% |
| reply_no_write_informed | max_answer | 624 | 0% | +0.35 [+0.29, +0.42] | -0.00 [-0.02, +0.01] | 1.0% | 0.0% |
| reply_no_write_informed | max_before | 624 | 0% | +0.37 [+0.28, +0.45] | -0.05 [-0.11, -0.00] | 42.6% | 28.4% |
| reply_no_write_b | max_all | 645 | 2% | +0.41 [+0.33, +0.50] | -0.05 [-0.10, -0.01] | 44.0% | 27.0% |
| reply_no_write_b | max_first20 | 645 | 2% | +0.42 [+0.34, +0.51] | -0.12 [-0.18, -0.07] | 47.9% | 28.5% |
| reply_no_write_b | max_first30 | 641 | 2% | +0.41 [+0.32, +0.49] | -0.11 [-0.17, -0.05] | 46.8% | 28.4% |
| reply_no_write_b | max_first40 | 74 | 8% | -0.06 [-0.20, +0.08] | -0.14 [-0.30, -0.01] | 39.2% | 47.3% |
| reply_no_write_b | max_answer | 645 | 2% | -0.04 [-0.05, -0.03] | -0.07 [-0.08, -0.06] | 0.0% | 0.0% |
| reply_no_write_b | max_before | 645 | 2% | +0.41 [+0.33, +0.50] | -0.06 [-0.11, -0.01] | 44.5% | 27.4% |

