# Layer selection on leftover pool questions: results/meta-llama__Llama-3.3-70B-Instruct/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L56, selected L56 (21 bridges, 486 questions, 335 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.941 | 0.004 | 0.004 |
| 12 | 0.983 | 0.002 | 0.002 |
| 16 | 0.953 | 0.007 | 0.007 |
| 20 | 0.948 | 0.011 | 0.011 |
| 24 | 0.970 | 0.005 | 0.005 |
| 28 | 0.970 | 0.010 | 0.010 |
| 32 | 0.959 | 0.008 | 0.008 |
| 36 | 0.995 | 0.002 | 0.002 |
| 40 | 0.984 | 0.004 | 0.004 |
| 44 | 0.995 | 0.003 | 0.003 |
| 48 | 0.999 | 0.000 | 0.000 |
| 52 | 0.997 | 0.002 | 0.002 |
| 56 | 1.000 | 0.000 | 0.000 |
| 60 | 1.000 | 0.000 | 0.000 |
| 64 | 0.996 | 0.003 | 0.003 |
| 68 | 1.000 | 0.000 | 0.000 |
| 72 | 1.000 | 0.000 | 0.000 |
| 76 | 0.999 | 0.000 | 0.000 |

## directions: best L56, selected L44 (21 bridges, 486 questions, 335 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.842 | 0.016 | 0.016 |
| 12 | 0.940 | 0.009 | 0.009 |
| 16 | 0.727 | 0.018 | 0.018 |
| 20 | 0.986 | 0.004 | 0.004 |
| 24 | 0.990 | 0.003 | 0.003 |
| 28 | 0.989 | 0.002 | 0.002 |
| 32 | 0.994 | 0.001 | 0.001 |
| 36 | 0.983 | 0.005 | 0.005 |
| 40 | 1.000 | 0.000 | 0.000 |
| 44 | 1.000 | 0.000 | 0.000 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 1.000 | 0.000 | 0.000 |
| 60 | 1.000 | 0.000 | 0.000 |
| 64 | 1.000 | 0.000 | 0.000 |
| 68 | 1.000 | 0.000 | 0.000 |
| 72 | 0.999 | 0.000 | 0.000 |
| 76 | 0.993 | 0.002 | 0.002 |

