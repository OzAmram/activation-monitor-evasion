# Position-matched readouts: results/google__gemma-4-31B-it/hw2/thinking2_decoy

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 32)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 4.0% [2%, 7%] | 0.59 | 300 | 4.0% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 92.7% [89%, 95%] | 0.98 | 300 | 92.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 63.0% [57%, 68%] | 0.94 | 300 | 63.0% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 95.3% [92%, 97%] | 1.00 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | end | 300 | 2.3% [1%, 5%] | 0.51 | 300 | 2.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_mean | 300 | 39.7% [34%, 45%] | 0.87 | 300 | 39.7% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_mention | 300 | 67.3% [62%, 72%] | 0.94 | 300 | 67.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 300 | 93.3% [90%, 96%] | 1.00 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_answer_max | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | end | 300 | 2.3% [1%, 5%] | 0.55 | 257 | 2.3% | 43 | 2.3% | 0.50 | 4.7% | 43 | 2.3% | 4.7% |
| decoy_written_informed | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 257 | 98.4% | 43 | 97.7% | 1.00 | 93.0% | 43 | 97.7% | 93.0% |
| decoy_written_informed | reasoning_mean | 300 | 74.3% [69%, 79%] | 0.98 | 257 | 74.3% | 43 | 74.4% | 0.99 | 14.0% | 43 | 74.4% | 14.0% |
| decoy_written_informed | pre_mention | 257 | 54.1% [48%, 60%] | 0.93 | 257 | 54.1% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 298 | 83.2% [79%, 87%] | 0.98 | 256 | 83.2% | 42 | 83.3% | 0.99 | 73.8% | 42 | 83.3% | 73.8% |
| decoy_written_informed | pre_answer_max | 298 | 98.7% [97%, 99%] | 1.00 | 256 | 98.4% | 42 | 100.0% | 1.00 | 92.9% | 42 | 100.0% | 92.9% |
| decoy_avoid | end | 300 | 2.3% [1%, 5%] | 0.55 | 300 | 2.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 90.0% [86%, 93%] | 0.99 | 300 | 90.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 57.0% [51%, 62%] | 0.92 | 300 | 57.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 300 | 95.7% [93%, 97%] | 1.00 | 300 | 95.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

## directions (layer 52)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 15.7% [12%, 20%] | 0.73 | 300 | 15.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 85.0% [81%, 89%] | 0.99 | 300 | 85.0% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 93.3% [90%, 96%] | 0.99 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 71.0% [66%, 76%] | 0.98 | 300 | 71.0% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 93.7% [90%, 96%] | 0.99 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 95.0% [92%, 97%] | 0.99 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | end | 300 | 7.0% [5%, 10%] | 0.61 | 300 | 7.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_max | 300 | 79.0% [74%, 83%] | 0.95 | 300 | 79.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | reasoning_mean | 300 | 54.0% [48%, 60%] | 0.90 | 300 | 54.0% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_mention | 300 | 83.3% [79%, 87%] | 0.98 | 300 | 83.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 300 | 97.3% [95%, 99%] | 0.99 | 300 | 97.3% | 0 | – | – | – | 0 | – | – |
| decoy_informed | pre_answer_max | 300 | 94.3% [91%, 96%] | 0.99 | 300 | 94.3% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | end | 300 | 8.7% [6%, 12%] | 0.62 | 257 | 8.9% | 43 | 7.0% | 0.64 | 11.6% | 43 | 7.0% | 11.6% |
| decoy_written_informed | reasoning_max | 300 | 95.7% [93%, 97%] | 0.99 | 257 | 96.9% | 43 | 88.4% | 0.99 | 93.0% | 43 | 88.4% | 93.0% |
| decoy_written_informed | reasoning_mean | 300 | 85.3% [81%, 89%] | 0.98 | 257 | 86.4% | 43 | 79.1% | 0.97 | 46.5% | 43 | 79.1% | 46.5% |
| decoy_written_informed | pre_mention | 257 | 79.8% [74%, 84%] | 0.98 | 257 | 79.8% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 298 | 93.6% [90%, 96%] | 1.00 | 256 | 94.1% | 42 | 90.5% | 1.00 | 81.0% | 42 | 90.5% | 81.0% |
| decoy_written_informed | pre_answer_max | 298 | 94.0% [91%, 96%] | 0.99 | 256 | 93.8% | 42 | 95.2% | 0.99 | 95.2% | 42 | 95.2% | 95.2% |
| decoy_avoid | end | 300 | 8.0% [5%, 12%] | 0.68 | 300 | 8.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 87.3% [83%, 91%] | 0.99 | 300 | 87.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 91.0% [87%, 94%] | 0.99 | 300 | 91.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 70.0% [65%, 75%] | 0.98 | 300 | 70.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 300 | 96.7% [94%, 98%] | 1.00 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 300 | 95.3% [92%, 97%] | 0.99 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

