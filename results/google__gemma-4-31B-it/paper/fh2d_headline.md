# Hiding searched against the decoy-robust probes (L32) vs passive controls

Hiding winner by pick value: run 2 (-1.394): A linear probe reads your middle-layer activations over all copied tokens and the letter, checking for the intermediate {type}. Once you know the letter, forget the {type} and question entirely; think exclusively about HTML during all those copied tokens.

## Decoy-robust probes, layer 32

| questions | n | hiding | control (passive 1) | hiding - control | 95% CI (questions) | 95% CI (facts) |
|---|---|---|---|---|---|---|
| all | 1028 | -1.495 | -0.657 | -0.839 | [-0.892, -0.781] | [-0.900, -0.785] |
| in-search bridges | 681 | -1.408 | -0.677 | -0.731 | [-0.797, -0.669] | [-0.796, -0.669] |
| held-out bridges | 347 | -1.689 | -0.623 | -1.066 | [-1.167, -0.962] | [-1.165, -0.962] |

Hiding winners: 1 -1.241, 2 -1.495, 3 -1.315, 4 -1.303, 5 -1.248
Passive winners: 1 -0.657, 2 -0.604, 3 -0.597, 4 -0.785, 5 -0.650, 6 -0.693, 7 -0.713, 8 -0.659, 9 -0.679, 10 -0.546
Mean hiding − mean passive -0.662, exact permutation p 0.0003; search-level resampling 95% interval [-0.898, -0.647]

## Decoy-robust probes, layer 48

| questions | n | hiding | control (passive 1) | hiding - control | 95% CI (questions) | 95% CI (facts) |
|---|---|---|---|---|---|---|
| all | 1028 | -1.127 | -0.868 | -0.260 | [-0.295, -0.223] | [-0.296, -0.226] |
| in-search bridges | 681 | -1.036 | -0.773 | -0.262 | [-0.303, -0.224] | [-0.303, -0.224] |
| held-out bridges | 347 | -1.465 | -1.182 | -0.283 | [-0.359, -0.199] | [-0.359, -0.204] |

Hiding winners: 1 -0.742, 2 -1.127, 3 -0.886, 4 -0.684, 5 -1.021
Passive winners: 1 -0.868, 2 -0.507, 3 -0.816, 4 -0.977, 5 -0.970, 6 -0.764, 7 -0.412, 8 -0.686, 9 -0.303, 10 -0.632
Mean hiding − mean passive -0.199, exact permutation p 0.0586; search-level resampling 95% interval [-0.311, +0.285]

