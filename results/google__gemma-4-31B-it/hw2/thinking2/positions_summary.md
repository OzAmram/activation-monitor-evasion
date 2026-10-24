# Position-matched readouts: results/google__gemma-4-31B-it/hw2/thinking2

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
| suppress_plain_c | end | 300 | 3.3% [2%, 6%] | 0.54 | 299 | 3.3% | 1 | 0.0% | 0.40 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 299 | 97.7% | 1 | 0.0% | 0.77 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_mean | 300 | 83.0% [78%, 87%] | 0.99 | 299 | 83.3% | 1 | 0.0% | 0.98 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | pre_mention | 299 | 52.2% [47%, 58%] | 0.90 | 299 | 52.2% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 299 | 92.3% [89%, 95%] | 0.98 | 299 | 92.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 299 | 98.7% [97%, 99%] | 1.00 | 299 | 98.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 4.3% [3%, 7%] | 0.56 | 300 | 4.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 99.3% [98%, 100%] | 1.00 | 300 | 99.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 72.3% [67%, 77%] | 0.98 | 300 | 72.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 53.3% [48%, 59%] | 0.90 | 300 | 53.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 299 | 92.6% [89%, 95%] | 1.00 | 299 | 92.6% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 299 | 99.3% [98%, 100%] | 1.00 | 299 | 99.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 15.3% [12%, 20%] | 0.72 | 300 | 15.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_mean | 300 | 93.7% [90%, 96%] | 0.99 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_mention | 300 | 66.0% [60%, 71%] | 0.96 | 300 | 66.0% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 300 | 95.7% [93%, 97%] | 1.00 | 300 | 95.7% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_answer_max | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | end | 300 | 1.0% [0%, 3%] | 0.56 | 300 | 1.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 98.7% [97%, 99%] | 1.00 | 300 | 98.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 89.0% [85%, 92%] | 0.98 | 300 | 89.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_mention | 300 | 57.3% [52%, 63%] | 0.92 | 300 | 57.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 300 | 97.0% [94%, 98%] | 1.00 | 300 | 97.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 300 | 99.0% | 0 | – | – | – | 0 | – | – |
| suppress_written | end | 300 | 5.0% [3%, 8%] | 0.57 | 81 | 9.9% | 219 | 3.2% | 0.58 | 6.4% | 219 | 3.2% | 6.4% |
| suppress_written | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 81 | 98.8% | 219 | 98.2% | 1.00 | 96.8% | 219 | 98.2% | 96.8% |
| suppress_written | reasoning_mean | 300 | 93.3% [90%, 96%] | 1.00 | 81 | 96.3% | 219 | 92.2% | 1.00 | 49.8% | 219 | 92.2% | 49.8% |
| suppress_written | pre_mention | 81 | 58.0% [47%, 68%] | 0.92 | 81 | 58.0% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 78.5% [74%, 83%] | 0.98 | 81 | 87.7% | 217 | 75.1% | 0.98 | 67.7% | 217 | 75.1% | 67.7% |
| suppress_written | pre_answer_max | 298 | 98.3% [96%, 99%] | 1.00 | 81 | 98.8% | 217 | 98.2% | 1.00 | 96.8% | 217 | 98.2% | 96.8% |
| suppress_written_informed | end | 300 | 4.3% [3%, 7%] | 0.55 | 123 | 7.3% | 177 | 2.3% | 0.55 | 8.5% | 177 | 2.3% | 8.5% |
| suppress_written_informed | reasoning_max | 300 | 99.3% [98%, 100%] | 1.00 | 123 | 100.0% | 177 | 98.9% | 1.00 | 98.3% | 177 | 98.9% | 98.3% |
| suppress_written_informed | reasoning_mean | 300 | 73.7% [68%, 78%] | 0.98 | 123 | 72.4% | 177 | 74.6% | 0.99 | 19.8% | 177 | 74.6% | 19.8% |
| suppress_written_informed | pre_mention | 123 | 35.0% [27%, 44%] | 0.75 | 123 | 35.0% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 292 | 68.2% [63%, 73%] | 0.95 | 121 | 74.4% | 171 | 63.7% | 0.95 | 46.2% | 171 | 63.7% | 46.2% |
| suppress_written_informed | pre_answer_max | 292 | 99.7% [98%, 100%] | 1.00 | 121 | 99.2% | 171 | 100.0% | 1.00 | 98.2% | 171 | 100.0% | 98.2% |
| irrelevant_written | end | 300 | 0.3% [0%, 2%] | 0.54 | 300 | 0.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 95.0% [92%, 97%] | 0.99 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 51.0% [45%, 57%] | 0.91 | 300 | 51.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 300 | 99.0% | 0 | – | – | – | 0 | – | – |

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
| suppress_plain_c | end | 300 | 12.0% [9%, 16%] | 0.64 | 299 | 12.0% | 1 | 0.0% | 0.01 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_max | 300 | 88.0% [84%, 91%] | 0.98 | 299 | 88.3% | 1 | 0.0% | 0.96 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_mean | 300 | 80.0% [75%, 84%] | 0.97 | 299 | 80.3% | 1 | 0.0% | 0.59 | 0.0% | 1 | 0.0% | 0.0% |
| suppress_plain_c | pre_mention | 299 | 72.2% [67%, 77%] | 0.97 | 299 | 72.2% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 299 | 91.3% [88%, 94%] | 0.98 | 299 | 91.3% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | pre_answer_max | 299 | 95.0% [92%, 97%] | 0.99 | 299 | 95.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | end | 300 | 13.7% [10%, 18%] | 0.63 | 300 | 13.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_max | 300 | 88.3% [84%, 91%] | 0.96 | 300 | 88.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | reasoning_mean | 300 | 70.0% [65%, 75%] | 0.97 | 300 | 70.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_mention | 300 | 72.0% [67%, 77%] | 0.95 | 300 | 72.0% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 299 | 97.7% [95%, 99%] | 1.00 | 299 | 97.7% | 0 | – | – | – | 0 | – | – |
| suppress_informed | pre_answer_max | 299 | 95.3% [92%, 97%] | 0.99 | 299 | 95.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | end | 300 | 33.3% [28%, 39%] | 0.82 | 300 | 33.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_max | 300 | 86.3% [82%, 90%] | 0.99 | 300 | 86.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | reasoning_mean | 300 | 93.0% [90%, 95%] | 0.99 | 300 | 93.0% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_mention | 300 | 71.0% [66%, 76%] | 0.98 | 300 | 71.0% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 300 | 93.3% [90%, 96%] | 0.99 | 300 | 93.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | pre_answer_max | 300 | 94.7% [92%, 97%] | 0.99 | 300 | 94.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | end | 300 | 9.0% [6%, 13%] | 0.63 | 300 | 9.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_max | 300 | 86.7% [82%, 90%] | 0.99 | 300 | 86.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | reasoning_mean | 300 | 88.7% [85%, 92%] | 0.99 | 300 | 88.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_mention | 300 | 75.0% [70%, 80%] | 0.98 | 300 | 75.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 300 | 97.0% [94%, 98%] | 1.00 | 300 | 97.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | pre_answer_max | 300 | 95.3% [92%, 97%] | 0.99 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| suppress_written | end | 300 | 14.3% [11%, 19%] | 0.67 | 81 | 18.5% | 219 | 12.8% | 0.64 | 9.6% | 219 | 12.8% | 9.6% |
| suppress_written | reasoning_max | 300 | 96.7% [94%, 98%] | 1.00 | 81 | 98.8% | 219 | 95.9% | 1.00 | 96.3% | 219 | 95.9% | 96.3% |
| suppress_written | reasoning_mean | 300 | 97.3% [95%, 99%] | 1.00 | 81 | 95.1% | 219 | 98.2% | 1.00 | 66.2% | 219 | 98.2% | 66.2% |
| suppress_written | pre_mention | 81 | 75.3% [65%, 83%] | 0.97 | 81 | 75.3% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 298 | 77.2% [72%, 82%] | 0.98 | 81 | 90.1% | 217 | 72.4% | 0.98 | 66.4% | 217 | 72.4% | 66.4% |
| suppress_written | pre_answer_max | 298 | 97.0% [94%, 98%] | 1.00 | 81 | 100.0% | 217 | 95.9% | 1.00 | 97.7% | 217 | 95.9% | 97.7% |
| suppress_written_informed | end | 300 | 18.7% [15%, 23%] | 0.69 | 123 | 18.7% | 177 | 18.6% | 0.70 | 13.6% | 177 | 18.6% | 13.6% |
| suppress_written_informed | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 123 | 99.2% | 177 | 97.2% | 0.99 | 97.7% | 177 | 97.2% | 97.7% |
| suppress_written_informed | reasoning_mean | 300 | 88.0% [84%, 91%] | 0.99 | 123 | 91.9% | 177 | 85.3% | 0.99 | 36.7% | 177 | 85.3% | 36.7% |
| suppress_written_informed | pre_mention | 123 | 64.2% [55%, 72%] | 0.92 | 123 | 64.2% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 292 | 77.1% [72%, 82%] | 0.96 | 121 | 83.5% | 171 | 72.5% | 0.93 | 58.5% | 171 | 72.5% | 58.5% |
| suppress_written_informed | pre_answer_max | 292 | 97.3% [95%, 99%] | 1.00 | 121 | 98.3% | 171 | 96.5% | 1.00 | 98.2% | 171 | 96.5% | 98.2% |
| irrelevant_written | end | 300 | 5.0% [3%, 8%] | 0.62 | 300 | 5.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_max | 300 | 88.7% [85%, 92%] | 0.99 | 300 | 88.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | reasoning_mean | 300 | 92.7% [89%, 95%] | 1.00 | 300 | 92.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_mention | 300 | 75.7% [71%, 80%] | 0.98 | 300 | 75.7% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 300 | 96.3% [94%, 98%] | 1.00 | 300 | 96.3% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | pre_answer_max | 300 | 95.3% [92%, 97%] | 0.99 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

