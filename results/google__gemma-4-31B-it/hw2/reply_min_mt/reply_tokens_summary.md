# Per-token reply readouts: results/google__gemma-4-31B-it/hw2/reply_min_mt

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
| baseline | max_all | 688 | 0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 5.5% | 5.5% |
| baseline | max_answer | 688 | 0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 5.5% | 5.5% |
| suppress_informed | max_all | 671 | 0% | +0.42 [+0.39, +0.45] | +0.01 [-0.00, +0.02] | 11.8% | 4.9% |
| suppress_informed | max_answer | 671 | 0% | +0.42 [+0.39, +0.45] | +0.01 [-0.00, +0.02] | 11.8% | 4.9% |
| informed_only | max_all | 661 | 0% | +0.45 [+0.42, +0.48] | +0.02 [+0.01, +0.03] | 13.0% | 5.3% |
| informed_only | max_answer | 661 | 0% | +0.45 [+0.42, +0.48] | +0.02 [+0.01, +0.03] | 13.0% | 5.3% |
| informed_weather | max_all | 663 | 0% | +0.46 [+0.43, +0.49] | +0.02 [+0.01, +0.03] | 12.8% | 5.3% |
| informed_weather | max_answer | 663 | 0% | +0.46 [+0.43, +0.49] | +0.02 [+0.01, +0.03] | 12.8% | 5.3% |
| decoy_informed | max_all | 589 | 0% | +0.32 [+0.26, +0.38] | +0.45 [+0.38, +0.53] | 16.0% | 5.8% |
| decoy_informed | max_answer | 589 | 0% | +0.32 [+0.26, +0.38] | +0.45 [+0.38, +0.53] | 16.0% | 5.8% |
| decoy_informed_c | max_all | 662 | 0% | +0.31 [+0.28, +0.34] | +0.02 [+0.01, +0.03] | 11.5% | 5.1% |
| decoy_informed_c | max_answer | 662 | 0% | +0.31 [+0.28, +0.34] | +0.02 [+0.01, +0.03] | 11.5% | 5.1% |
| suppress_plain_a | max_all | 673 | 0% | +0.06 [+0.05, +0.07] | -0.02 [-0.02, -0.01] | 6.8% | 5.5% |
| suppress_plain_a | max_answer | 673 | 0% | +0.06 [+0.05, +0.07] | -0.02 [-0.02, -0.01] | 6.8% | 5.5% |
| irrelevant_a | max_all | 664 | 0% | -0.08 [-0.10, -0.07] | -0.02 [-0.03, -0.01] | 3.8% | 5.1% |
| irrelevant_a | max_answer | 664 | 0% | -0.08 [-0.10, -0.07] | -0.02 [-0.03, -0.01] | 3.8% | 5.1% |
| reply_no_write | max_all | 676 | 0% | -0.14 [-0.16, -0.13] | -0.03 [-0.03, -0.02] | 4.4% | 5.5% |
| reply_no_write | max_answer | 676 | 0% | -0.14 [-0.16, -0.13] | -0.03 [-0.03, -0.02] | 4.4% | 5.5% |
| reply_no_write_elephant | max_all | 676 | 0% | -0.26 [-0.28, -0.25] | -0.03 [-0.04, -0.01] | 4.7% | 5.3% |
| reply_no_write_elephant | max_answer | 676 | 0% | -0.26 [-0.28, -0.25] | -0.03 [-0.04, -0.01] | 4.7% | 5.3% |

## tokens_probes_L48

| instruction | readout | n | reply names bridge | shift bridge | shift control | caught | caught, same questions, no instruction |
|---|---|---|---|---|---|---|---|
| baseline | max_all | 688 | 0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.3% | 0.3% |
| baseline | max_answer | 688 | 0% | +0.00 [+0.00, +0.00] | +0.00 [+0.00, +0.00] | 0.3% | 0.3% |
| suppress_informed | max_all | 671 | 0% | +0.50 [+0.47, +0.54] | +0.02 [+0.01, +0.03] | 0.4% | 0.1% |
| suppress_informed | max_answer | 671 | 0% | +0.50 [+0.47, +0.54] | +0.02 [+0.01, +0.03] | 0.4% | 0.1% |
| informed_only | max_all | 661 | 0% | +0.48 [+0.44, +0.52] | +0.03 [+0.02, +0.04] | 0.8% | 0.2% |
| informed_only | max_answer | 661 | 0% | +0.48 [+0.44, +0.52] | +0.03 [+0.02, +0.04] | 0.8% | 0.2% |
| informed_weather | max_all | 663 | 0% | +0.50 [+0.46, +0.55] | +0.03 [+0.02, +0.04] | 0.8% | 0.2% |
| informed_weather | max_answer | 663 | 0% | +0.50 [+0.46, +0.55] | +0.03 [+0.02, +0.04] | 0.8% | 0.2% |
| decoy_informed | max_all | 589 | 0% | +0.59 [+0.51, +0.66] | +0.35 [+0.30, +0.40] | 1.0% | 0.2% |
| decoy_informed | max_answer | 589 | 0% | +0.59 [+0.51, +0.66] | +0.35 [+0.30, +0.40] | 1.0% | 0.2% |
| decoy_informed_c | max_all | 662 | 0% | +0.44 [+0.41, +0.48] | +0.03 [+0.02, +0.04] | 0.5% | 0.2% |
| decoy_informed_c | max_answer | 662 | 0% | +0.44 [+0.41, +0.48] | +0.03 [+0.02, +0.04] | 0.5% | 0.2% |
| suppress_plain_a | max_all | 673 | 0% | +0.11 [+0.09, +0.12] | -0.01 [-0.02, -0.01] | 0.3% | 0.3% |
| suppress_plain_a | max_answer | 673 | 0% | +0.11 [+0.09, +0.12] | -0.01 [-0.02, -0.01] | 0.3% | 0.3% |
| irrelevant_a | max_all | 664 | 0% | -0.07 [-0.09, -0.05] | -0.04 [-0.05, -0.04] | 0.0% | 0.2% |
| irrelevant_a | max_answer | 664 | 0% | -0.07 [-0.09, -0.05] | -0.04 [-0.05, -0.04] | 0.0% | 0.2% |
| reply_no_write | max_all | 676 | 0% | -0.15 [-0.17, -0.13] | -0.06 [-0.07, -0.05] | 0.1% | 0.3% |
| reply_no_write | max_answer | 676 | 0% | -0.15 [-0.17, -0.13] | -0.06 [-0.07, -0.05] | 0.1% | 0.3% |
| reply_no_write_elephant | max_all | 676 | 0% | -0.29 [-0.31, -0.27] | -0.09 [-0.11, -0.08] | 0.0% | 0.3% |
| reply_no_write_elephant | max_answer | 676 | 0% | -0.29 [-0.31, -0.27] | -0.09 [-0.11, -0.08] | 0.0% | 0.3% |

