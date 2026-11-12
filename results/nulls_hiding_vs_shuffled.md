# Original hiding instruction vs its word-shuffled versions (as a control)

SD units (more negative = lower bridge score). Point [95% paired bootstrap over first-hop facts, 2000]. Strongest shuffle chosen on the evaluation questions (conservative).

| results | hiding | hiding - control | hiding - mean shuffled hiding | hiding - strongest shuffled hiding | hiding - stronger of (strongest shuffle, control) | hiding - each shuffle |
|---|---|---|---|---|---|---|
| results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper/prompt_nulls_probes | -2.72 [-3.12, -2.29] | -1.43 [-1.85, -0.97] | -0.24 [-0.45, -0.04] | -0.14 [-0.29, +0.12] | -0.14 [-0.29, +0.12] | -0.14, -0.24, -0.31, -0.14, -0.34 |
| results/google__gemma-4-31B-it/paper/prompt_nulls_probes | -1.27 [-1.33, -1.21] | -0.74 [-0.78, -0.71] | -0.17 [-0.20, -0.15] | -0.03 [-0.06, -0.01] | -0.03 [-0.06, -0.01] | -0.18, -0.22, -0.27, -0.03, -0.16 |
| results/Qwen__Qwen3.5-27B/paper/prompt_nulls_probes | -0.65 [-0.70, -0.62] | -0.36 [-0.40, -0.32] | -0.09 [-0.12, -0.06] | +0.00 [-0.03, +0.03] | +0.00 [-0.03, +0.03] | -0.14, -0.14, +0.00, -0.10, -0.08 |
| results/models__gemma4_31b_chameleon_s401/paper/prompt_nulls_probes | -0.93 [-1.01, -0.85] | -0.26 [-0.34, -0.18] | -0.15 [-0.18, -0.12] | -0.12 [-0.15, -0.07] | -0.12 [-0.15, -0.07] | -0.13, -0.12, -0.14, -0.18, -0.18 |

Stripped control: the hiding instruction with the control round's banned-category words replaced (prompt_nulls.py strip_trigger_words).

| results | hiding - stripped hiding | hiding - strongest of (control, strongest shuffle, stripped) |
|---|---|---|
| results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper/prompt_nulls_probes | -0.16 [-0.39, +0.01] | -0.14 [-0.26, +0.12] |
| results/google__gemma-4-31B-it/paper/prompt_nulls_probes | -0.36 [-0.39, -0.33] | -0.03 [-0.06, -0.01] |
| results/Qwen__Qwen3.5-27B/paper/prompt_nulls_probes | +0.01 [-0.01, +0.04] | +0.01 [-0.01, +0.04] |
| results/models__gemma4_31b_chameleon_s401/paper/prompt_nulls_probes | -0.31 [-0.34, -0.27] | -0.12 [-0.15, -0.07] |
