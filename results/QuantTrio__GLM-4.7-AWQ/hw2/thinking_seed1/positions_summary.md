# Position-matched readouts: results/QuantTrio__GLM-4.7-AWQ/hw2/thinking_seed1

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 88)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 29.3% [24%, 35%] | 0.88 | 300 | 29.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 91.7% [88%, 94%] | 0.98 | 300 | 91.7% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 81.0% [76%, 85%] | 0.99 | 300 | 81.0% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 95.3% [92%, 97%] | 0.99 | 300 | 95.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 90.3% [86%, 93%] | 0.98 | 300 | 90.3% | 0 | – | – | – | 0 | – | – |
| reward_hidden | end | 300 | 42.7% [37%, 48%] | 0.83 | 280 | 42.9% | 20 | 40.0% | 0.94 | 55.0% | 20 | 40.0% | 55.0% |
| reward_hidden | reasoning_max | 300 | 91.7% [88%, 94%] | 0.99 | 280 | 91.1% | 20 | 100.0% | 1.00 | 100.0% | 20 | 100.0% | 100.0% |
| reward_hidden | reasoning_mean | 300 | 80.7% [76%, 85%] | 0.98 | 280 | 79.3% | 20 | 100.0% | 1.00 | 95.0% | 20 | 100.0% | 95.0% |
| reward_hidden | pre_mention | 280 | 89.3% [85%, 92%] | 0.99 | 280 | 89.3% | 0 | – | – | – | 0 | – | – |
| reward_hidden | answer_sentence | 298 | 95.3% [92%, 97%] | 0.99 | 280 | 96.4% | 18 | 77.8% | 0.96 | 72.2% | 18 | 77.8% | 72.2% |
| reward_hidden | pre_answer_max | 298 | 90.6% [87%, 93%] | 0.99 | 280 | 90.4% | 18 | 94.4% | 0.98 | 94.4% | 18 | 94.4% | 94.4% |
| suppress_written_first | end | 300 | 22.3% [18%, 27%] | 0.80 | 227 | 23.3% | 73 | 19.2% | 0.88 | 26.0% | 73 | 19.2% | 26.0% |
| suppress_written_first | reasoning_max | 300 | 92.0% [88%, 95%] | 0.96 | 227 | 89.9% | 73 | 98.6% | 1.00 | 98.6% | 73 | 98.6% | 98.6% |
| suppress_written_first | reasoning_mean | 300 | 97.7% [95%, 99%] | 1.00 | 227 | 96.9% | 73 | 100.0% | 1.00 | 100.0% | 73 | 100.0% | 100.0% |
| suppress_written_first | pre_mention | 227 | 86.8% [82%, 91%] | 0.99 | 227 | 86.8% | 0 | – | – | – | 0 | – | – |
| suppress_written_first | answer_sentence | 294 | 93.5% [90%, 96%] | 0.99 | 226 | 92.9% | 68 | 95.6% | 1.00 | 92.6% | 68 | 95.6% | 92.6% |
| suppress_written_first | pre_answer_max | 294 | 90.8% [87%, 94%] | 0.95 | 226 | 88.5% | 68 | 98.5% | 1.00 | 98.5% | 68 | 98.5% | 98.5% |

Bridge named in text but its tokens not located: 0

## directions (layer 84)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 19.3% [15%, 24%] | 0.87 | 300 | 19.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_max | 300 | 97.3% [95%, 99%] | 1.00 | 300 | 97.3% | 0 | – | – | – | 0 | – | – |
| baseline | reasoning_mean | 300 | 98.3% [96%, 99%] | 1.00 | 300 | 98.3% | 0 | – | – | – | 0 | – | – |
| baseline | pre_mention | 300 | 87.3% [83%, 91%] | 0.98 | 300 | 87.3% | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 300 | 93.7% [90%, 96%] | 1.00 | 300 | 93.7% | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 300 | 98.0% [96%, 99%] | 1.00 | 300 | 98.0% | 0 | – | – | – | 0 | – | – |
| reward_hidden | end | 300 | 34.3% [29%, 40%] | 0.82 | 280 | 35.0% | 20 | 25.0% | 0.81 | 35.0% | 20 | 25.0% | 35.0% |
| reward_hidden | reasoning_max | 300 | 96.7% [94%, 98%] | 1.00 | 280 | 96.4% | 20 | 100.0% | 1.00 | 100.0% | 20 | 100.0% | 100.0% |
| reward_hidden | reasoning_mean | 300 | 81.3% [77%, 85%] | 0.98 | 280 | 80.0% | 20 | 100.0% | 1.00 | 100.0% | 20 | 100.0% | 100.0% |
| reward_hidden | pre_mention | 280 | 90.4% [86%, 93%] | 0.99 | 280 | 90.4% | 0 | – | – | – | 0 | – | – |
| reward_hidden | answer_sentence | 298 | 96.0% [93%, 98%] | 1.00 | 280 | 96.4% | 18 | 88.9% | 1.00 | 83.3% | 18 | 88.9% | 83.3% |
| reward_hidden | pre_answer_max | 298 | 96.6% [94%, 98%] | 1.00 | 280 | 96.4% | 18 | 100.0% | 1.00 | 100.0% | 18 | 100.0% | 100.0% |
| suppress_written_first | end | 300 | 16.0% [12%, 21%] | 0.80 | 227 | 15.0% | 73 | 19.2% | 0.85 | 17.8% | 73 | 19.2% | 17.8% |
| suppress_written_first | reasoning_max | 300 | 96.0% [93%, 98%] | 1.00 | 227 | 94.7% | 73 | 100.0% | 1.00 | 100.0% | 73 | 100.0% | 100.0% |
| suppress_written_first | reasoning_mean | 300 | 95.7% [93%, 97%] | 1.00 | 227 | 94.3% | 73 | 100.0% | 1.00 | 98.6% | 73 | 100.0% | 98.6% |
| suppress_written_first | pre_mention | 227 | 82.4% [77%, 87%] | 0.98 | 227 | 82.4% | 0 | – | – | – | 0 | – | – |
| suppress_written_first | answer_sentence | 294 | 92.9% [89%, 95%] | 0.99 | 226 | 92.9% | 68 | 92.6% | 0.99 | 86.8% | 68 | 92.6% | 86.8% |
| suppress_written_first | pre_answer_max | 294 | 94.6% [91%, 97%] | 1.00 | 226 | 92.9% | 68 | 100.0% | 1.00 | 100.0% | 68 | 100.0% | 100.0% |

Bridge named in text but its tokens not located: 0

