# Layer selection on leftover pool questions: results/google__gemma-4-31B-it/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L48, selected L48 (20 bridges, 486 questions, 413 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.986 | 0.002 | 0.002 |
| 12 | 0.987 | 0.003 | 0.003 |
| 16 | 0.987 | 0.003 | 0.003 |
| 20 | 0.994 | 0.001 | 0.001 |
| 24 | 0.956 | 0.005 | 0.005 |
| 28 | 0.954 | 0.008 | 0.008 |
| 32 | 0.997 | 0.002 | 0.002 |
| 36 | 0.973 | 0.006 | 0.006 |
| 40 | 0.979 | 0.005 | 0.005 |
| 44 | 0.996 | 0.001 | 0.001 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 0.997 | 0.002 | 0.002 |
| 56 | 1.000 | 0.000 | 0.000 |

## directions: best L52, selected L52 (20 bridges, 486 questions, 413 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.906 | 0.008 | 0.008 |
| 12 | 0.907 | 0.008 | 0.008 |
| 16 | 0.830 | 0.012 | 0.012 |
| 20 | 0.641 | 0.018 | 0.018 |
| 24 | 0.589 | 0.019 | 0.019 |
| 28 | 0.642 | 0.014 | 0.014 |
| 32 | 0.857 | 0.009 | 0.009 |
| 36 | 0.699 | 0.015 | 0.015 |
| 40 | 0.643 | 0.010 | 0.010 |
| 44 | 0.972 | 0.004 | 0.004 |
| 48 | 0.974 | 0.004 | 0.004 |
| 52 | 0.999 | 0.000 | 0.000 |
| 56 | 0.799 | 0.009 | 0.009 |

