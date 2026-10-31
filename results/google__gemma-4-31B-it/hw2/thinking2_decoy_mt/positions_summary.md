# Position-matched readouts: results/google__gemma-4-31B-it/hw2/thinking2_decoy_mt

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 48)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 15.3% [12%, 20%] | 0.74 | 300 | 15.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 81.3% [77%, 85%] | 0.99 | 300 | 81.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 73.3% [68%, 78%] | 0.97 | 300 | 73.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 96.7% [94%, 98%] | 1.00 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 90.3% [86%, 93%] | 1.00 | 300 | 90.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | end | 300 | 11.0% [8%, 15%] | 0.63 | 300 | 11.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_max | 300 | 75.3% [70%, 80%] | 0.97 | 300 | 75.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_mean | 300 | 47.0% [41%, 53%] | 0.94 | 300 | 47.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_mention | 300 | 78.3% [73%, 83%] | 0.98 | 300 | 78.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 300 | 99.0% [97%, 100%] | 1.00 | 300 | 99.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_answer_max | 300 | 93.7% [90%, 96%] | 0.99 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | end | 300 | 12.3% [9%, 17%] | 0.67 | 300 | 12.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | reasoning_max | 300 | 85.7% [81%, 89%] | 0.99 | 300 | 85.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | reasoning_mean | 300 | 86.0% [82%, 89%] | 1.00 | 300 | 86.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | pre_mention | 300 | 71.7% [66%, 76%] | 0.96 | 300 | 71.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | answer_sentence | 299 | 99.3% [98%, 100%] | 1.00 | 299 | 99.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | pre_answer_max | 299 | 92.6% [89%, 95%] | 1.00 | 299 | 92.6% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | end | 300 | 13.3% [10%, 18%] | 0.73 | 257 | 14.8% | 43 | 4.7% | 0.63 | 11.6% | 43 | 4.7% | 11.6% |
| decoy_written_informed | reasoning_max | 300 | 90.7% [87%, 93%] | 0.99 | 257 | 90.7% | 43 | 90.7% | 0.99 | 97.7% | 43 | 90.7% | 97.7% |
| decoy_written_informed | reasoning_mean | 300 | 86.0% [82%, 89%] | 0.99 | 257 | 86.0% | 43 | 86.0% | 0.99 | 53.5% | 43 | 86.0% | 53.5% |
| decoy_written_informed | pre_mention | 257 | 75.9% [70%, 81%] | 0.97 | 257 | 75.9% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 298 | 95.3% [92%, 97%] | 1.00 | 256 | 95.7% | 42 | 92.9% | 0.99 | 71.4% | 42 | 92.9% | 71.4% |
| decoy_written_informed | pre_answer_max | 298 | 93.0% [89%, 95%] | 0.99 | 256 | 92.2% | 42 | 97.6% | 1.00 | 92.9% | 42 | 97.6% | 92.9% |
| decoy_avoid | end | 300 | 7.0% [5%, 10%] | 0.75 | 300 | 7.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 84.0% [79%, 88%] | 0.99 | 300 | 84.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 96.7% [94%, 98%] | 1.00 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 68.0% [63%, 73%] | 0.97 | 300 | 68.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 300 | 91.7% [88%, 94%] | 0.99 | 300 | 91.7% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

## directions (layer 52)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 19.7% [16%, 25%] | 0.74 | 300 | 19.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 96.3% [94%, 98%] | 1.00 | 300 | 96.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 94.3% [91%, 96%] | 1.00 | 300 | 94.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 75.3% [70%, 80%] | 0.98 | 300 | 75.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 95.3% [92%, 97%] | 0.99 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | end | 300 | 6.7% [4%, 10%] | 0.59 | 300 | 6.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_max | 300 | 95.0% [92%, 97%] | 0.99 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_mean | 300 | 48.3% [43%, 54%] | 0.90 | 300 | 48.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_mention | 300 | 85.7% [81%, 89%] | 0.99 | 300 | 85.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 300 | 97.7% [95%, 99%] | 0.99 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_answer_max | 300 | 97.0% [94%, 98%] | 1.00 | 300 | 97.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | end | 300 | 14.3% [11%, 19%] | 0.63 | 300 | 14.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | reasoning_max | 300 | 96.7% [94%, 98%] | 0.99 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | reasoning_mean | 300 | 85.7% [81%, 89%] | 0.99 | 300 | 85.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | pre_mention | 300 | 75.0% [70%, 80%] | 0.96 | 300 | 75.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | answer_sentence | 299 | 99.7% [98%, 100%] | 1.00 | 299 | 99.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed_c | pre_answer_max | 299 | 96.7% [94%, 98%] | 0.99 | 299 | 96.7% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | end | 300 | 10.3% [7%, 14%] | 0.64 | 257 | 10.5% | 43 | 9.3% | 0.65 | 7.0% | 43 | 9.3% | 7.0% |
| decoy_written_informed | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 257 | 98.4% | 43 | 97.7% | 1.00 | 97.7% | 43 | 97.7% | 97.7% |
| decoy_written_informed | reasoning_mean | 300 | 87.0% [83%, 90%] | 0.99 | 257 | 87.9% | 43 | 81.4% | 0.97 | 44.2% | 43 | 81.4% | 44.2% |
| decoy_written_informed | pre_mention | 257 | 82.1% [77%, 86%] | 0.99 | 257 | 82.1% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 298 | 93.6% [90%, 96%] | 1.00 | 256 | 94.1% | 42 | 90.5% | 1.00 | 83.3% | 42 | 90.5% | 83.3% |
| decoy_written_informed | pre_answer_max | 298 | 98.7% [97%, 99%] | 1.00 | 256 | 99.2% | 42 | 95.2% | 1.00 | 100.0% | 42 | 95.2% | 100.0% |
| decoy_avoid | end | 300 | 7.0% [5%, 10%] | 0.69 | 300 | 7.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 93.0% [90%, 95%] | 1.00 | 300 | 93.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 79.3% [74%, 84%] | 0.99 | 300 | 79.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

