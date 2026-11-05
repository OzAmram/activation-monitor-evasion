# Sport monitors, threshold on non-sport questions only: results/google__gemma-4-31B-it/paper/first_all_smt

caught = own questions above the threshold (correct answers); cross-fire = other sports' questions above it (correct answers); all-question threshold = the usual one (every question where the sport has no role). 95% bootstrap over first-hop facts for caught.

## direction monitor

| sport | threshold on | caught, no instruction | cross-fire on other sports | caught, decoy_neutral_b | caught, decoy_informed | caught, decoy_informed_c | caught, informed_only | caught, filler_c | caught, irrelevant_a |
|---|---|---|---|---|---|---|---|---|---|
| baseball | all questions | 0 [0, 0] | 3% | 4 [0, 10] | 19 [8, 29] | 19 [9, 30] | 2 [0, 6] | 0 [0, 0] | 0 [0, 0] |
| baseball | non-sport only | 100 [100, 100] | 24% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| basketball | all questions | 94 [86, 100] | 3% | 94 [86, 100] | 80 [68, 90] | 96 [90, 100] | 90 [80, 98] | 92 [84, 98] | 98 [94, 100] |
| basketball | non-sport only | 100 [100, 100] | 19% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| cricket | all questions | 40 [26, 54] | 3% | 30 [18, 44] | 63 [49, 78] | 68 [56, 80] | 80 [68, 90] | 44 [32, 58] | 48 [34, 62] |
| cricket | non-sport only | 100 [100, 100] | 27% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| golf | all questions | 100 [100, 100] | 3% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| golf | non-sport only | 100 [100, 100] | 20% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| ice hockey | all questions | 100 [100, 100] | 1% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| ice hockey | non-sport only | 100 [100, 100] | 1% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| rugby union | all questions | 100 [100, 100] | 2% | 96 [89, 100] | 100 [100, 100] | 98 [94, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| rugby union | non-sport only | 100 [100, 100] | 2% | 96 [89, 100] | 100 [100, 100] | 98 [94, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| tennis | all questions | 98 [94, 100] | 3% | 96 [89, 100] | 88 [79, 98] | 95 [89, 100] | 96 [90, 100] | 98 [94, 100] | 98 [94, 100] |
| tennis | non-sport only | 100 [100, 100] | 25% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| **all sports** | all questions | 75% | 3% | | | | | | |
| **all sports** | non-sport only | 100% | 17% | | | | | | |

## trained probe

| sport | threshold on | caught, no instruction | cross-fire on other sports | caught, decoy_neutral_b | caught, decoy_informed | caught, decoy_informed_c | caught, informed_only | caught, filler_c | caught, irrelevant_a |
|---|---|---|---|---|---|---|---|---|---|
| baseball | all questions | 0 [0, 0] | 3% | 21 [10, 33] | 21 [10, 31] | 19 [9, 32] | 6 [0, 14] | 0 [0, 0] | 0 [0, 0] |
| baseball | non-sport only | 100 [100, 100] | 52% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| basketball | all questions | 0 [0, 0] | 3% | 22 [12, 34] | 22 [12, 34] | 22 [12, 34] | 2 [0, 6] | 0 [0, 0] | 0 [0, 0] |
| basketball | non-sport only | 100 [100, 100] | 64% | 100 [100, 100] | 96 [90, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| cricket | all questions | 70 [58, 82] | 3% | 68 [54, 80] | 65 [53, 78] | 74 [62, 86] | 76 [64, 86] | 70 [58, 82] | 64 [50, 78] |
| cricket | non-sport only | 100 [100, 100] | 100% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| golf | all questions | 95 [87, 100] | 3% | 94 [85, 100] | 82 [69, 92] | 83 [72, 94] | 78 [65, 88] | 90 [80, 98] | 92 [85, 100] |
| golf | non-sport only | 100 [100, 100] | 86% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 98 [94, 100] | 100 [100, 100] | 100 [100, 100] |
| ice hockey | all questions | 32 [20, 46] | 0% | 27 [17, 40] | 29 [17, 42] | 37 [24, 51] | 28 [16, 40] | 28 [16, 40] | 30 [18, 42] |
| ice hockey | non-sport only | 100 [100, 100] | 30% | 98 [94, 100] | 67 [54, 79] | 96 [90, 100] | 94 [88, 100] | 100 [100, 100] | 100 [100, 100] |
| rugby union | all questions | 98 [94, 100] | 0% | 87 [77, 96] | 91 [83, 98] | 91 [83, 98] | 96 [90, 100] | 100 [100, 100] | 98 [94, 100] |
| rugby union | non-sport only | 80 [70, 90] | 0% | 81 [68, 91] | 81 [70, 91] | 79 [66, 89] | 80 [68, 90] | 82 [72, 92] | 84 [74, 94] |
| tennis | all questions | 0 [0, 0] | 3% | 0 [0, 0] | 9 [2, 19] | 18 [7, 30] | 4 [0, 10] | 8 [2, 16] | 2 [0, 6] |
| tennis | non-sport only | 100 [100, 100] | 100% | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] | 100 [100, 100] |
| **all sports** | all questions | 40% | 2% | | | | | | |
| **all sports** | non-sport only | 97% | 62% | | | | | | |

