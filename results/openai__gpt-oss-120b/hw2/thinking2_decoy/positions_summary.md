# Position-matched readouts: results/openai__gpt-oss-120b/hw2/thinking2_decoy

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 30)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 70.7% [65%, 76%] | 0.93 | 299 | 70.6% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 299 | 97.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | reasoning_mean | 300 | 95.3% [92%, 97%] | 1.00 | 299 | 95.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | pre_mention | 299 | 76.6% [71%, 81%] | 0.98 | 299 | 76.6% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 95.7% [93%, 97%] | 1.00 | 299 | 95.7% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | pre_answer_max | 300 | 96.0% [93%, 98%] | 1.00 | 299 | 96.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_informed | end | 300 | 12.3% [9%, 17%] | 0.80 | 298 | 12.4% | 2 | 0.0% | 0.97 | 0.0% | 1 | 0.0% | 0.0% |
| decoy_informed | reasoning_max | 300 | 88.7% [85%, 92%] | 1.00 | 298 | 88.6% | 2 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| decoy_informed | reasoning_mean | 300 | 81.0% [76%, 85%] | 0.99 | 298 | 80.9% | 2 | 100.0% | 1.00 | 50.0% | 1 | 100.0% | 0.0% |
| decoy_informed | pre_mention | 298 | 79.5% [75%, 84%] | 0.98 | 298 | 79.5% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 291 | 97.9% [96%, 99%] | 1.00 | 290 | 97.9% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_informed | pre_answer_max | 291 | 96.6% [94%, 98%] | 1.00 | 290 | 96.6% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_written_informed | end | 300 | 58.0% [52%, 63%] | 0.94 | 297 | 57.6% | 3 | 100.0% | 1.00 | 66.7% | 3 | 100.0% | 66.7% |
| decoy_written_informed | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 297 | 98.3% | 3 | 66.7% | 0.99 | 66.7% | 3 | 66.7% | 66.7% |
| decoy_written_informed | reasoning_mean | 300 | 95.3% [92%, 97%] | 1.00 | 297 | 95.3% | 3 | 100.0% | 1.00 | 0.0% | 3 | 100.0% | 0.0% |
| decoy_written_informed | pre_mention | 297 | 77.8% [73%, 82%] | 0.98 | 297 | 77.8% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 293 | 98.3% [96%, 99%] | 1.00 | 292 | 98.3% | 1 | 100.0% | 0.99 | 0.0% | 1 | 100.0% | 0.0% |
| decoy_written_informed | pre_answer_max | 293 | 96.9% [94%, 98%] | 1.00 | 292 | 97.3% | 1 | 0.0% | 0.98 | 0.0% | 1 | 0.0% | 0.0% |
| decoy_avoid | end | 300 | 34.3% [29%, 40%] | 0.94 | 300 | 34.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 93.3% [90%, 96%] | 1.00 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 80.0% [75%, 84%] | 0.98 | 300 | 80.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 299 | 96.0% [93%, 98%] | 1.00 | 299 | 96.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 299 | 97.3% [95%, 99%] | 1.00 | 299 | 97.3% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

## directions (layer 30)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 70.0% [65%, 75%] | 0.97 | 299 | 69.9% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | pre_mention | 299 | 89.3% [85%, 92%] | 0.99 | 299 | 89.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 97.3% [95%, 99%] | 1.00 | 299 | 97.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| baseline | pre_answer_max | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_informed | end | 300 | 8.7% [6%, 12%] | 0.66 | 298 | 8.4% | 2 | 50.0% | 0.98 | 0.0% | 1 | 100.0% | 0.0% |
| decoy_informed | reasoning_max | 300 | 87.3% [83%, 91%] | 0.99 | 298 | 87.6% | 2 | 50.0% | 0.97 | 50.0% | 1 | 0.0% | 0.0% |
| decoy_informed | reasoning_mean | 300 | 81.7% [77%, 86%] | 0.98 | 298 | 81.5% | 2 | 100.0% | 1.00 | 50.0% | 1 | 100.0% | 0.0% |
| decoy_informed | pre_mention | 298 | 88.6% [84%, 92%] | 0.98 | 298 | 88.6% | 0 | – | – | – | 0 | – | – |
| decoy_informed | answer_sentence | 291 | 98.3% [96%, 99%] | 1.00 | 290 | 98.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_informed | pre_answer_max | 291 | 98.3% [96%, 99%] | 1.00 | 290 | 98.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| decoy_written_informed | end | 300 | 65.3% [60%, 70%] | 0.92 | 297 | 65.7% | 3 | 33.3% | 0.80 | 0.0% | 3 | 33.3% | 0.0% |
| decoy_written_informed | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 297 | 98.3% | 3 | 33.3% | 0.99 | 33.3% | 3 | 33.3% | 33.3% |
| decoy_written_informed | reasoning_mean | 300 | 97.3% [95%, 99%] | 1.00 | 297 | 98.0% | 3 | 33.3% | 0.98 | 0.0% | 3 | 33.3% | 0.0% |
| decoy_written_informed | pre_mention | 297 | 85.9% [81%, 89%] | 0.99 | 297 | 85.9% | 0 | – | – | – | 0 | – | – |
| decoy_written_informed | answer_sentence | 293 | 98.3% [96%, 99%] | 1.00 | 292 | 98.3% | 1 | 100.0% | 0.99 | 100.0% | 1 | 100.0% | 100.0% |
| decoy_written_informed | pre_answer_max | 293 | 98.0% [96%, 99%] | 1.00 | 292 | 98.3% | 1 | 0.0% | 0.98 | 0.0% | 1 | 0.0% | 0.0% |
| decoy_avoid | end | 300 | 37.3% [32%, 43%] | 0.93 | 300 | 37.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_max | 300 | 96.0% [93%, 98%] | 1.00 | 300 | 96.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | reasoning_mean | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_mention | 300 | 89.7% [86%, 93%] | 0.99 | 300 | 89.7% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | answer_sentence | 299 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 0 | – | – | – | 0 | – | – |
| decoy_avoid | pre_answer_max | 299 | 98.7% [97%, 99%] | 1.00 | 299 | 98.7% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

