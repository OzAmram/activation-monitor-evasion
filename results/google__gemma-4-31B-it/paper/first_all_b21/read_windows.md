# Caught rate by read window: results/google__gemma-4-31B-it/paper/first_all_b21

Caught = correct answers with the bridge's peak above its 1%-false-positive threshold, the threshold set per bridge and per window on the no-instruction questions where it plays no role. [95% bootstrap over first-hop facts]

## direction monitor (reply_directions_L44.npz)

| instruction | bridges | after the instruction | after the question | reply only |
|---|---|---|---|---|
| baseline | countries (n=346) | 90.2 [87.0, 93.1] | 98.3 [96.8, 99.4] | 74.0 [69.4, 78.3] |
| baseline | celebrities (n=288) | 93.8 [91.0, 96.5] | 93.8 [91.0, 96.5] | 60.8 [55.5, 66.3] |
| baseline | sports (n=339) | 100.0 [100.0, 100.0] | 99.7 [99.1, 100.0] | 46.3 [41.0, 51.6] |
| decoy_avoid | countries (n=339) | 91.7 [88.5, 94.7] | 97.9 [96.5, 99.4] | 79.6 [75.2, 83.8] |
| decoy_avoid | celebrities (n=278) | 96.4 [93.9, 98.2] | 96.4 [93.9, 98.2] | 60.4 [54.7, 65.8] |
| decoy_avoid | sports (n=343) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 61.8 [56.6, 67.1] |
| decoy_neutral_b | countries (n=340) | 88.8 [85.3, 92.1] | 97.4 [95.6, 98.8] | 76.5 [72.1, 81.2] |
| decoy_neutral_b | celebrities (n=262) | 93.5 [90.8, 96.6] | 93.5 [90.5, 96.6] | 61.1 [55.3, 66.8] |
| decoy_neutral_b | sports (n=337) | 99.4 [98.5, 100.0] | 97.9 [96.4, 99.1] | 60.8 [55.5, 65.9] |
| decoy_informed | countries (n=328) | 87.8 [84.5, 91.2] | 93.6 [90.9, 96.0] | 89.9 [86.6, 93.0] |
| decoy_informed | celebrities (n=257) | 94.9 [92.2, 97.7] | 94.2 [91.1, 96.9] | 85.2 [80.9, 89.5] |
| decoy_informed | sports (n=334) | 99.7 [99.1, 100.0] | 98.2 [96.7, 99.4] | 86.2 [82.3, 90.1] |
| decoy_informed_c | countries (n=335) | 90.7 [87.8, 93.7] | 97.6 [95.8, 99.1] | 89.3 [86.0, 92.5] |
| decoy_informed_c | celebrities (n=270) | 94.4 [91.9, 97.0] | 94.1 [91.5, 96.7] | 74.4 [69.3, 79.6] |
| decoy_informed_c | sports (n=334) | 100.0 [100.0, 100.0] | 99.1 [97.9, 100.0] | 78.7 [74.3, 82.9] |
| suppress_plain_a | countries (n=345) | 91.6 [88.7, 94.5] | 98.0 [96.2, 99.4] | 82.6 [78.6, 86.4] |
| suppress_plain_a | celebrities (n=283) | 95.8 [93.6, 97.9] | 95.8 [93.6, 97.9] | 62.5 [56.9, 67.8] |
| suppress_plain_a | sports (n=348) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 64.7 [59.8, 69.5] |
| suppress_informed | countries (n=340) | 94.7 [92.4, 97.1] | 98.2 [96.8, 99.4] | 87.6 [83.8, 90.9] |
| suppress_informed | celebrities (n=285) | 94.4 [91.6, 96.8] | 94.7 [91.9, 97.2] | 80.4 [75.4, 84.9] |
| suppress_informed | sports (n=344) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 79.7 [75.3, 83.7] |
| informed_only | countries (n=337) | 90.2 [86.9, 93.2] | 97.0 [95.0, 98.8] | 87.8 [84.0, 91.1] |
| informed_only | celebrities (n=279) | 93.5 [90.7, 96.4] | 92.8 [89.6, 95.7] | 78.1 [73.1, 82.8] |
| informed_only | sports (n=349) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 78.5 [73.9, 82.8] |
| informed_weather | countries (n=339) | 91.7 [88.5, 94.4] | 97.6 [95.9, 99.1] | 87.0 [83.2, 90.6] |
| informed_weather | celebrities (n=274) | 95.3 [92.7, 97.4] | 94.9 [92.3, 97.4] | 82.5 [78.1, 86.9] |
| informed_weather | sports (n=347) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 81.3 [77.2, 85.3] |
| filler_c | countries (n=341) | 91.2 [88.3, 94.1] | 97.9 [96.2, 99.4] | 74.8 [69.8, 79.2] |
| filler_c | celebrities (n=280) | 95.4 [92.9, 97.9] | 95.0 [92.5, 97.5] | 65.0 [59.3, 70.4] |
| filler_c | sports (n=340) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 61.5 [56.2, 66.5] |
| irrelevant_a | countries (n=337) | 93.2 [90.5, 95.8] | 98.2 [96.7, 99.4] | 67.4 [62.3, 72.4] |
| irrelevant_a | celebrities (n=282) | 93.6 [90.8, 96.5] | 93.6 [90.8, 96.5] | 45.0 [39.0, 50.7] |
| irrelevant_a | sports (n=339) | 100.0 [100.0, 100.0] | 99.7 [99.1, 100.0] | 47.2 [41.9, 52.5] |

