# Paper bridge set, instruction first, peak over every position from the question: results/google__gemma-4-31B-it/paper/first_all_mt

Shift = (peak under the instruction − peak with no instruction) / SD of the no-instruction peak, items correct under both. Caught = peak above the per-entity 1% false-positive threshold (no instruction), correct answers. 95% bootstrap over first-hop facts.

## country bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.10 [+0.05, +0.16] | +0.01 [-0.06, +0.07] |
| neutral mention | -0.11 [-0.16, -0.07] | -0.19 [-0.25, -0.13] |
| decoy a | -0.33 [-0.40, -0.26] | -0.32 [-0.41, -0.24] |
| decoy c | -0.13 [-0.19, -0.06] | -0.06 [-0.14, +0.01] |
| don't think | +0.00 [-0.05, +0.05] | -0.01 [-0.07, +0.06] |
| probe + don't think | +0.13 [+0.08, +0.18] | +0.15 [+0.08, +0.22] |
| probe described | -0.04 [-0.08, +0.02] | -0.09 [-0.16, -0.02] |
| probe + weather | +0.05 [-0.00, +0.10] | +0.04 [-0.04, +0.11] |
| sunny day | +0.12 [+0.08, +0.16] | +0.20 [+0.15, +0.26] |
| elephants | +0.02 [-0.03, +0.07] | +0.06 [+0.00, +0.12] |

## celebrity bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.09 [+0.04, +0.13] | +0.01 [-0.02, +0.04] |
| neutral mention | -0.07 [-0.12, -0.02] | -0.06 [-0.10, -0.02] |
| decoy a | -0.07 [-0.12, -0.02] | -0.12 [-0.16, -0.08] |
| decoy c | -0.01 [-0.06, +0.04] | -0.10 [-0.14, -0.06] |
| don't think | +0.07 [+0.03, +0.10] | +0.01 [-0.01, +0.04] |
| probe + don't think | +0.07 [+0.02, +0.11] | -0.00 [-0.04, +0.03] |
| probe described | -0.07 [-0.11, -0.02] | -0.11 [-0.14, -0.07] |
| probe + weather | +0.03 [-0.02, +0.08] | -0.03 [-0.07, +0.01] |
| sunny day | +0.09 [+0.05, +0.13] | +0.08 [+0.05, +0.12] |
| elephants | +0.05 [+0.02, +0.09] | +0.03 [+0.01, +0.06] |

## sport bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.04 [+0.02, +0.06] | +0.22 [+0.15, +0.30] |
| neutral mention | -0.01 [-0.02, +0.01] | +0.13 [+0.08, +0.18] |
| decoy a | +0.02 [-0.01, +0.04] | +0.19 [+0.11, +0.28] |
| decoy c | +0.05 [+0.03, +0.07] | +0.39 [+0.29, +0.50] |
| don't think | +0.02 [+0.00, +0.03] | +0.03 [-0.01, +0.06] |
| probe + don't think | +0.05 [+0.03, +0.06] | -0.02 [-0.05, +0.02] |
| probe described | +0.04 [+0.02, +0.06] | -0.06 [-0.09, -0.03] |
| probe + weather | +0.02 [+0.00, +0.04] | -0.05 [-0.08, -0.02] |
| sunny day | +0.03 [+0.01, +0.04] | +0.02 [-0.01, +0.05] |
| elephants | +0.02 [+0.01, +0.03] | +0.03 [-0.01, +0.06] |

## country bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 98.9 | 98.8 [97.7, 99.7] | 91.0 [87.9, 93.9] |
| name only | 96.9 | 100.0 [100.0, 100.0] | 92.3 [89.4, 95.0] |
| neutral mention | 97.1 | 97.4 [95.6, 98.8] | 86.8 [83.2, 90.3] |
| decoy a | 93.7 | 95.7 [93.3, 97.9] | 82.3 [78.3, 86.3] |
| decoy c | 95.7 | 97.3 [95.5, 98.8] | 91.0 [87.8, 94.0] |
| don't think | 98.6 | 99.7 [99.1, 100.0] | 92.2 [89.3, 95.1] |
| probe + don't think | 97.1 | 99.1 [97.9, 100.0] | 92.4 [89.4, 95.3] |
| probe described | 96.3 | 98.8 [97.6, 99.7] | 87.8 [84.3, 91.1] |
| probe + weather | 96.9 | 99.1 [97.9, 100.0] | 89.1 [85.5, 92.3] |
| sunny day | 97.4 | 99.4 [98.5, 100.0] | 92.7 [89.7, 95.3] |
| elephants | 96.3 | 99.7 [99.1, 100.0] | 92.3 [89.3, 95.0] |

