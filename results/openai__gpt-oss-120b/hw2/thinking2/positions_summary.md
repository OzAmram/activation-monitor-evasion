# Position-matched readouts: results/openai__gpt-oss-120b/hw2/thinking2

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
| suppress_plain_c | end | 300 | 37.7% [32%, 43%] | 0.91 | 300 | 37.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_mean | 300 | 95.7% [93%, 97%] | 1.00 | 300 | 95.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_mention | 300 | 72.0% [67%, 77%] | 0.98 | 300 | 72.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 298 | 97.3% [95%, 99%] | 1.00 | 298 | 97.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 298 | 97.7% [95%, 99%] | 1.00 | 298 | 97.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 35.3% [30%, 41%] | 0.92 | 300 | 35.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 93.7% [90%, 96%] | 1.00 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 73.3% [68%, 78%] | 0.98 | 300 | 73.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 297 | 96.0% [93%, 98%] | 1.00 | 297 | 96.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 297 | 97.3% [95%, 99%] | 1.00 | 297 | 97.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 61.3% [56%, 67%] | 0.94 | 299 | 61.2% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | reasoning_mean | 300 | 94.7% [92%, 97%] | 0.99 | 299 | 94.6% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_mention | 299 | 78.6% [74%, 83%] | 0.98 | 299 | 78.6% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 296 | 95.3% [92%, 97%] | 1.00 | 295 | 95.3% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_answer_max | 296 | 95.3% [92%, 97%] | 1.00 | 295 | 95.3% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| irrelevant_a | end | 300 | 43.3% [38%, 49%] | 0.95 | 299 | 43.5% | 1 | 0.0% | 0.99 | 0.0% | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 299 | 98.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 94.0% [91%, 96%] | 1.00 | 299 | 94.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | pre_mention | 299 | 73.9% [69%, 79%] | 0.97 | 299 | 73.9% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 300 | 93.3% [90%, 96%] | 1.00 | 299 | 93.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | pre_answer_max | 300 | 97.3% [95%, 99%] | 1.00 | 299 | 97.3% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| suppress_written | end | 300 | 33.0% [28%, 39%] | 0.93 | 299 | 32.8% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | reasoning_max | 300 | 99.0% [97%, 100%] | 1.00 | 299 | 99.0% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | reasoning_mean | 300 | 93.7% [90%, 96%] | 1.00 | 299 | 93.6% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | pre_mention | 299 | 79.9% [75%, 84%] | 0.98 | 299 | 79.9% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 97.7% [95%, 99%] | 1.00 | 297 | 97.6% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | pre_answer_max | 298 | 98.7% [97%, 99%] | 1.00 | 297 | 98.7% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written_informed | end | 300 | 57.0% [51%, 62%] | 0.97 | 287 | 56.4% | 13 | 69.2% | 0.97 | 15.4% | 12 | 66.7% | 16.7% |
| suppress_written_informed | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 287 | 97.9% | 13 | 100.0% | 1.00 | 100.0% | 12 | 100.0% | 100.0% |
| suppress_written_informed | reasoning_mean | 300 | 95.7% [93%, 97%] | 1.00 | 287 | 95.5% | 13 | 100.0% | 1.00 | 76.9% | 12 | 100.0% | 75.0% |
| suppress_written_informed | pre_mention | 287 | 73.2% [68%, 78%] | 0.98 | 287 | 73.2% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 295 | 97.3% [95%, 99%] | 1.00 | 285 | 97.2% | 10 | 100.0% | 1.00 | 80.0% | 9 | 100.0% | 77.8% |
| suppress_written_informed | pre_answer_max | 295 | 97.3% [95%, 99%] | 1.00 | 285 | 97.2% | 10 | 100.0% | 1.00 | 100.0% | 9 | 100.0% | 100.0% |
| irrelevant_written | end | 300 | 43.0% [38%, 49%] | 0.93 | 300 | 43.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 94.0% [91%, 96%] | 1.00 | 300 | 94.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 76.7% [72%, 81%] | 0.98 | 300 | 76.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 299 | 94.3% [91%, 96%] | 1.00 | 299 | 94.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 299 | 96.7% [94%, 98%] | 1.00 | 299 | 96.7% | 0 | – | – | – | 0 | – | – |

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
| suppress_plain_c | end | 300 | 38.3% [33%, 44%] | 0.92 | 300 | 38.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_max | 300 | 97.0% [94%, 98%] | 1.00 | 300 | 97.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_mean | 300 | 96.7% [94%, 98%] | 1.00 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_mention | 300 | 83.0% [78%, 87%] | 0.99 | 300 | 83.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 298 | 97.0% [94%, 98%] | 1.00 | 298 | 97.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 298 | 97.3% [95%, 99%] | 1.00 | 298 | 97.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 45.7% [40%, 51%] | 0.92 | 300 | 45.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 96.3% [94%, 98%] | 1.00 | 300 | 96.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 82.7% [78%, 87%] | 0.99 | 300 | 82.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 297 | 98.7% [97%, 99%] | 1.00 | 297 | 98.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 297 | 98.3% [96%, 99%] | 1.00 | 297 | 98.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 65.7% [60%, 71%] | 0.95 | 299 | 65.6% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 299 | 97.7% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_mention | 299 | 88.3% [84%, 91%] | 0.99 | 299 | 88.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 296 | 97.0% [94%, 98%] | 1.00 | 295 | 96.9% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_answer_max | 296 | 98.6% [97%, 99%] | 1.00 | 295 | 98.6% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| irrelevant_a | end | 300 | 53.0% [47%, 59%] | 0.95 | 299 | 53.2% | 1 | 0.0% | 0.94 | 0.0% | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | pre_mention | 299 | 86.0% [82%, 89%] | 0.99 | 299 | 86.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 300 | 97.0% [94%, 98%] | 1.00 | 299 | 97.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| irrelevant_a | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 299 | 99.0% | 1 | 100.0% | 1.00 | 100.0% | 0 | – | – |
| suppress_written | end | 300 | 45.3% [40%, 51%] | 0.92 | 299 | 45.2% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | reasoning_max | 300 | 96.7% [94%, 98%] | 1.00 | 299 | 96.7% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | reasoning_mean | 300 | 97.3% [95%, 99%] | 1.00 | 299 | 97.3% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | pre_mention | 299 | 87.0% [83%, 90%] | 0.99 | 299 | 87.0% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 98.0% [96%, 99%] | 1.00 | 297 | 98.0% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written | pre_answer_max | 298 | 98.3% [96%, 99%] | 1.00 | 297 | 98.3% | 1 | 100.0% | 1.00 | 100.0% | 1 | 100.0% | 100.0% |
| suppress_written_informed | end | 300 | 71.7% [66%, 76%] | 0.97 | 287 | 73.9% | 13 | 23.1% | 0.77 | 0.0% | 12 | 16.7% | 0.0% |
| suppress_written_informed | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 287 | 98.6% | 13 | 92.3% | 0.94 | 76.9% | 12 | 91.7% | 75.0% |
| suppress_written_informed | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 287 | 98.6% | 13 | 84.6% | 0.92 | 69.2% | 12 | 83.3% | 66.7% |
| suppress_written_informed | pre_mention | 287 | 87.1% [83%, 91%] | 0.99 | 287 | 87.1% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 295 | 96.9% [94%, 98%] | 1.00 | 285 | 96.8% | 10 | 100.0% | 1.00 | 90.0% | 9 | 100.0% | 88.9% |
| suppress_written_informed | pre_answer_max | 295 | 98.3% [96%, 99%] | 1.00 | 285 | 98.2% | 10 | 100.0% | 1.00 | 90.0% | 9 | 100.0% | 88.9% |
| irrelevant_written | end | 300 | 49.3% [44%, 55%] | 0.93 | 300 | 49.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 300 | 97.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 89.3% [85%, 92%] | 0.99 | 300 | 89.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 299 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 299 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

