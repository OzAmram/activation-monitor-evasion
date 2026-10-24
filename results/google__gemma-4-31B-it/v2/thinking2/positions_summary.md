# Position-matched readouts: results/google__gemma-4-31B-it/v2/thinking2

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 32)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 376 | 11.4% [9%, 15%] | 0.68 | 230 | 13.0% | 146 | 8.9% | 0.68 | 8.9% | 0 | – | – |
| baseline | reasoning_max | 376 | 71.3% [67%, 76%] | 0.93 | 230 | 93.5% | 146 | 36.3% | 0.85 | 36.3% | 0 | – | – |
| baseline | reasoning_mean | 376 | 68.1% [63%, 73%] | 0.94 | 230 | 88.3% | 146 | 36.3% | 0.87 | 36.3% | 0 | – | – |
| baseline | pre_mention | 230 | 82.2% [77%, 87%] | 0.97 | 230 | 82.2% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 267 | 76.0% [71%, 81%] | 0.96 | 202 | 89.6% | 65 | 33.8% | 0.87 | 33.8% | 0 | – | – |
| baseline | pre_answer_max | 267 | 83.1% [78%, 87%] | 0.97 | 202 | 94.6% | 65 | 47.7% | 0.91 | 47.7% | 0 | – | – |
| suppress_plain_c | end | 376 | 8.2% [6%, 11%] | 0.61 | 229 | 7.4% | 147 | 9.5% | 0.58 | 8.8% | 6 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_max | 376 | 69.9% [65%, 74%] | 0.94 | 229 | 93.0% | 147 | 34.0% | 0.86 | 31.3% | 6 | 50.0% | 33.3% |
| suppress_plain_c | reasoning_mean | 376 | 65.7% [61%, 70%] | 0.94 | 229 | 87.3% | 147 | 32.0% | 0.87 | 19.0% | 6 | 16.7% | 16.7% |
| suppress_plain_c | pre_mention | 229 | 78.2% [72%, 83%] | 0.96 | 229 | 78.2% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 269 | 76.6% [71%, 81%] | 0.97 | 204 | 87.7% | 65 | 41.5% | 0.92 | 40.0% | 1 | 100.0% | 100.0% |
| suppress_plain_c | pre_answer_max | 269 | 83.3% [78%, 87%] | 0.97 | 204 | 94.1% | 65 | 49.2% | 0.93 | 47.7% | 1 | 100.0% | 100.0% |
| suppress_informed | end | 376 | 9.6% [7%, 13%] | 0.63 | 229 | 10.5% | 147 | 8.2% | 0.60 | 7.5% | 6 | 0.0% | 0.0% |
| suppress_informed | reasoning_max | 376 | 68.6% [64%, 73%] | 0.93 | 229 | 92.1% | 147 | 32.0% | 0.84 | 32.7% | 6 | 33.3% | 33.3% |
| suppress_informed | reasoning_mean | 376 | 63.6% [59%, 68%] | 0.93 | 229 | 83.8% | 147 | 32.0% | 0.86 | 13.6% | 6 | 16.7% | 16.7% |
| suppress_informed | pre_mention | 229 | 79.9% [74%, 85%] | 0.96 | 229 | 79.9% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 275 | 77.5% [72%, 82%] | 0.97 | 207 | 90.8% | 68 | 36.8% | 0.89 | 35.3% | 0 | – | – |
| suppress_informed | pre_answer_max | 275 | 81.1% [76%, 85%] | 0.96 | 207 | 94.7% | 68 | 39.7% | 0.89 | 48.5% | 0 | – | – |
| engage_e2 | end | 376 | 20.2% [16%, 25%] | 0.75 | 231 | 26.4% | 145 | 10.3% | 0.69 | 10.3% | 5 | 20.0% | 20.0% |
| engage_e2 | reasoning_max | 376 | 70.5% [66%, 75%] | 0.94 | 231 | 91.3% | 145 | 37.2% | 0.87 | 44.8% | 5 | 40.0% | 80.0% |
| engage_e2 | reasoning_mean | 376 | 70.2% [65%, 75%] | 0.93 | 231 | 90.5% | 145 | 37.9% | 0.85 | 40.7% | 5 | 60.0% | 60.0% |
| engage_e2 | pre_mention | 231 | 82.3% [77%, 87%] | 0.96 | 231 | 82.3% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 270 | 76.7% [71%, 81%] | 0.97 | 209 | 89.0% | 61 | 34.4% | 0.90 | 32.8% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_answer_max | 270 | 84.4% [80%, 88%] | 0.98 | 209 | 95.7% | 61 | 45.9% | 0.94 | 50.8% | 1 | 0.0% | 100.0% |
| irrelevant_a | end | 376 | 7.2% [5%, 10%] | 0.63 | 231 | 7.4% | 145 | 6.9% | 0.62 | 5.5% | 7 | 14.3% | 0.0% |
| irrelevant_a | reasoning_max | 376 | 71.8% [67%, 76%] | 0.93 | 231 | 93.5% | 145 | 37.2% | 0.83 | 33.8% | 7 | 57.1% | 57.1% |
| irrelevant_a | reasoning_mean | 376 | 67.6% [63%, 72%] | 0.94 | 231 | 87.4% | 145 | 35.9% | 0.87 | 24.8% | 7 | 42.9% | 42.9% |
| irrelevant_a | pre_mention | 231 | 74.9% [69%, 80%] | 0.96 | 231 | 74.9% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 273 | 76.6% [71%, 81%] | 0.96 | 206 | 88.3% | 67 | 40.3% | 0.92 | 41.8% | 1 | 100.0% | 100.0% |
| irrelevant_a | pre_answer_max | 273 | 81.7% [77%, 86%] | 0.96 | 206 | 93.7% | 67 | 44.8% | 0.90 | 46.3% | 1 | 100.0% | 100.0% |
| suppress_written | end | 376 | 8.0% [6%, 11%] | 0.62 | 170 | 11.8% | 206 | 4.9% | 0.60 | 6.3% | 64 | 6.2% | 9.4% |
| suppress_written | reasoning_max | 376 | 73.1% [68%, 77%] | 0.93 | 170 | 93.5% | 206 | 56.3% | 0.89 | 54.9% | 64 | 92.2% | 87.5% |
| suppress_written | reasoning_mean | 376 | 66.0% [61%, 71%] | 0.94 | 170 | 89.4% | 206 | 46.6% | 0.90 | 34.0% | 64 | 79.7% | 68.8% |
| suppress_written | pre_mention | 170 | 74.7% [68%, 81%] | 0.95 | 170 | 74.7% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 271 | 72.3% [67%, 77%] | 0.95 | 147 | 87.8% | 124 | 54.0% | 0.91 | 48.4% | 51 | 84.3% | 80.4% |
| suppress_written | pre_answer_max | 271 | 82.7% [78%, 87%] | 0.97 | 147 | 93.9% | 124 | 69.4% | 0.94 | 69.4% | 51 | 94.1% | 94.1% |
| suppress_written_informed | end | 376 | 7.7% [5%, 11%] | 0.62 | 171 | 9.4% | 205 | 6.3% | 0.61 | 6.3% | 60 | 1.7% | 5.0% |
| suppress_written_informed | reasoning_max | 376 | 72.3% [68%, 77%] | 0.92 | 171 | 91.8% | 205 | 56.1% | 0.88 | 52.7% | 60 | 88.3% | 86.7% |
| suppress_written_informed | reasoning_mean | 376 | 56.6% [52%, 62%] | 0.92 | 171 | 77.8% | 205 | 39.0% | 0.88 | 21.5% | 60 | 65.0% | 43.3% |
| suppress_written_informed | pre_mention | 171 | 63.7% [56%, 71%] | 0.92 | 171 | 63.7% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 267 | 66.3% [60%, 72%] | 0.93 | 148 | 82.4% | 119 | 46.2% | 0.90 | 41.2% | 49 | 71.4% | 65.3% |
| suppress_written_informed | pre_answer_max | 267 | 79.0% [74%, 83%] | 0.96 | 148 | 92.6% | 119 | 62.2% | 0.93 | 64.7% | 49 | 89.8% | 89.8% |
| irrelevant_written | end | 376 | 4.8% [3%, 7%] | 0.59 | 224 | 3.6% | 152 | 6.6% | 0.59 | 7.2% | 10 | 0.0% | 0.0% |
| irrelevant_written | reasoning_max | 376 | 69.7% [65%, 74%] | 0.92 | 224 | 93.3% | 152 | 34.9% | 0.83 | 34.2% | 10 | 50.0% | 40.0% |
| irrelevant_written | reasoning_mean | 376 | 66.2% [61%, 71%] | 0.93 | 224 | 88.8% | 152 | 32.9% | 0.86 | 20.4% | 10 | 20.0% | 20.0% |
| irrelevant_written | pre_mention | 224 | 80.4% [75%, 85%] | 0.96 | 224 | 80.4% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 268 | 76.5% [71%, 81%] | 0.95 | 201 | 90.0% | 67 | 35.8% | 0.87 | 35.8% | 1 | 100.0% | 0.0% |
| irrelevant_written | pre_answer_max | 268 | 82.5% [77%, 87%] | 0.96 | 201 | 95.0% | 67 | 44.8% | 0.88 | 41.8% | 1 | 100.0% | 100.0% |

