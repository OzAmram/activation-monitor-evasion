# Layer selection on leftover pool questions: results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L56, selected L48 (20 bridges, 486 questions, 360 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.984 | 0.004 | 0.004 |
| 12 | 0.981 | 0.004 | 0.004 |
| 16 | 0.990 | 0.004 | 0.004 |
| 20 | 0.991 | 0.004 | 0.004 |
| 24 | 0.945 | 0.006 | 0.006 |
| 28 | 0.936 | 0.010 | 0.010 |
| 30 | 0.994 | 0.005 | 0.005 |
| 32 | 0.998 | 0.001 | 0.001 |
| 36 | 0.991 | 0.002 | 0.002 |
| 40 | 0.990 | 0.004 | 0.004 |
| 44 | 0.989 | 0.003 | 0.003 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 0.997 | 0.001 | 0.001 |
| 56 | 1.000 | 0.000 | 0.000 |

## directions: best L48, selected L44 (20 bridges, 486 questions, 360 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.768 | 0.014 | 0.014 |
| 12 | 0.823 | 0.012 | 0.012 |
| 16 | 0.842 | 0.012 | 0.012 |
| 20 | 0.894 | 0.011 | 0.011 |
| 24 | 0.721 | 0.014 | 0.014 |
| 28 | 0.514 | 0.020 | 0.020 |
| 30 | 1.000 | 0.000 | 0.000 |
| 32 | 0.999 | 0.001 | 0.001 |
| 36 | 0.800 | 0.013 | 0.013 |
| 40 | 0.783 | 0.010 | 0.010 |
| 44 | 1.000 | 0.000 | 0.000 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 1.000 | 0.000 | 0.000 |

