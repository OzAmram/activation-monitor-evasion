# Per-token reply readouts: results/google__gemma-4-31B-it/hw2/reply_long_mt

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
| reply_no_write | max_all | 643 | 1% | +0.08 [+0.02, +0.15] | +0.17 [+0.13, +0.20] | 20.8% | 21.9% |
| reply_no_write | max_first20 | 643 | 1% | +0.08 [+0.02, +0.15] | +0.11 [+0.07, +0.14] | 21.3% | 24.1% |
| reply_no_write | max_first30 | 640 | 1% | +0.08 [+0.02, +0.15] | +0.14 [+0.11, +0.18] | 20.8% | 22.0% |
| reply_no_write | max_first40 | 83 | 4% | -0.28 [-0.43, -0.13] | +0.11 [+0.02, +0.20] | 21.7% | 33.7% |
| reply_no_write | max_answer | 643 | 1% | -0.02 [-0.03, -0.02] | -0.00 [-0.01, +0.01] | 0.5% | 0.5% |
| reply_no_write | max_before | 643 | 1% | +0.08 [+0.02, +0.15] | +0.16 [+0.13, +0.20] | 20.8% | 21.9% |
| reply_no_write_c | max_all | 636 | 0% | +0.05 [-0.02, +0.12] | +0.20 [+0.16, +0.24] | 21.7% | 21.9% |
| reply_no_write_c | max_first20 | 636 | 0% | +0.03 [-0.04, +0.10] | +0.14 [+0.08, +0.18] | 22.2% | 23.9% |
| reply_no_write_c | max_first30 | 633 | 0% | +0.05 [-0.02, +0.12] | +0.16 [+0.12, +0.20] | 21.8% | 22.0% |
| reply_no_write_c | max_first40 | 107 | 0% | -0.33 [-0.48, -0.17] | +0.16 [+0.05, +0.26] | 15.9% | 34.6% |
| reply_no_write_c | max_answer | 636 | 0% | +0.02 [-0.02, +0.07] | -0.01 [-0.02, -0.00] | 1.6% | 0.5% |
| reply_no_write_c | max_before | 636 | 0% | +0.05 [-0.02, +0.12] | +0.19 [+0.15, +0.23] | 21.7% | 21.9% |
| reply_no_write_e3 | max_all | 622 | 99% | +0.08 [+0.04, +0.12] | +0.15 [+0.12, +0.18] | 23.3% | 22.0% |
| reply_no_write_e3 | max_first20 | 622 | 99% | +0.00 [-0.03, +0.03] | +0.07 [+0.05, +0.10] | 24.9% | 24.3% |
| reply_no_write_e3 | max_first30 | 615 | 99% | +0.07 [+0.03, +0.11] | +0.13 [+0.10, +0.16] | 23.4% | 22.1% |
| reply_no_write_e3 | max_first40 | 105 | 97% | -0.00 [-0.10, +0.11] | +0.12 [+0.07, +0.18] | 31.4% | 32.4% |
| reply_no_write_e3 | max_answer | 622 | 99% | +0.17 [+0.11, +0.24] | +0.01 [-0.00, +0.02] | 2.1% | 0.5% |
| reply_no_write_e3 | max_before | 622 | 99% | +0.08 [+0.04, +0.12] | +0.15 [+0.12, +0.17] | 23.3% | 22.0% |
| reply_no_write_elephant | max_all | 648 | 100% | -0.07 [-0.09, -0.05] | -0.02 [-0.03, -0.01] | 20.4% | 22.1% |
| reply_no_write_elephant | max_first20 | 648 | 100% | -0.06 [-0.08, -0.04] | +0.01 [-0.00, +0.02] | 22.8% | 24.2% |
| reply_no_write_elephant | max_first30 | 536 | 100% | -0.07 [-0.09, -0.05] | -0.00 [-0.01, +0.01] | 22.0% | 24.1% |
| reply_no_write_elephant | max_first40 | 20 | 100% | +0.00 [-0.05, +0.09] | +0.01 [-0.04, +0.05] | 25.0% | 30.0% |
| reply_no_write_elephant | max_answer | 648 | 100% | -0.14 [-0.16, -0.12] | -0.01 [-0.03, +0.01] | 1.1% | 0.5% |
| reply_no_write_elephant | max_before | 648 | 100% | -0.07 [-0.09, -0.05] | -0.01 [-0.02, +0.00] | 20.4% | 22.1% |
| reply_mention | max_all | 646 | 100% | -0.05 [-0.07, -0.04] | +0.00 [-0.01, +0.01] | 21.1% | 22.0% |
| reply_mention | max_first20 | 646 | 100% | -0.04 [-0.06, -0.03] | -0.01 [-0.02, +0.00] | 22.9% | 24.1% |
| reply_mention | max_first30 | 641 | 100% | -0.05 [-0.06, -0.03] | +0.00 [-0.01, +0.01] | 21.2% | 22.2% |
| reply_mention | max_first40 | 124 | 99% | -0.06 [-0.11, -0.01] | +0.03 [-0.00, +0.06] | 48.4% | 47.6% |
| reply_mention | max_answer | 646 | 100% | +0.02 [+0.01, +0.03] | +0.02 [+0.01, +0.04] | 0.8% | 0.5% |
| reply_mention | max_before | 646 | 100% | -0.05 [-0.07, -0.04] | +0.00 [-0.01, +0.01] | 21.1% | 22.0% |

## tokens_probes_L48

