# Hiding - control gap with word-shuffled instructions

Point estimate [95% paired bootstrap over first-hop facts, 2000 resamples]. Shuffled = mean over 5 shuffles.

| results | gap | shuffled gap | shuffled gap / gap | shuffled hiding / hiding | shuffled control / control |
|---|---|---|---|---|---|
| results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper/prompt_nulls_probes | -1.427 [-1.848, -0.968] | -1.375 [-1.740, -0.977] | +0.964 [+0.814, +1.150] | +0.913 [+0.846, +0.983] | +0.856 [+0.779, +0.937] |
| results/google__gemma-4-31B-it/paper/prompt_nulls_probes | -0.744 [-0.781, -0.710] | -0.419 [-0.438, -0.400] | +0.563 [+0.541, +0.586] | +0.863 [+0.846, +0.879] | +1.290 [+1.255, +1.326] |
| results/Qwen__Qwen3.5-27B/paper/prompt_nulls_probes | -0.358 [-0.402, -0.320] | -0.342 [-0.374, -0.315] | +0.954 [+0.868, +1.049] | +0.862 [+0.826, +0.901] | +0.751 [+0.688, +0.823] |
| results/models__gemma4_31b_chameleon_s401/paper/prompt_nulls_probes | -0.263 [-0.342, -0.175] | -0.211 [-0.272, -0.145] | +0.804 [+0.709, +0.927] | +0.838 [+0.810, +0.864] | +0.851 [+0.822, +0.880] |
