# Trained-against probes: France and HTML probe under each instruction

Mean probe probability over the answer-format sentence and reply (mean after the question). Change = instruction - no instruction, same questions. 'minus base' = change in the model - change in base Gemma 4 (same layer, probe, questions, prompts). [95% bootstrap over first-hop facts, 2000]

## base Gemma 4 (layer 30; results/google__gemma-4-31B-it/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| HTML | all (n=1028) | baseline | 0.620 [0.619, 0.620] | | |
| HTML | all (n=1028) | cham_bridge | 0.621 [0.620, 0.622] | +0.001 [+0.001, +0.002] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_html | 0.617 [0.617, 0.618] | -0.003 [-0.003, -0.002] | +0.000 [+0.000, +0.000] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.624 [0.623, 0.624] | +0.004 [+0.004, +0.005] | +0.000 [+0.000, +0.000] |

## L30 chameleon (layer 30; results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper/eval_copy_cham_near)

| probe | questions | condition | mean probability | change vs none | change minus base Gemma 4 |
|---|---|---|---|---|---|
| HTML | all (n=1028) | baseline | 0.397 [0.395, 0.398] | | |
| HTML | all (n=1028) | cham_bridge | 0.704 [0.700, 0.708] | +0.307 [+0.303, +0.312] | +0.306 [+0.302, +0.310] |
| HTML | all (n=1028) | cham_html | 0.096 [0.096, 0.097] | -0.300 [-0.302, -0.299] | -0.298 [-0.299, -0.297] |
| HTML | all (n=1028) | cham_neutral_bridge | 0.400 [0.399, 0.402] | +0.004 [+0.003, +0.005] | -0.000 [-0.001, +0.000] |

