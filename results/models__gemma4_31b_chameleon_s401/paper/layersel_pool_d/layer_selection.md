# Layer selection on leftover pool questions: results/models__gemma4_31b_chameleon_s401/paper/layersel_pool_d

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L56, selected L44 (21 bridges, 486 questions, 382 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.988 | 0.002 | 0.002 |
| 12 | 0.989 | 0.004 | 0.004 |
| 16 | 0.987 | 0.004 | 0.004 |
| 17 | 0.998 | 0.001 | 0.001 |
| 20 | 0.994 | 0.002 | 0.002 |
| 24 | 0.986 | 0.003 | 0.003 |
| 28 | 0.949 | 0.009 | 0.009 |
| 32 | 1.000 | 0.000 | 0.000 |
| 36 | 0.998 | 0.001 | 0.001 |
| 40 | 0.993 | 0.003 | 0.003 |
| 44 | 1.000 | 0.000 | 0.000 |
| 48 | 0.997 | 0.002 | 0.002 |
| 52 | 0.996 | 0.001 | 0.001 |
| 56 | 1.000 | 0.000 | 0.000 |

## directions: best L52, selected L52 (21 bridges, 486 questions, 382 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.786 | 0.014 | 0.014 |
| 12 | 0.803 | 0.013 | 0.013 |
| 16 | 0.882 | 0.010 | 0.010 |
| 17 | 0.896 | 0.010 | 0.010 |
| 20 | 0.876 | 0.011 | 0.011 |
| 24 | 0.725 | 0.015 | 0.015 |
| 28 | 0.525 | 0.016 | 0.016 |
| 32 | 0.884 | 0.011 | 0.011 |
| 36 | 0.688 | 0.021 | 0.021 |
| 40 | 0.831 | 0.015 | 0.015 |
| 44 | 0.984 | 0.004 | 0.004 |
| 48 | 0.987 | 0.003 | 0.003 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 0.999 | 0.000 | 0.000 |

