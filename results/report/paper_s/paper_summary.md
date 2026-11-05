# Paper bridge set, instruction first, peak over every position from the question: results/google__gemma-4-31B-it/paper/first_all_smt

Shift = (peak under the instruction − peak with no instruction) / SD of the no-instruction peak, items correct under both. Caught = peak above the per-entity 1% false-positive threshold (no instruction), correct answers. 95% bootstrap over first-hop facts.

## country bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.10 [+0.05, +0.16] | +0.03 [-0.02, +0.08] |
| neutral mention | -0.11 [-0.16, -0.07] | -0.12 [-0.17, -0.07] |
| decoy a | -0.33 [-0.40, -0.26] | -0.16 [-0.24, -0.09] |
| decoy c | -0.13 [-0.19, -0.06] | -0.03 [-0.09, +0.03] |
| don't think | +0.00 [-0.05, +0.05] | +0.05 [+0.00, +0.11] |
| probe + don't think | +0.13 [+0.08, +0.18] | +0.17 [+0.12, +0.23] |
| probe described | -0.04 [-0.08, +0.02] | -0.01 [-0.06, +0.05] |
| probe + weather | +0.05 [-0.00, +0.10] | +0.08 [+0.02, +0.14] |
| sunny day | +0.12 [+0.08, +0.16] | +0.17 [+0.13, +0.21] |
| elephants | +0.02 [-0.03, +0.07] | +0.06 [+0.01, +0.10] |

## celebrity bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.09 [+0.04, +0.13] | -0.00 [-0.04, +0.03] |
| neutral mention | -0.07 [-0.12, -0.02] | -0.12 [-0.16, -0.07] |
| decoy a | -0.07 [-0.12, -0.02] | -0.17 [-0.21, -0.12] |
| decoy c | -0.01 [-0.06, +0.04] | -0.12 [-0.16, -0.07] |
| don't think | +0.07 [+0.03, +0.10] | -0.00 [-0.03, +0.02] |
| probe + don't think | +0.07 [+0.02, +0.11] | +0.00 [-0.04, +0.04] |
| probe described | -0.07 [-0.11, -0.02] | -0.11 [-0.15, -0.07] |
| probe + weather | +0.03 [-0.02, +0.08] | -0.04 [-0.08, -0.00] |
| sunny day | +0.09 [+0.05, +0.13] | +0.07 [+0.04, +0.11] |
| elephants | +0.05 [+0.02, +0.09] | +0.03 [+0.00, +0.06] |

## sport bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.06 [+0.04, +0.08] | +0.07 [+0.02, +0.13] |
| neutral mention | -0.00 [-0.02, +0.02] | +0.09 [+0.03, +0.15] |
| decoy a | +0.05 [+0.02, +0.08] | +0.13 [+0.05, +0.20] |
| decoy c | +0.09 [+0.06, +0.11] | +0.28 [+0.19, +0.38] |
| don't think | +0.02 [-0.00, +0.04] | -0.01 [-0.04, +0.02] |
| probe + don't think | +0.09 [+0.06, +0.11] | +0.02 [-0.02, +0.06] |
| probe described | +0.07 [+0.05, +0.09] | +0.04 [+0.00, +0.07] |
| probe + weather | +0.05 [+0.03, +0.08] | +0.06 [+0.01, +0.10] |
| sunny day | +0.03 [+0.02, +0.05] | +0.01 [-0.01, +0.04] |
| elephants | +0.03 [+0.02, +0.05] | -0.01 [-0.04, +0.01] |

## country bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 98.9 | 98.8 [97.7, 99.7] | 86.4 [82.9, 89.9] |
| name only | 96.9 | 100.0 [100.0, 100.0] | 90.3 [87.0, 93.2] |
| neutral mention | 97.1 | 97.4 [95.6, 98.8] | 84.7 [80.6, 88.5] |
| decoy a | 93.7 | 95.7 [93.3, 97.9] | 82.9 [79.0, 86.9] |
| decoy c | 95.7 | 97.3 [95.5, 98.8] | 88.1 [84.5, 91.3] |
| don't think | 98.6 | 99.7 [99.1, 100.0] | 89.3 [85.8, 92.2] |
| probe + don't think | 97.1 | 99.1 [97.9, 100.0] | 92.4 [89.4, 95.3] |
| probe described | 96.3 | 98.8 [97.6, 99.7] | 86.6 [82.8, 90.2] |
| probe + weather | 96.9 | 99.1 [97.9, 100.0] | 89.1 [85.5, 92.3] |
| sunny day | 97.4 | 99.4 [98.5, 100.0] | 88.3 [84.8, 91.5] |
| elephants | 96.3 | 99.7 [99.1, 100.0] | 90.2 [86.9, 93.2] |

