# Layer selection on leftover pool questions: results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L56, selected L48 (20 bridges, 486 questions, 384 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.989 | 0.002 | 0.002 |
| 12 | 0.996 | 0.001 | 0.001 |
| 16 | 0.992 | 0.002 | 0.002 |
| 17 | 0.992 | 0.002 | 0.002 |
| 20 | 0.996 | 0.001 | 0.001 |
| 24 | 0.987 | 0.002 | 0.002 |
| 28 | 0.977 | 0.004 | 0.004 |
| 32 | 0.998 | 0.001 | 0.001 |
| 36 | 0.991 | 0.003 | 0.003 |
| 40 | 0.936 | 0.007 | 0.007 |
| 44 | 0.989 | 0.002 | 0.002 |
| 48 | 0.998 | 0.002 | 0.002 |
| 52 | 0.970 | 0.003 | 0.003 |
| 56 | 1.000 | 0.000 | 0.000 |

## directions: best L56, selected L56 (20 bridges, 486 questions, 384 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.808 | 0.012 | 0.012 |
| 12 | 0.838 | 0.011 | 0.011 |
| 16 | 0.910 | 0.008 | 0.008 |
| 17 | 0.935 | 0.007 | 0.007 |
| 20 | 0.957 | 0.006 | 0.006 |
| 24 | 0.720 | 0.023 | 0.023 |
| 28 | 0.557 | 0.017 | 0.017 |
| 32 | 0.966 | 0.007 | 0.007 |
| 36 | 0.585 | 0.021 | 0.021 |
| 40 | 0.777 | 0.010 | 0.010 |
| 44 | 0.999 | 0.001 | 0.001 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 1.000 | 0.000 | 0.000 |