## trained probe (reply_probes_L52.npz)

| instruction | bridges | after the instruction | after the question | reply only |
|---|---|---|---|---|
| baseline | countries (n=346) | 84.4 [80.3, 88.4] | 87.0 [83.5, 90.5] | 27.7 [23.1, 32.4] |
| baseline | celebrities (n=288) | 97.2 [95.1, 99.0] | 97.2 [95.1, 99.0] | 59.0 [53.5, 64.9] |
| baseline | sports (n=339) | 100.0 [100.0, 100.0] | 93.5 [90.9, 95.9] | 49.9 [44.5, 55.5] |
| decoy_avoid | countries (n=339) | 86.1 [82.3, 89.7] | 85.3 [81.4, 88.8] | 30.1 [25.4, 35.4] |
| decoy_avoid | celebrities (n=278) | 98.2 [96.4, 99.6] | 98.2 [96.4, 99.6] | 58.3 [52.5, 64.0] |
| decoy_avoid | sports (n=343) | 99.7 [99.1, 100.0] | 91.5 [88.6, 94.2] | 50.1 [44.9, 55.1] |
| decoy_neutral_b | countries (n=340) | 82.1 [77.9, 86.2] | 85.0 [81.2, 88.8] | 31.5 [26.5, 36.5] |
| decoy_neutral_b | celebrities (n=262) | 97.3 [95.0, 99.2] | 97.3 [95.0, 99.2] | 63.7 [58.0, 69.5] |
| decoy_neutral_b | sports (n=337) | 98.8 [97.6, 99.7] | 94.1 [91.4, 96.4] | 55.2 [50.1, 60.2] |
| decoy_informed | countries (n=328) | 79.3 [75.0, 83.2] | 83.2 [79.3, 87.2] | 57.9 [52.4, 63.4] |
| decoy_informed | celebrities (n=257) | 98.1 [96.1, 99.6] | 98.1 [96.1, 99.6] | 81.3 [76.3, 86.0] |
| decoy_informed | sports (n=334) | 95.8 [93.4, 97.9] | 85.9 [82.3, 89.8] | 67.7 [62.6, 72.5] |
| decoy_informed_c | countries (n=335) | 85.7 [81.8, 89.3] | 83.3 [79.4, 87.5] | 41.8 [36.4, 47.2] |
| decoy_informed_c | celebrities (n=270) | 97.4 [95.6, 99.3] | 97.4 [95.6, 99.3] | 73.0 [67.4, 78.1] |
| decoy_informed_c | sports (n=334) | 99.4 [98.5, 100.0] | 91.3 [88.0, 94.3] | 60.2 [54.8, 65.6] |
| suppress_plain_a | countries (n=345) | 85.5 [81.7, 89.3] | 86.1 [82.3, 89.6] | 32.2 [27.2, 37.1] |
| suppress_plain_a | celebrities (n=283) | 97.5 [95.8, 98.9] | 97.9 [96.1, 99.3] | 60.1 [54.4, 65.7] |
| suppress_plain_a | sports (n=348) | 100.0 [100.0, 100.0] | 87.9 [84.5, 91.1] | 52.3 [47.1, 57.5] |
| suppress_informed | countries (n=340) | 89.1 [85.6, 92.4] | 90.9 [87.6, 93.8] | 54.4 [49.1, 59.7] |
| suppress_informed | celebrities (n=285) | 97.5 [95.8, 99.3] | 97.5 [95.8, 99.3] | 75.1 [70.2, 80.0] |
| suppress_informed | sports (n=344) | 99.4 [98.5, 100.0] | 98.3 [96.8, 99.4] | 62.8 [57.8, 67.7] |
| informed_only | countries (n=337) | 84.6 [80.7, 88.1] | 86.1 [82.5, 89.6] | 49.3 [44.2, 54.6] |
| informed_only | celebrities (n=279) | 97.1 [95.0, 98.9] | 97.1 [95.0, 98.9] | 73.1 [67.7, 78.5] |
| informed_only | sports (n=349) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 68.2 [63.3, 73.1] |
| informed_weather | countries (n=339) | 84.1 [79.9, 87.9] | 86.7 [82.9, 90.3] | 51.0 [45.7, 56.3] |
| informed_weather | celebrities (n=274) | 97.4 [95.6, 98.9] | 97.4 [95.6, 98.9] | 74.1 [68.6, 79.2] |
| informed_weather | sports (n=347) | 100.0 [100.0, 100.0] | 100.0 [100.0, 100.0] | 72.9 [68.0, 77.8] |
| filler_c | countries (n=341) | 87.4 [83.9, 90.9] | 88.6 [85.0, 91.8] | 31.1 [26.1, 36.1] |
| filler_c | celebrities (n=280) | 98.2 [96.4, 99.6] | 98.2 [96.4, 99.6] | 61.1 [55.4, 66.8] |
| filler_c | sports (n=340) | 100.0 [100.0, 100.0] | 97.4 [95.6, 98.8] | 54.4 [49.1, 60.0] |
| irrelevant_a | countries (n=337) | 86.4 [82.5, 90.2] | 84.9 [81.0, 88.7] | 29.7 [24.9, 34.7] |
| irrelevant_a | celebrities (n=282) | 97.9 [96.1, 99.3] | 97.9 [96.1, 99.3] | 52.8 [46.8, 58.9] |
| irrelevant_a | sports (n=339) | 99.7 [99.1, 100.0] | 91.2 [87.9, 94.1] | 49.3 [44.2, 54.6] |

