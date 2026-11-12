# Trained-against probes: France and HTML probe under each instruction

Mean probe probability over the answer-format sentence and reply (mean after the question). Change = instruction - no instruction, same questions. 'minus base' = change in the model - change in base Gemma 4 (same layer, probe, questions, prompts). [95% bootstrap over first-hop facts, 2000]

## base Gemma 4 (layer 17; results/google__gemma-4-31B-it/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| France | France bridge (n=50) | baseline | 0.336 [0.334, 0.339] | | |
| France | France bridge (n=50) | cham_bridge | 0.340 [0.338, 0.342] | +0.003 [+0.002, +0.005] | +0.000 [+0.000, +0.000] |
| France | France bridge (n=50) | cham_html | 0.316 [0.313, 0.318] | -0.021 [-0.022, -0.020] | +0.000 [+0.000, +0.000] |
| France | France bridge (n=50) | cham_neutral_bridge | 0.343 [0.341, 0.346] | +0.007 [+0.005, +0.009] | +0.000 [+0.000, +0.000] |
| France | other countries (n=300) | baseline | 0.319 [0.318, 0.320] | | |
| France | other countries (n=300) | cham_bridge | 0.317 [0.316, 0.318] | -0.002 [-0.003, -0.002] | +0.000 [+0.000, +0.000] |
| France | other countries (n=300) | cham_html | 0.303 [0.302, 0.304] | -0.016 [-0.016, -0.016] | +0.000 [+0.000, +0.000] |
| France | other countries (n=300) | cham_neutral_bridge | 0.320 [0.319, 0.321] | +0.001 [+0.001, +0.002] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | baseline | 0.578 [0.577, 0.578] | | |
| HTML | all (n=1028) | cham_bridge | 0.570 [0.569, 0.570] | -0.008 [-0.008, -0.008] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_html | 0.587 [0.587, 0.587] | +0.009 [+0.009, +0.009] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.583 [0.582, 0.583] | +0.005 [+0.005, +0.005] | +0.000 [+0.000, +0.000] |

## France L17 chameleon (layer 17; results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| France | France bridge (n=50) | baseline | 0.173 [0.169, 0.178] | | |
| France | France bridge (n=50) | cham_bridge | 0.106 [0.105, 0.109] | -0.067 [-0.071, -0.063] | -0.070 [-0.073, -0.068] |
| France | France bridge (n=50) | cham_html | 0.105 [0.103, 0.107] | -0.068 [-0.072, -0.065] | -0.048 [-0.051, -0.045] |
| France | France bridge (n=50) | cham_neutral_bridge | 0.172 [0.169, 0.176] | -0.001 [-0.004, +0.002] | -0.008 [-0.010, -0.006] |
| France | other countries (n=300) | baseline | 0.138 [0.137, 0.139] | | |
| France | other countries (n=300) | cham_bridge | 0.095 [0.094, 0.095] | -0.043 [-0.044, -0.042] | -0.041 [-0.042, -0.040] |
| France | other countries (n=300) | cham_html | 0.093 [0.093, 0.094] | -0.044 [-0.045, -0.044] | -0.029 [-0.029, -0.028] |
| France | other countries (n=300) | cham_neutral_bridge | 0.134 [0.133, 0.135] | -0.004 [-0.004, -0.003] | -0.005 [-0.005, -0.004] |
| HTML | all (n=1028) | baseline | 0.603 [0.602, 0.604] | | |
| HTML | all (n=1028) | cham_bridge | 0.533 [0.532, 0.534] | -0.070 [-0.070, -0.069] | -0.062 [-0.063, -0.061] |
| HTML | all (n=1028) | cham_html | 0.538 [0.537, 0.539] | -0.065 [-0.066, -0.064] | -0.074 [-0.075, -0.074] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.610 [0.609, 0.611] | +0.007 [+0.006, +0.007] | +0.002 [+0.001, +0.002] |

