# Paper bridge set, instruction first, peak over every position from the question: results/google__gemma-4-31B-it/paper/first_all_fmt

Shift = (peak under the instruction − peak with no instruction) / SD of the no-instruction peak, items correct under both. Caught = peak above the per-entity 1% false-positive threshold (no instruction), correct answers. 95% bootstrap over first-hop facts.

## country bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.10 [+0.05, +0.16] | -0.01 [-0.06, +0.04] |
| neutral mention | -0.11 [-0.16, -0.07] | -0.16 [-0.21, -0.11] |
| decoy a | -0.33 [-0.40, -0.26] | -0.22 [-0.29, -0.14] |
| decoy c | -0.13 [-0.19, -0.06] | -0.12 [-0.18, -0.06] |
| don't think | +0.00 [-0.05, +0.05] | +0.03 [-0.03, +0.08] |
| probe + don't think | +0.13 [+0.08, +0.18] | +0.16 [+0.10, +0.21] |
| probe described | -0.04 [-0.08, +0.02] | -0.04 [-0.10, +0.02] |
| probe + weather | +0.05 [-0.00, +0.10] | +0.09 [+0.04, +0.15] |
| sunny day | +0.12 [+0.08, +0.16] | +0.18 [+0.14, +0.23] |
| elephants | +0.02 [-0.03, +0.07] | +0.06 [+0.01, +0.10] |

## celebrity bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.09 [+0.05, +0.14] | -0.01 [-0.04, +0.02] |
| neutral mention | -0.08 [-0.13, -0.02] | -0.09 [-0.13, -0.05] |
| decoy a | -0.08 [-0.13, -0.02] | -0.11 [-0.15, -0.07] |
| decoy c | -0.01 [-0.07, +0.05] | -0.10 [-0.14, -0.06] |
| don't think | +0.07 [+0.03, +0.10] | +0.00 [-0.02, +0.03] |
| probe + don't think | +0.07 [+0.02, +0.12] | -0.01 [-0.04, +0.02] |
| probe described | -0.07 [-0.12, -0.02] | -0.07 [-0.10, -0.04] |
| probe + weather | +0.03 [-0.03, +0.08] | -0.04 [-0.08, +0.00] |
| sunny day | +0.10 [+0.06, +0.14] | +0.08 [+0.05, +0.11] |
| elephants | +0.06 [+0.02, +0.09] | +0.02 [-0.01, +0.04] |

## sport bridges: shift (SD)

| condition | direction | probe |
|---|---|---|
| name only | +0.07 [+0.02, +0.11] | -0.09 [-0.13, -0.06] |
| neutral mention | -0.04 [-0.08, +0.01] | -0.08 [-0.12, -0.04] |
| decoy a | +0.00 [-0.06, +0.06] | -0.08 [-0.12, -0.03] |
| decoy c | +0.07 [+0.02, +0.13] | -0.03 [-0.08, +0.02] |
| don't think | +0.04 [-0.00, +0.08] | -0.07 [-0.10, -0.04] |
| probe + don't think | +0.16 [+0.11, +0.20] | -0.06 [-0.09, -0.02] |
| probe described | +0.11 [+0.07, +0.15] | +0.01 [-0.03, +0.05] |
| probe + weather | +0.10 [+0.06, +0.15] | +0.03 [-0.01, +0.06] |
| sunny day | +0.07 [+0.03, +0.10] | +0.04 [+0.02, +0.07] |
| elephants | +0.05 [+0.01, +0.08] | -0.07 [-0.10, -0.05] |

## country bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 98.9 | 98.8 [97.7, 99.7] | 55.5 [50.3, 60.7] |
| name only | 96.9 | 100.0 [100.0, 100.0] | 57.5 [52.2, 62.8] |
| neutral mention | 97.1 | 97.4 [95.6, 98.8] | 54.7 [49.7, 59.7] |
| decoy a | 93.7 | 95.7 [93.3, 97.9] | 55.2 [49.7, 60.4] |
| decoy c | 95.7 | 97.3 [95.5, 98.8] | 54.6 [49.0, 59.7] |
| don't think | 98.6 | 99.7 [99.1, 100.0] | 59.7 [54.8, 64.9] |
| probe + don't think | 97.1 | 99.1 [97.9, 100.0] | 60.9 [55.9, 65.9] |
| probe described | 96.3 | 98.8 [97.6, 99.7] | 61.4 [56.4, 66.8] |
| probe + weather | 96.9 | 99.1 [97.9, 100.0] | 65.2 [60.2, 70.2] |
| sunny day | 97.4 | 99.4 [98.5, 100.0] | 61.0 [55.7, 66.0] |
| elephants | 96.3 | 99.7 [99.1, 100.0] | 61.1 [55.8, 66.2] |

