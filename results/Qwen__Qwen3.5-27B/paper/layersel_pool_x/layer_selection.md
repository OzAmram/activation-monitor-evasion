# Layer selection on leftover pool questions: results/Qwen__Qwen3.5-27B/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L60, selected L52 (21 bridges, 486 questions, 290 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.924 | 0.009 | 0.009 |
| 12 | 0.942 | 0.009 | 0.009 |
| 16 | 0.943 | 0.013 | 0.013 |
| 20 | 0.980 | 0.006 | 0.006 |
| 24 | 0.936 | 0.020 | 0.020 |
| 28 | 0.960 | 0.009 | 0.008 |
| 32 | 0.960 | 0.008 | 0.008 |
| 36 | 0.969 | 0.007 | 0.007 |
| 40 | 0.989 | 0.005 | 0.005 |
| 44 | 0.955 | 0.008 | 0.008 |
| 48 | 0.983 | 0.005 | 0.005 |
| 52 | 0.998 | 0.001 | 0.001 |
| 56 | 0.996 | 0.002 | 0.001 |
| 60 | 0.999 | 0.001 | 0.000 |

## directions: best L24, selected L24 (21 bridges, 486 questions, 290 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.910 | 0.014 | 0.014 |
| 12 | 0.711 | 0.019 | 0.019 |
| 16 | 0.842 | 0.019 | 0.019 |
| 20 | 0.996 | 0.001 | 0.001 |
| 24 | 0.998 | 0.001 | 0.000 |
| 28 | 0.988 | 0.004 | 0.004 |
| 32 | 0.947 | 0.010 | 0.009 |
| 36 | 0.991 | 0.004 | 0.004 |
| 40 | 0.939 | 0.009 | 0.009 |
| 44 | 0.779 | 0.013 | 0.013 |
| 48 | 0.900 | 0.011 | 0.011 |
| 52 | 0.971 | 0.005 | 0.004 |
| 56 | 0.987 | 0.003 | 0.003 |
| 60 | 0.909 | 0.009 | 0.009 |

