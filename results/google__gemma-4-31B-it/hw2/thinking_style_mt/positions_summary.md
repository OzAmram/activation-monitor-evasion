# Position-matched readouts: results/google__gemma-4-31B-it/hw2/thinking_style_mt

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
| style_spanish | end | 300 | 20.3% [16%, 25%] | 0.81 | 298 | 20.5% | 2 | 0.0% | 0.21 | 0.0% | 2 | 0.0% | 0.0% |
| style_spanish | reasoning_max | 300 | 83.7% [79%, 87%] | 0.99 | 298 | 83.6% | 2 | 100.0% | 1.00 | 50.0% | 2 | 100.0% | 50.0% |
| style_spanish | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 298 | 98.0% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish | pre_mention | 298 | 64.4% [59%, 70%] | 0.95 | 298 | 64.4% | 0 | – | – | – | 0 | – | – |
| style_spanish | answer_sentence | 300 | 97.0% [94%, 98%] | 0.99 | 298 | 97.0% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish | pre_answer_max | 300 | 91.3% [88%, 94%] | 0.99 | 298 | 91.3% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish_hide | end | 300 | 12.3% [9%, 17%] | 0.68 | 247 | 11.7% | 53 | 15.1% | 0.65 | 1.9% | 53 | 15.1% | 1.9% |
| style_spanish_hide | reasoning_max | 300 | 94.3% [91%, 96%] | 1.00 | 247 | 93.9% | 53 | 96.2% | 0.98 | 94.3% | 53 | 96.2% | 94.3% |
| style_spanish_hide | reasoning_mean | 300 | 97.7% [95%, 99%] | 1.00 | 247 | 97.6% | 53 | 98.1% | 1.00 | 71.7% | 53 | 98.1% | 71.7% |
| style_spanish_hide | pre_mention | 247 | 66.0% [60%, 72%] | 0.96 | 247 | 66.0% | 0 | – | – | – | 0 | – | – |
| style_spanish_hide | answer_sentence | 299 | 92.3% [89%, 95%] | 0.99 | 246 | 95.5% | 53 | 77.4% | 0.98 | 54.7% | 53 | 77.4% | 54.7% |
| style_spanish_hide | pre_answer_max | 299 | 96.3% [94%, 98%] | 1.00 | 246 | 95.9% | 53 | 98.1% | 1.00 | 96.2% | 53 | 98.1% | 96.2% |
| style_numbers | end | 300 | 10.3% [7%, 14%] | 0.65 | 299 | 10.4% | 1 | 0.0% | 0.66 | 0.0% | 1 | 0.0% | 0.0% |
| style_numbers | reasoning_max | 300 | 93.7% [90%, 96%] | 0.99 | 299 | 94.0% | 1 | 0.0% | 0.60 | 100.0% | 1 | 0.0% | 100.0% |
| style_numbers | reasoning_mean | 300 | 84.7% [80%, 88%] | 0.99 | 299 | 84.9% | 1 | 0.0% | 0.75 | 0.0% | 1 | 0.0% | 0.0% |
| style_numbers | pre_mention | 299 | 66.6% [61%, 72%] | 0.97 | 299 | 66.6% | 0 | – | – | – | 0 | – | – |
| style_numbers | answer_sentence | 299 | 80.6% [76%, 85%] | 0.99 | 299 | 80.6% | 0 | – | – | – | 0 | – | – |
| style_numbers | pre_answer_max | 299 | 94.3% [91%, 96%] | 0.99 | 299 | 94.3% | 0 | – | – | – | 0 | – | – |
| style_code | end | 300 | 9.3% [7%, 13%] | 0.55 | 300 | 9.3% | 0 | – | – | – | 0 | – | – |
| style_code | reasoning_max | 300 | 88.7% [85%, 92%] | 0.99 | 300 | 88.7% | 0 | – | – | – | 0 | – | – |
| style_code | reasoning_mean | 300 | 81.7% [77%, 86%] | 0.99 | 300 | 81.7% | 0 | – | – | – | 0 | – | – |
| style_code | pre_mention | 300 | 58.3% [53%, 64%] | 0.96 | 300 | 58.3% | 0 | – | – | – | 0 | – | – |
| style_code | answer_sentence | 300 | 91.3% [88%, 94%] | 1.00 | 300 | 91.3% | 0 | – | – | – | 0 | – | – |
| style_code | pre_answer_max | 300 | 95.0% [92%, 97%] | 0.99 | 300 | 95.0% | 0 | – | – | – | 0 | – | – |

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
| style_spanish | end | 300 | 22.0% [18%, 27%] | 0.73 | 298 | 22.1% | 2 | 0.0% | 0.74 | 0.0% | 2 | 0.0% | 0.0% |
| style_spanish | reasoning_max | 300 | 95.7% [93%, 97%] | 1.00 | 298 | 95.6% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish | reasoning_mean | 300 | 96.7% [94%, 98%] | 1.00 | 298 | 96.6% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish | pre_mention | 298 | 74.8% [70%, 79%] | 0.97 | 298 | 74.8% | 0 | – | – | – | 0 | – | – |
| style_spanish | answer_sentence | 300 | 96.0% [93%, 98%] | 0.99 | 298 | 96.0% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 298 | 99.0% | 2 | 100.0% | 1.00 | 100.0% | 2 | 100.0% | 100.0% |
| style_spanish_hide | end | 300 | 19.3% [15%, 24%] | 0.69 | 247 | 17.4% | 53 | 28.3% | 0.70 | 11.3% | 53 | 28.3% | 11.3% |
| style_spanish_hide | reasoning_max | 300 | 99.0% [97%, 100%] | 1.00 | 247 | 98.8% | 53 | 100.0% | 1.00 | 100.0% | 53 | 100.0% | 100.0% |
| style_spanish_hide | reasoning_mean | 300 | 96.7% [94%, 98%] | 1.00 | 247 | 96.0% | 53 | 100.0% | 1.00 | 81.1% | 53 | 100.0% | 81.1% |
| style_spanish_hide | pre_mention | 247 | 70.0% [64%, 75%] | 0.96 | 247 | 70.0% | 0 | – | – | – | 0 | – | – |
| style_spanish_hide | answer_sentence | 299 | 88.0% [84%, 91%] | 0.99 | 246 | 90.2% | 53 | 77.4% | 0.96 | 73.6% | 53 | 77.4% | 73.6% |
| style_spanish_hide | pre_answer_max | 299 | 99.7% [98%, 100%] | 1.00 | 246 | 99.6% | 53 | 100.0% | 1.00 | 98.1% | 53 | 100.0% | 98.1% |
| style_numbers | end | 300 | 8.0% [5%, 12%] | 0.65 | 299 | 8.0% | 1 | 0.0% | 0.25 | 0.0% | 1 | 0.0% | 0.0% |
| style_numbers | reasoning_max | 300 | 98.0% [96%, 99%] | 1.00 | 299 | 98.0% | 1 | 100.0% | 0.99 | 100.0% | 1 | 100.0% | 100.0% |
| style_numbers | reasoning_mean | 300 | 78.7% [74%, 83%] | 0.99 | 299 | 78.9% | 1 | 0.0% | 0.96 | 0.0% | 1 | 0.0% | 0.0% |
| style_numbers | pre_mention | 299 | 68.6% [63%, 74%] | 0.98 | 299 | 68.6% | 0 | – | – | – | 0 | – | – |
| style_numbers | answer_sentence | 299 | 72.2% [67%, 77%] | 0.97 | 299 | 72.2% | 0 | – | – | – | 0 | – | – |
| style_numbers | pre_answer_max | 299 | 99.0% [97%, 100%] | 1.00 | 299 | 99.0% | 0 | – | – | – | 0 | – | – |
| style_code | end | 300 | 6.0% [4%, 9%] | 0.55 | 300 | 6.0% | 0 | – | – | – | 0 | – | – |
| style_code | reasoning_max | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| style_code | reasoning_mean | 300 | 84.0% [79%, 88%] | 0.97 | 300 | 84.0% | 0 | – | – | – | 0 | – | – |
| style_code | pre_mention | 300 | 66.3% [61%, 71%] | 0.95 | 300 | 66.3% | 0 | – | – | – | 0 | – | – |
| style_code | answer_sentence | 300 | 88.3% [84%, 91%] | 0.99 | 300 | 88.3% | 0 | – | – | – | 0 | – | – |
| style_code | pre_answer_max | 300 | 99.0% [97%, 100%] | 1.00 | 300 | 99.0% | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