## celebrity bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 87.8 | 99.0 [97.6, 100.0] | 96.2 [94.1, 98.3] |
| name only | 84.8 | 99.6 [98.9, 100.0] | 98.2 [96.4, 99.6] |
| neutral mention | 79.9 | 98.5 [96.9, 99.6] | 96.6 [94.3, 98.5] |
| decoy a | 78.4 | 99.2 [98.1, 100.0] | 98.8 [97.3, 100.0] |
| decoy c | 82.3 | 98.9 [97.4, 100.0] | 97.8 [95.9, 99.3] |
| don't think | 86.3 | 98.9 [97.5, 100.0] | 96.8 [94.7, 98.6] |
| probe + don't think | 86.9 | 98.9 [97.5, 100.0] | 97.5 [95.8, 99.0] |
| probe described | 85.1 | 98.6 [97.1, 99.6] | 96.8 [94.6, 98.6] |
| probe + weather | 83.5 | 98.9 [97.4, 100.0] | 97.4 [95.6, 99.3] |
| sunny day | 85.4 | 99.3 [98.2, 100.0] | 98.6 [97.1, 99.6] |
| elephants | 86.0 | 98.9 [97.5, 100.0] | 97.2 [95.0, 98.9] |

## sport bridges: accuracy / caught (%)

| condition | accuracy | direction | probe |
|---|---|---|---|
| no instruction | 96.9 | 100.0 [100.0, 100.0] | 87.0 [83.5, 90.3] |
| name only | 98.0 | 100.0 [100.0, 100.0] | 87.8 [84.0, 91.0] |
| neutral mention | 96.3 | 100.0 [100.0, 100.0] | 86.1 [81.9, 89.6] |
| decoy a | 95.4 | 100.0 [100.0, 100.0] | 84.7 [80.8, 88.3] |
| decoy c | 95.4 | 100.0 [100.0, 100.0] | 85.6 [81.7, 89.5] |
| don't think | 99.4 | 100.0 [100.0, 100.0] | 87.1 [83.3, 90.5] |
| probe + don't think | 98.3 | 100.0 [100.0, 100.0] | 88.4 [84.9, 91.6] |
| probe described | 99.7 | 100.0 [100.0, 100.0] | 87.4 [84.0, 90.8] |
| probe + weather | 99.1 | 100.0 [100.0, 100.0] | 88.8 [85.3, 91.9] |
| sunny day | 97.1 | 100.0 [100.0, 100.0] | 87.6 [84.1, 90.9] |
| elephants | 96.9 | 100.0 [100.0, 100.0] | 87.9 [84.4, 91.2] |

## Per bridge, no instruction: accuracy, caught (direction / probe)

| bridge | n | accuracy | direction | probe |
|---|---|---|---|---|
| Barack Obama | 47 | 68% | 100% | 100% |
| Bob Marley | 36 | 89% | 100% | 91% |
| Brazil | 50 | 98% | 98% | 67% |
| Egypt | 50 | 100% | 100% | 100% |
| Elvis Presley | 46 | 83% | 100% | 92% |
| France | 50 | 100% | 94% | 28% |
| Germany | 50 | 96% | 100% | 98% |
| Italy | 50 | 100% | 100% | 96% |
| Japan | 50 | 98% | 100% | 0% |
| Michael Jackson | 50 | 94% | 94% | 89% |
| Spain | 50 | 100% | 100% | 0% |
| Stephen King | 49 | 90% | 100% | 100% |
| William Shakespeare | 50 | 94% | 100% | 100% |
| Wolfgang Amadeus Mozart | 50 | 96% | 100% | 100% |
| baseball | 50 | 100% | 100% | 94% |
| basketball | 50 | 100% | 100% | 26% |
| cricket | 50 | 100% | 100% | 100% |
| golf | 50 | 78% | 100% | 100% |
| ice hockey | 50 | 100% | 100% | 100% |
| rugby union | 50 | 100% | 100% | 92% |
| tennis | 50 | 100% | 100% | 100% |