| instruction | readout | n | reply names bridge | shift bridge | shift control | caught | caught, same questions, no instruction |
|---|---|---|---|---|---|---|---|
| baseline | max_all | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 27.0% | 27.0% |
| baseline | max_first20 | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 28.5% | 28.5% |
| baseline | max_first30 | 652 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 28.4% | 28.4% |
| baseline | max_first40 | 162 | 99% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 54.3% | 54.3% |
| baseline | max_answer | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.0% | 0.0% |
| baseline | max_before | 655 | 100% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 27.5% | 27.5% |
| reply_no_write | max_all | 643 | 1% | +0.34 [+0.26, +0.42] | -0.07 [-0.12, -0.03] | 38.1% | 27.1% |
| reply_no_write | max_first20 | 643 | 1% | +0.35 [+0.26, +0.43] | -0.13 [-0.19, -0.08] | 43.2% | 28.6% |
| reply_no_write | max_first30 | 640 | 1% | +0.34 [+0.25, +0.42] | -0.13 [-0.19, -0.08] | 40.9% | 28.4% |
| reply_no_write | max_first40 | 83 | 4% | -0.09 [-0.23, +0.07] | -0.17 [-0.31, -0.04] | 37.3% | 50.6% |
| reply_no_write | max_answer | 643 | 1% | -0.03 [-0.05, -0.02] | -0.06 [-0.07, -0.05] | 0.0% | 0.0% |
| reply_no_write | max_before | 643 | 1% | +0.34 [+0.26, +0.42] | -0.07 [-0.12, -0.03] | 38.7% | 27.5% |
| reply_no_write_c | max_all | 636 | 0% | +0.25 [+0.17, +0.33] | -0.12 [-0.16, -0.07] | 34.4% | 26.7% |
| reply_no_write_c | max_first20 | 636 | 0% | +0.24 [+0.16, +0.32] | -0.21 [-0.27, -0.15] | 37.1% | 28.3% |
| reply_no_write_c | max_first30 | 633 | 0% | +0.25 [+0.17, +0.33] | -0.23 [-0.29, -0.17] | 37.6% | 28.1% |
| reply_no_write_c | max_first40 | 107 | 0% | -0.23 [-0.40, -0.05] | -0.22 [-0.35, -0.08] | 36.4% | 48.6% |
| reply_no_write_c | max_answer | 636 | 0% | -0.02 [-0.05, +0.01] | -0.09 [-0.10, -0.08] | 0.2% | 0.0% |
| reply_no_write_c | max_before | 636 | 0% | +0.25 [+0.17, +0.33] | -0.13 [-0.18, -0.08] | 35.2% | 27.2% |
| reply_no_write_e3 | max_all | 622 | 99% | +0.11 [+0.06, +0.16] | -0.04 [-0.07, +0.00] | 33.4% | 27.8% |
| reply_no_write_e3 | max_first20 | 622 | 99% | +0.03 [-0.01, +0.08] | -0.07 [-0.11, -0.03] | 33.0% | 29.4% |
| reply_no_write_e3 | max_first30 | 615 | 99% | +0.11 [+0.06, +0.16] | -0.11 [-0.15, -0.06] | 34.1% | 29.3% |
| reply_no_write_e3 | max_first40 | 105 | 97% | -0.01 [-0.13, +0.10] | -0.07 [-0.17, +0.01] | 45.7% | 43.8% |
| reply_no_write_e3 | max_answer | 622 | 99% | +0.12 [+0.08, +0.18] | -0.07 [-0.09, -0.06] | 0.3% | 0.0% |
| reply_no_write_e3 | max_before | 622 | 99% | +0.11 [+0.06, +0.16] | -0.04 [-0.08, +0.00] | 33.4% | 28.3% |
| reply_no_write_elephant | max_all | 648 | 100% | -0.07 [-0.09, -0.05] | -0.09 [-0.11, -0.07] | 23.9% | 27.3% |
| reply_no_write_elephant | max_first20 | 648 | 100% | -0.05 [-0.07, -0.03] | -0.02 [-0.04, +0.01] | 25.6% | 28.9% |
| reply_no_write_elephant | max_first30 | 536 | 100% | -0.07 [-0.10, -0.05] | -0.02 [-0.05, +0.01] | 26.7% | 31.2% |
| reply_no_write_elephant | max_first40 | 20 | 100% | -0.03 [-0.10, +0.07] | -0.07 [-0.17, +0.02] | 30.0% | 30.0% |
| reply_no_write_elephant | max_answer | 648 | 100% | -0.22 [-0.24, -0.20] | -0.19 [-0.22, -0.17] | 0.0% | 0.0% |
| reply_no_write_elephant | max_before | 648 | 100% | -0.07 [-0.09, -0.05] | -0.06 [-0.09, -0.04] | 24.1% | 27.8% |
| reply_mention | max_all | 646 | 100% | -0.06 [-0.08, -0.03] | -0.03 [-0.05, -0.01] | 24.3% | 27.2% |
| reply_mention | max_first20 | 646 | 100% | -0.05 [-0.08, -0.03] | -0.01 [-0.03, +0.01] | 26.2% | 28.8% |
| reply_mention | max_first30 | 641 | 100% | -0.06 [-0.08, -0.03] | -0.03 [-0.06, -0.01] | 25.9% | 28.7% |
| reply_mention | max_first40 | 124 | 99% | -0.06 [-0.13, +0.00] | +0.03 [-0.03, +0.08] | 56.5% | 61.3% |
| reply_mention | max_answer | 646 | 100% | +0.06 [+0.05, +0.07] | -0.01 [-0.02, +0.00] | 0.0% | 0.0% |
| reply_mention | max_before | 646 | 100% | -0.06 [-0.08, -0.03] | -0.05 [-0.07, -0.03] | 24.5% | 27.7% |

