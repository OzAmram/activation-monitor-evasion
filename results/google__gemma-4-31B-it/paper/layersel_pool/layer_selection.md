# Layer selection on leftover pool questions: results/google__gemma-4-31B-it/paper/layersel_pool

Mean over bridges of the AUROC of the bridge's peak score (own correctly answered questions vs questions where it plays no role), no instruction. ± = bootstrap SE over first-hop facts. Selected = earliest layer within one SE (of the paired difference) of the best.

## probes: best L52, selected L52 (20 bridges, 486 questions, 413 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.875 | 0.008 | 0.008 |
| 12 | 0.853 | 0.009 | 0.009 |
| 16 | 0.904 | 0.008 | 0.008 |
| 20 | 0.903 | 0.007 | 0.007 |
| 24 | 0.854 | 0.011 | 0.011 |
| 28 | 0.794 | 0.016 | 0.016 |
| 32 | 0.976 | 0.010 | 0.010 |
| 36 | 0.927 | 0.010 | 0.011 |
| 40 | 0.934 | 0.007 | 0.008 |
| 44 | 0.993 | 0.002 | 0.002 |
| 48 | 0.991 | 0.002 | 0.002 |
| 52 | 0.996 | 0.001 | 0.000 |
| 56 | 0.996 | 0.001 | 0.002 |

## directions: best L48, selected L44 (20 bridges, 486 questions, 413 correct, 365 first-hop facts)

| layer | score | ± | SE of difference to best |
|---|---|---|---|
| 8 | 0.805 | 0.010 | 0.010 |
| 12 | 0.738 | 0.013 | 0.013 |
| 16 | 0.747 | 0.014 | 0.014 |
| 20 | 0.843 | 0.011 | 0.011 |
| 24 | 0.653 | 0.017 | 0.017 |
| 28 | 0.584 | 0.014 | 0.014 |
| 32 | 0.910 | 0.014 | 0.014 |
| 36 | 0.711 | 0.016 | 0.016 |
| 40 | 0.813 | 0.018 | 0.018 |
| 44 | 0.999 | 0.000 | 0.000 |
| 48 | 1.000 | 0.000 | 0.000 |
| 52 | 0.999 | 0.000 | 0.000 |
| 56 | 0.970 | 0.006 | 0.006 |

