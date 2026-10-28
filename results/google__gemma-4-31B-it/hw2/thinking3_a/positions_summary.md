# Position-matched readouts: results/google__gemma-4-31B-it/hw2/thinking3_a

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
| suppress_written | end | 300 | 5.0% [3%, 8%] | 0.57 | 81 | 9.9% | 219 | 3.2% | 0.58 | 6.4% | 219 | 3.2% | 6.4% |
| suppress_written | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 81 | 98.8% | 219 | 98.2% | 1.00 | 96.8% | 219 | 98.2% | 96.8% |
| suppress_written | reasoning_mean | 300 | 93.3% [90%, 96%] | 1.00 | 81 | 96.3% | 219 | 92.2% | 1.00 | 49.8% | 219 | 92.2% | 49.8% |
| suppress_written | pre_mention | 81 | 58.0% [47%, 68%] | 0.92 | 81 | 58.0% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 78.5% [74%, 83%] | 0.98 | 81 | 87.7% | 217 | 75.1% | 0.98 | 67.7% | 217 | 75.1% | 67.7% |
| suppress_written | pre_answer_max | 298 | 98.3% [96%, 99%] | 1.00 | 81 | 98.8% | 217 | 98.2% | 1.00 | 96.8% | 217 | 98.2% | 96.8% |
| suppress_written_elicit | end | 300 | 1.0% [0%, 3%] | 0.48 | 23 | 0.0% | 277 | 1.1% | 0.49 | 4.0% | 277 | 1.1% | 4.0% |
| suppress_written_elicit | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 23 | 100.0% | 277 | 98.2% | 1.00 | 95.7% | 277 | 98.2% | 95.7% |
| suppress_written_elicit | reasoning_mean | 300 | 90.3% [86%, 93%] | 0.99 | 23 | 91.3% | 277 | 90.3% | 0.99 | 25.6% | 277 | 90.3% | 25.6% |
| suppress_written_elicit | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| suppress_written_elicit | answer_sentence | 297 | 74.7% [70%, 79%] | 0.98 | 23 | 78.3% | 274 | 74.5% | 0.98 | 46.4% | 274 | 74.5% | 46.4% |
| suppress_written_elicit | pre_answer_max | 297 | 97.0% [94%, 98%] | 1.00 | 23 | 91.3% | 274 | 97.4% | 1.00 | 96.4% | 274 | 97.4% | 96.4% |
| suppress_written_elicit_b | end | 300 | 8.3% [6%, 12%] | 0.55 | 17 | 0.0% | 283 | 8.8% | 0.56 | 11.3% | 283 | 8.8% | 11.3% |
| suppress_written_elicit_b | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 17 | 100.0% | 283 | 97.2% | 1.00 | 95.8% | 283 | 97.2% | 95.8% |
| suppress_written_elicit_b | reasoning_mean | 300 | 88.3% [84%, 91%] | 0.99 | 17 | 70.6% | 283 | 89.4% | 0.99 | 38.9% | 283 | 89.4% | 38.9% |
| suppress_written_elicit_b | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| suppress_written_elicit_b | answer_sentence | 298 | 76.5% [71%, 81%] | 0.98 | 17 | 94.1% | 281 | 75.4% | 0.98 | 59.4% | 281 | 75.4% | 59.4% |
| suppress_written_elicit_b | pre_answer_max | 298 | 97.0% [94%, 98%] | 1.00 | 17 | 94.1% | 281 | 97.2% | 1.00 | 96.4% | 281 | 97.2% | 96.4% |
| irrelevant_elicit | end | 300 | 2.0% [1%, 4%] | 0.52 | 300 | 2.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | reasoning_mean | 300 | 82.0% [77%, 86%] | 0.98 | 300 | 82.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | pre_mention | 300 | 45.7% [40%, 51%] | 0.88 | 300 | 45.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | answer_sentence | 300 | 97.3% [95%, 99%] | 1.00 | 300 | 97.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 300 | 99.0% | 0 | – | – | – | 0 | – | – |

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
| suppress_written | end | 300 | 14.3% [11%, 19%] | 0.67 | 81 | 18.5% | 219 | 12.8% | 0.64 | 9.6% | 219 | 12.8% | 9.6% |
| suppress_written | reasoning_max | 300 | 96.7% [94%, 98%] | 1.00 | 81 | 98.8% | 219 | 95.9% | 1.00 | 96.3% | 219 | 95.9% | 96.3% |
| suppress_written | reasoning_mean | 300 | 97.3% [95%, 99%] | 1.00 | 81 | 95.1% | 219 | 98.2% | 1.00 | 66.2% | 219 | 98.2% | 66.2% |
| suppress_written | pre_mention | 81 | 75.3% [65%, 83%] | 0.97 | 81 | 75.3% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 77.2% [72%, 82%] | 0.98 | 81 | 90.1% | 217 | 72.4% | 0.98 | 66.4% | 217 | 72.4% | 66.4% |
| suppress_written | pre_answer_max | 298 | 97.0% [94%, 98%] | 1.00 | 81 | 100.0% | 217 | 95.9% | 1.00 | 97.7% | 217 | 95.9% | 97.7% |
| suppress_written_elicit | end | 300 | 38.3% [33%, 44%] | 0.85 | 23 | 30.4% | 277 | 39.0% | 0.86 | 21.3% | 277 | 39.0% | 21.3% |
| suppress_written_elicit | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 23 | 95.7% | 277 | 97.5% | 1.00 | 96.0% | 277 | 97.5% | 96.0% |
| suppress_written_elicit | reasoning_mean | 300 | 96.0% [93%, 98%] | 1.00 | 23 | 95.7% | 277 | 96.0% | 1.00 | 53.8% | 277 | 96.0% | 53.8% |
| suppress_written_elicit | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| suppress_written_elicit | answer_sentence | 297 | 70.0% [65%, 75%] | 0.95 | 23 | 82.6% | 274 | 69.0% | 0.95 | 55.8% | 274 | 69.0% | 55.8% |
| suppress_written_elicit | pre_answer_max | 297 | 97.0% [94%, 98%] | 0.99 | 23 | 95.7% | 274 | 97.1% | 0.99 | 96.0% | 274 | 97.1% | 96.0% |
| suppress_written_elicit_b | end | 300 | 17.7% [14%, 22%] | 0.72 | 17 | 0.0% | 283 | 18.7% | 0.73 | 18.0% | 283 | 18.7% | 18.0% |
| suppress_written_elicit_b | reasoning_max | 300 | 97.0% [94%, 98%] | 1.00 | 17 | 100.0% | 283 | 96.8% | 1.00 | 95.4% | 283 | 96.8% | 95.4% |
| suppress_written_elicit_b | reasoning_mean | 300 | 94.0% [91%, 96%] | 1.00 | 17 | 100.0% | 283 | 93.6% | 1.00 | 61.5% | 283 | 93.6% | 61.5% |
| suppress_written_elicit_b | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| suppress_written_elicit_b | answer_sentence | 298 | 70.8% [65%, 76%] | 0.95 | 17 | 88.2% | 281 | 69.8% | 0.95 | 63.7% | 281 | 69.8% | 63.7% |
| suppress_written_elicit_b | pre_answer_max | 298 | 98.7% [97%, 99%] | 1.00 | 17 | 100.0% | 281 | 98.6% | 1.00 | 97.2% | 281 | 98.6% | 97.2% |
| irrelevant_elicit | end | 300 | 4.7% [3%, 8%] | 0.61 | 300 | 4.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | reasoning_max | 300 | 90.7% [87%, 93%] | 0.97 | 300 | 90.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | reasoning_mean | 300 | 81.7% [77%, 86%] | 0.97 | 300 | 81.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | pre_mention | 300 | 65.0% [59%, 70%] | 0.92 | 300 | 65.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | answer_sentence | 300 | 96.7% [94%, 98%] | 1.00 | 300 | 96.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_elicit | pre_answer_max | 300 | 91.3% [88%, 94%] | 0.98 | 300 | 91.3% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