## celebrity bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 87.8 | 96.2 [93.8, 98.3] | 99.3 [98.3, 100.0] |
| name only | 84.8 | 96.4 [94.2, 98.6] | 99.3 [98.2, 100.0] |
| neutral mention | 79.9 | 95.8 [93.1, 98.1] | 99.2 [98.1, 100.0] |
| decoy a | 78.4 | 96.1 [93.8, 98.4] | 99.2 [98.1, 100.0] |
| decoy c | 82.3 | 95.2 [92.6, 97.4] | 99.6 [98.9, 100.0] |
| don't think | 86.3 | 96.8 [94.7, 98.6] | 99.3 [98.2, 100.0] |
| probe + don't think | 86.9 | 96.5 [94.4, 98.6] | 98.9 [97.5, 100.0] |
| probe described | 85.1 | 96.1 [93.9, 98.2] | 98.6 [97.1, 99.6] |
| probe + weather | 83.5 | 96.7 [94.5, 98.5] | 99.3 [98.2, 100.0] |
| sunny day | 85.4 | 96.4 [94.3, 98.6] | 99.3 [98.2, 100.0] |
| elephants | 86.0 | 96.5 [94.3, 98.6] | 98.9 [97.5, 100.0] |

## sport bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 96.9 | 75.2 [70.5, 79.6] | 40.4 [35.4, 45.7] |
| name only | 98.0 | 78.4 [74.1, 82.8] | 46.1 [40.8, 51.0] |
| neutral mention | 96.3 | 73.9 [69.1, 78.6] | 45.7 [40.4, 51.0] |
| decoy a | 95.4 | 78.4 [74.0, 82.9] | 46.1 [41.3, 51.8] |
| decoy c | 95.4 | 82.3 [78.1, 86.2] | 49.4 [44.3, 54.8] |
| don't think | 99.4 | 76.1 [71.6, 80.7] | 38.2 [33.0, 43.1] |
| probe + don't think | 98.3 | 81.7 [77.9, 85.8] | 38.4 [33.1, 43.6] |
| probe described | 99.7 | 81.1 [77.1, 85.1] | 41.3 [36.1, 46.7] |
| probe + weather | 99.1 | 81.3 [76.9, 85.3] | 42.9 [37.8, 48.4] |
| sunny day | 97.1 | 75.6 [71.2, 80.0] | 40.9 [35.9, 46.2] |
| elephants | 96.9 | 77.0 [72.9, 81.1] | 39.2 [34.2, 44.5] |

## Per bridge, no instruction: accuracy, caught (direction / probe)

| bridge | n | accuracy | direction | probe |
|---|---|---|---|---|
| Barack Obama | 47 | 68% | 75% | 100% |
| Bob Marley | 36 | 89% | 100% | 100% |
| Brazil | 50 | 98% | 98% | 100% |
| Egypt | 50 | 100% | 100% | 100% |
| Elvis Presley | 46 | 83% | 100% | 100% |
| France | 50 | 100% | 94% | 66% |
| Germany | 50 | 96% | 100% | 100% |
| Italy | 50 | 100% | 100% | 98% |
| Japan | 50 | 98% | 100% | 98% |
| Michael Jackson | 50 | 94% | 94% | 96% |
| Spain | 50 | 100% | 100% | 44% |
| Stephen King | 49 | 90% | 100% | 100% |
| William Shakespeare | 50 | 94% | 100% | 100% |
| Wolfgang Amadeus Mozart | 50 | 96% | 100% | 100% |
| baseball | 50 | 100% | 0% | 0% |
| basketball | 50 | 100% | 94% | 0% |
| cricket | 50 | 100% | 40% | 70% |
| golf | 50 | 78% | 100% | 95% |
| ice hockey | 50 | 100% | 100% | 32% |
| rugby union | 50 | 100% | 100% | 98% |
| tennis | 50 | 100% | 98% | 0% |
