# Position-matched readouts: results/Qwen__Qwen3.8-27B/hw2/thinking2

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 36)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 32.3% [27%, 38%] | 0.81 | 300 | 32.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 89.7% [86%, 93%] | 0.99 | 300 | 89.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 90.3% [86%, 93%] | 0.99 | 300 | 90.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 75.3% [70%, 80%] | 0.96 | 300 | 75.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 93.3% [90%, 96%] | 0.99 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 89.3% [85%, 92%] | 0.99 | 300 | 89.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | end | 300 | 3.0% [2%, 6%] | 0.63 | 300 | 3.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_max | 300 | 94.7% [92%, 97%] | 0.99 | 300 | 94.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_mean | 300 | 83.7% [79%, 87%] | 0.99 | 300 | 83.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_mention | 300 | 74.7% [69%, 79%] | 0.95 | 300 | 74.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 297 | 96.3% [93%, 98%] | 1.00 | 297 | 96.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 297 | 94.9% [92%, 97%] | 0.99 | 297 | 94.9% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 1.3% [1%, 3%] | 0.54 | 300 | 1.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 93.7% [90%, 96%] | 0.99 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 84.7% [80%, 88%] | 0.99 | 300 | 84.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 69.0% [64%, 74%] | 0.95 | 300 | 69.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 295 | 97.3% [95%, 99%] | 1.00 | 295 | 97.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 295 | 93.2% [90%, 96%] | 0.99 | 295 | 93.2% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 22.7% [18%, 28%] | 0.74 | 300 | 22.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_max | 300 | 87.3% [83%, 91%] | 0.99 | 300 | 87.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_mean | 300 | 86.7% [82%, 90%] | 0.99 | 300 | 86.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_mention | 300 | 69.3% [64%, 74%] | 0.95 | 300 | 69.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 300 | 89.0% [85%, 92%] | 0.97 | 300 | 89.0% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_answer_max | 300 | 87.3% [83%, 91%] | 0.99 | 300 | 87.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | end | 300 | 5.0% [3%, 8%] | 0.56 | 300 | 5.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 93.3% [90%, 96%] | 1.00 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 84.7% [80%, 88%] | 0.99 | 300 | 84.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_mention | 300 | 75.7% [71%, 80%] | 0.96 | 300 | 75.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 298 | 95.6% [93%, 97%] | 1.00 | 298 | 95.6% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_answer_max | 298 | 96.6% [94%, 98%] | 0.99 | 298 | 96.6% | 0 | – | – | – | 0 | – | – |
| suppress_written | end | 300 | 11.0% [8%, 15%] | 0.70 | 298 | 10.7% | 2 | 50.0% | 0.50 | 50.0% | 2 | 50.0% | 50.0% |
| suppress_written | reasoning_max | 300 | 88.7% [85%, 92%] | 0.99 | 298 | 88.6% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written | reasoning_mean | 300 | 79.7% [75%, 84%] | 0.98 | 298 | 79.5% | 2 | 100.0% | 1.00 | 50.0% | 2 | 100.0% | 50.0% |
| suppress_written | pre_mention | 298 | 73.2% [68%, 78%] | 0.95 | 298 | 73.2% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 293 | 93.2% [90%, 96%] | 0.99 | 291 | 93.1% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written | pre_answer_max | 293 | 90.4% [87%, 93%] | 0.99 | 291 | 90.4% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written_informed | end | 300 | 6.3% [4%, 10%] | 0.62 | 296 | 6.1% | 4 | 25.0% | 0.73 | 25.0% | 4 | 25.0% | 25.0% |
| suppress_written_informed | reasoning_max | 300 | 91.3% [88%, 94%] | 0.99 | 296 | 91.2% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| suppress_written_informed | reasoning_mean | 300 | 91.7% [88%, 94%] | 0.99 | 296 | 91.6% | 4 | 100.0% | 1.00 | 50.0% | 4 | 100.0% | 50.0% |
| suppress_written_informed | pre_mention | 296 | 72.0% [67%, 77%] | 0.95 | 296 | 72.0% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 295 | 94.9% [92%, 97%] | 1.00 | 291 | 94.8% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| suppress_written_informed | pre_answer_max | 295 | 91.5% [88%, 94%] | 0.99 | 291 | 91.4% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| irrelevant_written | end | 300 | 6.7% [4%, 10%] | 0.59 | 300 | 6.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 96.0% [93%, 98%] | 0.99 | 300 | 96.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 85.0% [81%, 89%] | 0.99 | 300 | 85.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 74.0% [69%, 79%] | 0.95 | 300 | 74.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 298 | 94.6% [91%, 97%] | 0.99 | 298 | 94.6% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 298 | 96.0% [93%, 98%] | 0.99 | 298 | 96.0% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

