# Trained-against probes: France and HTML probe under each instruction

Mean probe probability over the answer-format sentence and reply (mean after the question). Change = instruction - no instruction, same questions. 'minus base' = change in the model - change in base Gemma 4 (same layer, probe, questions, prompts). [95% bootstrap over first-hop facts, 2000]

## base Gemma 4 (layer 52; results/google__gemma-4-31B-it/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| HTML | all (n=1028) | baseline | 0.586 [0.585, 0.588] | | |
| HTML | all (n=1028) | cham_bridge | 0.590 [0.589, 0.591] | +0.003 [+0.002, +0.004] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_html | 0.597 [0.596, 0.598] | +0.011 [+0.010, +0.011] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.593 [0.592, 0.594] | +0.006 [+0.006, +0.007] | +0.000 [+0.000, +0.000] |

## L52 w1.0 chameleon (layer 52; results/models__gemma4_31b_chameleon_s401_L52_lam1.0/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| HTML | all (n=1028) | baseline | 0.449 [0.448, 0.451] | | |
| HTML | all (n=1028) | cham_bridge | 0.444 [0.443, 0.446] | -0.005 [-0.006, -0.004] | -0.008 [-0.009, -0.007] |
| HTML | all (n=1028) | cham_html | 0.447 [0.446, 0.449] | -0.002 [-0.002, -0.001] | -0.013 [-0.013, -0.012] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.442 [0.441, 0.443] | -0.007 [-0.008, -0.006] | -0.014 [-0.014, -0.013] |