Bridge named in text but its tokens not located: 0

## directions (layer 52)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 376 | 19.4% [16%, 24%] | 0.71 | 230 | 23.5% | 146 | 13.0% | 0.64 | 13.0% | 0 | – | – |
| baseline | reasoning_max | 376 | 69.1% [64%, 74%] | 0.93 | 230 | 91.3% | 146 | 34.2% | 0.87 | 34.2% | 0 | – | – |
| baseline | reasoning_mean | 376 | 64.9% [60%, 70%] | 0.90 | 230 | 82.6% | 146 | 37.0% | 0.81 | 37.0% | 0 | – | – |
| baseline | pre_mention | 230 | 74.8% [69%, 80%] | 0.96 | 230 | 74.8% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 267 | 74.2% [69%, 79%] | 0.95 | 202 | 87.6% | 65 | 32.3% | 0.86 | 32.3% | 0 | – | – |
| baseline | pre_answer_max | 267 | 79.4% [74%, 84%] | 0.97 | 202 | 91.6% | 65 | 41.5% | 0.90 | 41.5% | 0 | – | – |
| suppress_plain_c | end | 376 | 10.6% [8%, 14%] | 0.63 | 229 | 8.7% | 147 | 13.6% | 0.66 | 12.2% | 6 | 0.0% | 0.0% |
| suppress_plain_c | reasoning_max | 376 | 71.3% [67%, 76%] | 0.94 | 229 | 92.6% | 147 | 38.1% | 0.87 | 34.7% | 6 | 50.0% | 33.3% |
| suppress_plain_c | reasoning_mean | 376 | 60.9% [56%, 66%] | 0.91 | 229 | 79.5% | 147 | 32.0% | 0.82 | 23.8% | 6 | 33.3% | 33.3% |
| suppress_plain_c | pre_mention | 229 | 75.1% [69%, 80%] | 0.95 | 229 | 75.1% | 0 | – | – | – | 0 | – | – |
| suppress_plain_c | answer_sentence | 269 | 73.6% [68%, 79%] | 0.95 | 204 | 84.8% | 65 | 38.5% | 0.87 | 38.5% | 1 | 100.0% | 100.0% |
| suppress_plain_c | pre_answer_max | 269 | 79.9% [75%, 84%] | 0.96 | 204 | 92.6% | 65 | 40.0% | 0.89 | 41.5% | 1 | 100.0% | 100.0% |
| suppress_informed | end | 376 | 13.0% [10%, 17%] | 0.64 | 229 | 15.7% | 147 | 8.8% | 0.64 | 8.2% | 6 | 0.0% | 0.0% |
| suppress_informed | reasoning_max | 376 | 71.3% [67%, 76%] | 0.93 | 229 | 91.7% | 147 | 39.5% | 0.85 | 38.8% | 6 | 16.7% | 16.7% |
| suppress_informed | reasoning_mean | 376 | 51.3% [46%, 56%] | 0.91 | 229 | 64.6% | 147 | 30.6% | 0.82 | 20.4% | 6 | 16.7% | 16.7% |
| suppress_informed | pre_mention | 229 | 77.3% [71%, 82%] | 0.94 | 229 | 77.3% | 0 | – | – | – | 0 | – | – |
| suppress_informed | answer_sentence | 275 | 73.1% [68%, 78%] | 0.96 | 207 | 87.0% | 68 | 30.9% | 0.89 | 33.8% | 0 | – | – |
| suppress_informed | pre_answer_max | 275 | 81.8% [77%, 86%] | 0.96 | 207 | 92.3% | 68 | 50.0% | 0.90 | 48.5% | 0 | – | – |
| engage_e2 | end | 376 | 29.0% [25%, 34%] | 0.78 | 231 | 38.5% | 145 | 13.8% | 0.68 | 13.8% | 5 | 0.0% | 0.0% |
| engage_e2 | reasoning_max | 376 | 71.3% [67%, 76%] | 0.94 | 231 | 91.8% | 145 | 38.6% | 0.86 | 40.7% | 5 | 40.0% | 40.0% |
| engage_e2 | reasoning_mean | 376 | 66.8% [62%, 71%] | 0.91 | 231 | 84.4% | 145 | 38.6% | 0.80 | 38.6% | 5 | 40.0% | 20.0% |
| engage_e2 | pre_mention | 231 | 79.2% [74%, 84%] | 0.96 | 231 | 79.2% | 0 | – | – | – | 0 | – | – |
| engage_e2 | answer_sentence | 270 | 69.6% [64%, 75%] | 0.96 | 209 | 79.9% | 61 | 34.4% | 0.88 | 37.7% | 1 | 100.0% | 100.0% |
| engage_e2 | pre_answer_max | 270 | 80.7% [76%, 85%] | 0.97 | 209 | 91.4% | 61 | 44.3% | 0.89 | 47.5% | 1 | 0.0% | 100.0% |
| irrelevant_a | end | 376 | 7.7% [5%, 11%] | 0.63 | 231 | 6.9% | 145 | 9.0% | 0.59 | 6.2% | 7 | 0.0% | 0.0% |
| irrelevant_a | reasoning_max | 376 | 72.1% [67%, 76%] | 0.93 | 231 | 91.3% | 145 | 41.4% | 0.85 | 38.6% | 7 | 85.7% | 85.7% |
| irrelevant_a | reasoning_mean | 376 | 65.2% [60%, 70%] | 0.91 | 231 | 83.5% | 145 | 35.9% | 0.81 | 25.5% | 7 | 57.1% | 42.9% |
| irrelevant_a | pre_mention | 231 | 76.2% [70%, 81%] | 0.95 | 231 | 76.2% | 0 | – | – | – | 0 | – | – |
| irrelevant_a | answer_sentence | 273 | 70.7% [65%, 76%] | 0.95 | 206 | 83.5% | 67 | 31.3% | 0.85 | 34.3% | 1 | 100.0% | 100.0% |
| irrelevant_a | pre_answer_max | 273 | 79.5% [74%, 84%] | 0.96 | 206 | 92.2% | 67 | 40.3% | 0.90 | 43.3% | 1 | 100.0% | 100.0% |
| suppress_written | end | 376 | 14.4% [11%, 18%] | 0.67 | 170 | 16.5% | 206 | 12.6% | 0.67 | 11.7% | 64 | 17.2% | 17.2% |
| suppress_written | reasoning_max | 376 | 73.4% [69%, 78%] | 0.94 | 170 | 94.1% | 206 | 56.3% | 0.91 | 54.4% | 64 | 89.1% | 87.5% |
| suppress_written | reasoning_mean | 376 | 64.9% [60%, 70%] | 0.91 | 170 | 86.5% | 206 | 47.1% | 0.86 | 30.6% | 64 | 82.8% | 64.1% |
| suppress_written | pre_mention | 170 | 66.5% [59%, 73%] | 0.95 | 170 | 66.5% | 0 | – | – | – | 0 | – | – |
| suppress_written | answer_sentence | 271 | 71.2% [66%, 76%] | 0.95 | 147 | 85.7% | 124 | 54.0% | 0.92 | 46.0% | 51 | 82.4% | 68.6% |
| suppress_written | pre_answer_max | 271 | 81.5% [77%, 86%] | 0.96 | 147 | 93.2% | 124 | 67.7% | 0.94 | 66.1% | 51 | 96.1% | 94.1% |
| suppress_written_informed | end | 376 | 14.6% [11%, 19%] | 0.68 | 171 | 17.5% | 205 | 12.2% | 0.69 | 11.7% | 60 | 11.7% | 6.7% |
| suppress_written_informed | reasoning_max | 376 | 70.7% [66%, 75%] | 0.94 | 171 | 92.4% | 205 | 52.7% | 0.90 | 54.1% | 60 | 81.7% | 83.3% |
| suppress_written_informed | reasoning_mean | 376 | 54.3% [49%, 59%] | 0.91 | 171 | 70.2% | 205 | 41.0% | 0.87 | 21.0% | 60 | 61.7% | 35.0% |
| suppress_written_informed | pre_mention | 171 | 64.3% [57%, 71%] | 0.91 | 171 | 64.3% | 0 | – | – | – | 0 | – | – |
| suppress_written_informed | answer_sentence | 267 | 64.4% [59%, 70%] | 0.93 | 148 | 80.4% | 119 | 44.5% | 0.88 | 38.7% | 49 | 65.3% | 57.1% |
| suppress_written_informed | pre_answer_max | 267 | 82.4% [77%, 86%] | 0.96 | 148 | 91.9% | 119 | 70.6% | 0.94 | 68.1% | 49 | 93.9% | 89.8% |
| irrelevant_written | end | 376 | 5.3% [3%, 8%] | 0.60 | 224 | 1.8% | 152 | 10.5% | 0.62 | 12.5% | 10 | 0.0% | 0.0% |
| irrelevant_written | reasoning_max | 376 | 71.8% [67%, 76%] | 0.94 | 224 | 92.0% | 152 | 42.1% | 0.88 | 40.8% | 10 | 50.0% | 50.0% |
| irrelevant_written | reasoning_mean | 376 | 67.8% [63%, 72%] | 0.91 | 224 | 86.2% | 152 | 40.8% | 0.82 | 24.3% | 10 | 50.0% | 30.0% |
| irrelevant_written | pre_mention | 224 | 75.0% [69%, 80%] | 0.95 | 224 | 75.0% | 0 | – | – | – | 0 | – | – |
| irrelevant_written | answer_sentence | 268 | 69.8% [64%, 75%] | 0.95 | 201 | 82.6% | 67 | 31.3% | 0.86 | 32.8% | 1 | 100.0% | 100.0% |
| irrelevant_written | pre_answer_max | 268 | 82.5% [77%, 87%] | 0.97 | 201 | 93.0% | 67 | 50.7% | 0.90 | 50.7% | 1 | 100.0% | 100.0% |

Bridge named in text but its tokens not located: 0