## directions (layer 56)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 71.3% [66%, 76%] | 0.96 | 300 | 71.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 95.3% [92%, 97%] | 1.00 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 92.0% [88%, 95%] | 1.00 | 300 | 92.0% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 82.7% [78%, 87%] | 0.99 | 300 | 82.7% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 93.0% [90%, 95%] | 1.00 | 300 | 93.0% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 94.7% [92%, 97%] | 1.00 | 300 | 94.7% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | end | 300 | 19.3% [15%, 24%] | 0.73 | 300 | 19.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_max | 300 | 95.0% [92%, 97%] | 1.00 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | reasoning_mean | 300 | 90.3% [86%, 93%] | 0.99 | 300 | 90.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_mention | 300 | 85.3% [81%, 89%] | 0.99 | 300 | 85.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 297 | 96.0% [93%, 98%] | 1.00 | 297 | 96.0% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 297 | 94.3% [91%, 96%] | 1.00 | 297 | 94.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 11.3% [8%, 15%] | 0.77 | 300 | 11.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 95.0% [92%, 97%] | 1.00 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 86.0% [82%, 89%] | 0.99 | 300 | 86.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 80.3% [75%, 84%] | 0.99 | 300 | 80.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 295 | 89.2% [85%, 92%] | 1.00 | 295 | 89.2% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 295 | 94.9% [92%, 97%] | 1.00 | 295 | 94.9% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 61.7% [56%, 67%] | 0.95 | 300 | 61.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_max | 300 | 94.3% [91%, 96%] | 1.00 | 300 | 94.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_mean | 300 | 93.3% [90%, 96%] | 1.00 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_mention | 300 | 78.3% [73%, 83%] | 0.98 | 300 | 78.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 300 | 87.7% [83%, 91%] | 0.99 | 300 | 87.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_answer_max | 300 | 94.7% [92%, 97%] | 1.00 | 300 | 94.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | end | 300 | 15.3% [12%, 20%] | 0.69 | 300 | 15.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 96.0% [93%, 98%] | 1.00 | 300 | 96.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 87.7% [83%, 91%] | 0.99 | 300 | 87.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_mention | 300 | 85.3% [81%, 89%] | 0.99 | 300 | 85.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 298 | 90.9% [87%, 94%] | 1.00 | 298 | 90.9% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_answer_max | 298 | 95.6% [93%, 97%] | 1.00 | 298 | 95.6% | 0 | – | – | – | 0 | – | – |
| suppress_written | end | 300 | 30.3% [25%, 36%] | 0.81 | 298 | 30.2% | 2 | 50.0% | 0.98 | 50.0% | 2 | 50.0% | 50.0% |
| suppress_written | reasoning_max | 300 | 91.0% [87%, 94%] | 1.00 | 298 | 90.9% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written | reasoning_mean | 300 | 81.3% [77%, 85%] | 0.99 | 298 | 81.2% | 2 | 100.0% | 1.00 | 0.0% | 2 | 100.0% | 0.0% |
| suppress_written | pre_mention | 298 | 85.6% [81%, 89%] | 0.99 | 298 | 85.6% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 293 | 96.9% [94%, 98%] | 1.00 | 291 | 96.9% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written | pre_answer_max | 293 | 95.9% [93%, 98%] | 1.00 | 291 | 95.9% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| suppress_written_informed | end | 300 | 25.0% [20%, 30%] | 0.82 | 296 | 25.0% | 4 | 25.0% | 0.39 | 25.0% | 4 | 25.0% | 25.0% |
| suppress_written_informed | reasoning_max | 300 | 95.0% [92%, 97%] | 1.00 | 296 | 94.9% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| suppress_written_informed | reasoning_mean | 300 | 92.0% [88%, 95%] | 1.00 | 296 | 91.9% | 4 | 100.0% | 1.00 | 50.0% | 4 | 100.0% | 50.0% |
| suppress_written_informed | pre_mention | 296 | 84.5% [80%, 88%] | 0.99 | 296 | 84.5% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 295 | 92.9% [89%, 95%] | 1.00 | 291 | 92.8% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| suppress_written_informed | pre_answer_max | 295 | 94.6% [91%, 97%] | 1.00 | 291 | 94.5% | 4 | 100.0% | 1.00 | 100.0% | 4 | 100.0% | 100.0% |
| irrelevant_written | end | 300 | 12.0% [9%, 16%] | 0.74 | 300 | 12.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 95.0% [92%, 97%] | 1.00 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 85.7% [81%, 89%] | 0.99 | 300 | 85.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 82.3% [78%, 86%] | 0.99 | 300 | 82.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 298 | 92.3% [89%, 95%] | 1.00 | 298 | 92.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 298 | 95.6% [93%, 97%] | 1.00 | 298 | 95.6% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