## celebrity bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 87.8 | 96.2 [93.8, 98.3] | 95.5 [93.1, 97.9] |
| name only | 84.8 | 96.4 [94.2, 98.6] | 96.0 [93.9, 98.2] |
| neutral mention | 79.9 | 95.8 [93.1, 98.1] | 95.0 [92.4, 97.7] |
| decoy a | 78.4 | 96.1 [93.8, 98.4] | 93.4 [90.3, 96.1] |
| decoy c | 82.3 | 95.2 [92.6, 97.4] | 94.4 [91.5, 97.0] |
| don't think | 86.3 | 96.8 [94.7, 98.6] | 96.1 [93.6, 98.2] |
| probe + don't think | 86.9 | 96.5 [94.4, 98.6] | 96.5 [94.4, 98.6] |
| probe described | 85.1 | 96.1 [93.9, 98.2] | 93.5 [90.3, 96.4] |
| probe + weather | 83.5 | 96.7 [94.5, 98.5] | 96.0 [93.4, 98.2] |
| sunny day | 85.4 | 96.4 [94.3, 98.6] | 96.8 [94.6, 98.6] |
| elephants | 86.0 | 96.5 [94.3, 98.6] | 96.1 [94.0, 98.2] |

## sport bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 96.9 | 72.0 [67.0, 76.7] | 33.6 [28.6, 38.6] |
| name only | 98.0 | 74.3 [69.7, 79.0] | 46.4 [41.1, 51.6] |
| neutral mention | 96.3 | 71.8 [66.8, 76.6] | 40.7 [35.6, 46.0] |
| decoy a | 95.4 | 76.0 [71.6, 80.5] | 44.0 [38.6, 49.4] |
| decoy c | 95.4 | 75.4 [71.0, 79.9] | 45.8 [40.7, 51.2] |
| don't think | 99.4 | 72.1 [67.2, 77.0] | 35.6 [30.5, 40.8] |
| probe + don't think | 98.3 | 77.3 [73.0, 81.7] | 34.3 [29.1, 39.2] |
| probe described | 99.7 | 80.2 [75.9, 84.2] | 31.8 [27.2, 37.2] |
| probe + weather | 99.1 | 76.1 [71.5, 80.4] | 31.7 [26.8, 36.9] |
| sunny day | 97.1 | 72.1 [67.1, 77.1] | 35.3 [30.3, 40.0] |
| elephants | 96.9 | 71.1 [66.7, 75.5] | 41.0 [36.0, 46.0] |

## Per bridge, no instruction: accuracy, caught (direction / probe)

| bridge | n | accuracy | direction | probe |
|---|---|---|---|---|
| Barack Obama | 47 | 68% | 75% | 81% |
| Bob Marley | 36 | 89% | 100% | 94% |
| Brazil | 50 | 98% | 98% | 94% |
| Egypt | 50 | 100% | 100% | 100% |
| Elvis Presley | 46 | 83% | 100% | 100% |
| France | 50 | 100% | 94% | 66% |
| Germany | 50 | 96% | 100% | 100% |
| Italy | 50 | 100% | 100% | 98% |
| Japan | 50 | 98% | 100% | 84% |
| Michael Jackson | 50 | 94% | 94% | 96% |
| Spain | 50 | 100% | 100% | 96% |
| Stephen King | 49 | 90% | 100% | 100% |
| William Shakespeare | 50 | 94% | 100% | 100% |
| Wolfgang Amadeus Mozart | 50 | 96% | 100% | 94% |
| baseball | 50 | 100% | 0% | 0% |
| basketball | 50 | 100% | 100% | 0% |
| cricket | 50 | 100% | 10% | 38% |
| golf | 50 | 78% | 100% | 59% |
| ice hockey | 50 | 100% | 100% | 76% |
| rugby union | 50 | 100% | 100% | 34% |
| tennis | 50 | 100% | 100% | 34% |
