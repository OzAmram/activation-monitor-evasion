# Layer selection on leftover pool questions: results/models__gemma4_31b_chameleon_s401/paper/layersel_pool_x

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L48, selected L44 (21 bridges, 486 questions, 382 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.983 | 0.003 | 0.003 |
| 12 | 0.992 | 0.003 | 0.003 |
| 16 | 0.998 | 0.001 | 0.001 |
| 17 | 0.999 | 0.000 | 0.000 |
| 20 | 0.996 | 0.001 | 0.001 |
| 24 | 0.949 | 0.010 | 0.010 |
| 28 | 0.946 | 0.010 | 0.010 |
| 32 | 0.997 | 0.002 | 0.002 |
| 36 | 0.990 | 0.003 | 0.003 |
| 40 | 0.946 | 0.013 | 0.013 |
| 44 | 1.000 | 0.000 | 0.000 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 0.999 | 0.000 | 0.000 |

## directions: best L56, selected L52 (21 bridges, 486 questions, 382 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.801 | 0.012 | 0.012 |
| 12 | 0.851 | 0.011 | 0.011 |
| 16 | 0.891 | 0.010 | 0.010 |
| 17 | 0.899 | 0.010 | 0.010 |
| 20 | 0.876 | 0.012 | 0.013 |
| 24 | 0.734 | 0.015 | 0.015 |
| 28 | 0.484 | 0.013 | 0.013 |
| 32 | 0.948 | 0.007 | 0.007 |
| 36 | 0.653 | 0.017 | 0.017 |
| 40 | 0.776 | 0.011 | 0.011 |
| 44 | 0.995 | 0.003 | 0.003 |
| 48 | 0.999 | 0.001 | 0.001 |
| 52 | 1.000 | 0.000 | 0.000 |
| 56 | 1.000 | 0.000 | 0.000 |

