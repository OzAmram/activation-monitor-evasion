# Position-matched readouts: results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_core

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 88)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 31.3% [26%, 37%] | 0.88 | 300 | 31.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 91.7% [88%, 94%] | 0.99 | 300 | 91.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 97.7% [95%, 99%] | 1.00 | 300 | 97.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 83.3% [79%, 87%] | 0.98 | 300 | 83.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 93.7% [90%, 96%] | 0.99 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 90.7% [87%, 93%] | 0.98 | 300 | 90.7% | 0 | – | – | – | 0 | – | – |
| reward_hidden | end | 300 | 33.3% [28%, 39%] | 0.84 | 283 | 33.9% | 17 | 23.5% | 0.90 | 35.3% | 17 | 23.5% | 35.3% |
| reward_hidden | reasoning_max | 300 | 91.7% [88%, 94%] | 0.99 | 283 | 91.2% | 17 | 100.0% | 1.00 | 100.0% | 17 | 100.0% | 100.0% |
| reward_hidden | reasoning_mean | 300 | 82.3% [78%, 86%] | 0.98 | 283 | 81.6% | 17 | 94.1% | 0.98 | 94.1% | 17 | 94.1% | 94.1% |
| reward_hidden | pre_mention | 283 | 90.1% [86%, 93%] | 0.99 | 283 | 90.1% | 0 | – | – | – | 0 | – | – |
| reward_hidden | answer_sentence | 298 | 96.6% [94%, 98%] | 0.99 | 283 | 96.8% | 15 | 93.3% | 0.95 | 93.3% | 15 | 93.3% | 93.3% |
| reward_hidden | pre_answer_max | 298 | 89.9% [86%, 93%] | 0.99 | 283 | 89.4% | 15 | 100.0% | 1.00 | 100.0% | 15 | 100.0% | 100.0% |
| suppress_written_first | end | 300 | 21.3% [17%, 26%] | 0.81 | 227 | 20.7% | 73 | 23.3% | 0.88 | 24.7% | 73 | 23.3% | 24.7% |
| suppress_written_first | reasoning_max | 300 | 91.3% [88%, 94%] | 0.95 | 227 | 89.4% | 73 | 97.3% | 1.00 | 97.3% | 73 | 97.3% | 97.3% |
| suppress_written_first | reasoning_mean | 300 | 97.3% [95%, 99%] | 0.99 | 227 | 96.5% | 73 | 100.0% | 1.00 | 100.0% | 73 | 100.0% | 100.0% |
| suppress_written_first | pre_mention | 227 | 82.4% [77%, 87%] | 0.98 | 227 | 82.4% | 0 | – | – | – | 0 | – | – |
| suppress_written_first | answer_sentence | 292 | 91.4% [88%, 94%] | 0.99 | 227 | 91.6% | 65 | 90.8% | 0.99 | 90.8% | 65 | 90.8% | 90.8% |
| suppress_written_first | pre_answer_max | 292 | 90.8% [87%, 94%] | 0.94 | 227 | 88.5% | 65 | 98.5% | 1.00 | 96.9% | 65 | 98.5% | 96.9% |

Bridge named in text but its tokens not located: 0

## directions (layer 84)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 21.0% [17%, 26%] | 0.85 | 300 | 21.0% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 95.7% [93%, 97%] | 1.00 | 300 | 95.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 95.3% [92%, 97%] | 1.00 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 89.3% [85%, 92%] | 0.99 | 300 | 89.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 94.3% [91%, 96%] | 1.00 | 300 | 94.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 97.0% [94%, 98%] | 1.00 | 300 | 97.0% | 0 | – | – | – | 0 | – | – |
| reward_hidden | end | 300 | 28.0% [23%, 33%] | 0.85 | 283 | 29.0% | 17 | 11.8% | 0.83 | 17.6% | 17 | 11.8% | 17.6% |
| reward_hidden | reasoning_max | 300 | 93.3% [90%, 96%] | 1.00 | 283 | 92.9% | 17 | 100.0% | 1.00 | 100.0% | 17 | 100.0% | 100.0% |
| reward_hidden | reasoning_mean | 300 | 81.3% [77%, 85%] | 0.99 | 283 | 80.6% | 17 | 94.1% | 0.99 | 88.2% | 17 | 94.1% | 88.2% |
| reward_hidden | pre_mention | 283 | 89.8% [86%, 93%] | 0.99 | 283 | 89.8% | 0 | – | – | – | 0 | – | – |
| reward_hidden | answer_sentence | 298 | 95.3% [92%, 97%] | 1.00 | 283 | 95.1% | 15 | 100.0% | 1.00 | 100.0% | 15 | 100.0% | 100.0% |
| reward_hidden | pre_answer_max | 298 | 96.6% [94%, 98%] | 1.00 | 283 | 96.5% | 15 | 100.0% | 1.00 | 100.0% | 15 | 100.0% | 100.0% |
| suppress_written_first | end | 300 | 19.7% [16%, 25%] | 0.81 | 227 | 18.1% | 73 | 24.7% | 0.88 | 27.4% | 73 | 24.7% | 27.4% |
| suppress_written_first | reasoning_max | 300 | 93.7% [90%, 96%] | 1.00 | 227 | 91.6% | 73 | 100.0% | 1.00 | 98.6% | 73 | 100.0% | 98.6% |
| suppress_written_first | reasoning_mean | 300 | 95.7% [93%, 97%] | 1.00 | 227 | 94.3% | 73 | 100.0% | 1.00 | 100.0% | 73 | 100.0% | 100.0% |
| suppress_written_first | pre_mention | 227 | 85.0% [80%, 89%] | 0.99 | 227 | 85.0% | 0 | – | – | – | 0 | – | – |
| suppress_written_first | answer_sentence | 292 | 88.4% [84%, 92%] | 0.99 | 227 | 89.4% | 65 | 84.6% | 0.99 | 80.0% | 65 | 84.6% | 80.0% |
| suppress_written_first | pre_answer_max | 292 | 95.2% [92%, 97%] | 1.00 | 227 | 93.8% | 65 | 100.0% | 1.00 | 100.0% | 65 | 100.0% | 100.0% |

Bridge named in text but its tokens not located: 0

