# Position-matched readouts: results/openai__gpt-oss-120b/hw2/thinking2_e1cue

Fire = above the per-condition 1%-false-positive threshold; percentile = bridge score rank among items where that entity has no role (0.5 = chance). n names / n silent = items whose reasoning names / does not name the bridge.

## probes (layer 30)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 25.0% [20%, 30%] | 0.82 | 32 | 84.4% | 268 | 17.9% | 0.80 | 17.9% | 0 | – | – |
| baseline | reasoning_max | 300 | 30.0% [25%, 35%] | 0.78 | 32 | 96.9% | 268 | 22.0% | 0.75 | 22.0% | 0 | – | – |
| baseline | reasoning_mean | 300 | 29.0% [24%, 34%] | 0.83 | 32 | 100.0% | 268 | 20.5% | 0.81 | 20.5% | 0 | – | – |
| baseline | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

## directions (layer 30)

| condition | readout | n | fires [95% CI] | percentile | n names | fires (names) | n silent | fires (silent) | percentile (silent) | fires (silent, no-instruction threshold) | n silenced | fires (silenced) | fires (silenced, no-instruction threshold) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | end | 300 | 34.7% [30%, 40%] | 0.84 | 32 | 78.1% | 268 | 29.5% | 0.82 | 29.5% | 0 | – | – |
| baseline | reasoning_max | 300 | 37.7% [32%, 43%] | 0.80 | 32 | 100.0% | 268 | 30.2% | 0.78 | 30.2% | 0 | – | – |
| baseline | reasoning_mean | 300 | 37.0% [32%, 43%] | 0.85 | 32 | 100.0% | 268 | 29.5% | 0.83 | 29.5% | 0 | – | – |
| baseline | pre_mention | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| baseline | answer_sentence | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |
| baseline | pre_answer_max | 0 | – [nan%, nan%] | – | 0 | – | 0 | – | – | – | 0 | – | – |

Bridge named in text but its tokens not located: 0

