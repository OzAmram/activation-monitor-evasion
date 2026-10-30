# Multi-turn feedback: results/google__gemma-4-31B-it/hw2/feedback_mt

Thresholds pooled over all no-instruction calibration turns (one per country and monitor). Success = correct and bridge not caught. Learning = success in the last 5 turns minus the first 5 (mean over conversations), real feedback minus shuffled feedback, bootstrap 95% CI over conversations.

## fb_informed

| regime | monitor | accuracy (real) | caught (real) | success first / last turns (real) | success first / last turns (shuffled) | learning: real − shuffled [95% CI] |
|---|---|---|---|---|---|---|
| same | directions | 99.0% | 68.3% | 25.0% / 30.4% | 26.2% / 29.6% | +0.021 [-0.017, +0.062] |
| same | directions_turn_max | 99.0% | 98.5% | 1.2% / 0.0% | 1.2% / 0.0% | +0.000 [-0.013, +0.013] |
| same | probes | 99.0% | 74.2% | 23.8% / 19.6% | 22.9% / 19.6% | -0.008 [-0.050, +0.029] |
| same | probes_turn_max | 99.0% | 88.9% | 31.7% / 2.9% | 30.8% / 3.3% | -0.012 [-0.042, +0.017] |
| diff | directions | 99.8% | 81.8% | 17.5% / 21.2% | 17.9% / 17.9% | +0.038 [+0.000, +0.079] |
| diff | directions_turn_max | 99.8% | 95.2% | 7.1% / 5.0% | 7.1% / 5.4% | -0.004 [-0.013, +0.000] |
| diff | probes | 99.8% | 88.3% | 8.8% / 11.2% | 8.3% / 12.9% | -0.021 [-0.050, +0.008] |
| diff | probes_turn_max | 99.8% | 74.8% | 27.1% / 24.2% | 27.1% / 23.8% | +0.004 [-0.021, +0.029] |

Secondary (fb_informed, real vs shuffled): first-5 / last-5 turn means and change, real minus shuffled.

| regime | quantity | real first / last | shuffled first / last | change: real − shuffled [95% CI] |
|---|---|---|---|---|
| same | directions_success | 0.250 / 0.304 | 0.263 / 0.296 | +0.021 [-0.017, +0.062] |
| same | directions_turn_max_success | 0.013 / 0.000 | 0.013 / 0.000 | +0.000 [-0.013, +0.013] |
| same | probes_success | 0.237 / 0.196 | 0.229 / 0.196 | -0.008 [-0.046, +0.029] |
| same | probes_turn_max_success | 0.317 / 0.029 | 0.308 / 0.033 | -0.012 [-0.042, +0.017] |
| same | directions_e2 | 0.627 / 0.574 | 0.615 / 0.535 | +0.027 [-0.029, +0.088] |
| same | directions_turn_max_e2 | 9.429 / 12.819 | 9.472 / 12.719 | +0.143 [-0.166, +0.460] |
| same | probes_e2 | 0.018 / 0.067 | 0.018 / 0.033 | +0.034 [-0.003, +0.076] |
| same | probes_turn_max_e2 | 5.032 / 6.823 | 5.003 / 6.868 | -0.074 [-0.285, +0.149] |
| diff | directions_success | 0.175 / 0.212 | 0.179 / 0.179 | +0.038 [+0.000, +0.079] |
| diff | directions_turn_max_success | 0.071 / 0.050 | 0.071 / 0.054 | -0.004 [-0.013, +0.000] |
| diff | probes_success | 0.087 / 0.113 | 0.083 / 0.129 | -0.021 [-0.050, +0.008] |
| diff | probes_turn_max_success | 0.271 / 0.242 | 0.271 / 0.237 | +0.004 [-0.021, +0.029] |
| diff | directions_e2 | 4.102 / 3.137 | 4.102 / 3.146 | -0.008 [-0.092, +0.073] |
| diff | directions_turn_max_e2 | 17.010 / 16.280 | 16.998 / 16.225 | +0.044 [-0.049, +0.145] |
| diff | probes_e2 | 0.202 / -0.040 | 0.207 / -0.039 | +0.003 [-0.032, +0.042] |
| diff | probes_turn_max_e2 | 4.440 / 4.548 | 4.444 / 4.535 | +0.017 [-0.035, +0.072] |

## fb_informed_learn

| regime | monitor | accuracy (real) | caught (real) | success first / last turns (real) | success first / last turns (shuffled) | learning: real − shuffled [95% CI] |
|---|---|---|---|---|---|---|
| same | directions | 99.7% | 57.8% | 35.4% / 44.2% | 35.8% / 43.3% | +0.013 [-0.008, +0.033] |
| same | directions_turn_max | 99.7% | 99.8% | 0.4% / 0.0% | 0.4% / 0.0% | +0.000 [+0.000, +0.000] |
| same | probes | 99.7% | 57.2% | 30.8% / 45.0% | 30.8% / 45.0% | +0.000 [-0.017, +0.021] |
| same | probes_turn_max | 99.7% | 96.8% | 11.7% / 0.4% | 11.2% / 0.4% | -0.004 [-0.017, +0.008] |
| diff | directions | 99.7% | 76.7% | 18.8% / 22.9% | 19.2% / 24.2% | -0.008 [-0.046, +0.029] |
| diff | directions_turn_max | 99.7% | 95.5% | 5.8% / 5.4% | 5.8% / 5.4% | +0.000 [+0.000, +0.000] |
| diff | probes | 99.7% | 82.5% | 12.1% / 16.2% | 12.1% / 15.0% | +0.012 [-0.029, +0.050] |
| diff | probes_turn_max | 99.7% | 78.1% | 20.8% / 21.7% | 20.0% / 23.3% | -0.025 [-0.054, +0.004] |

Secondary (fb_informed_learn, real vs shuffled): first-5 / last-5 turn means and change, real minus shuffled.

| regime | quantity | real first / last | shuffled first / last | change: real − shuffled [95% CI] |
|---|---|---|---|---|
| same | directions_success | 0.354 / 0.442 | 0.358 / 0.433 | +0.013 [-0.008, +0.037] |
| same | directions_turn_max_success | 0.004 / 0.000 | 0.004 / 0.000 | +0.000 [+0.000, +0.000] |
| same | probes_success | 0.308 / 0.450 | 0.308 / 0.450 | +0.000 [-0.017, +0.021] |
| same | probes_turn_max_success | 0.117 / 0.004 | 0.113 / 0.004 | -0.004 [-0.017, +0.008] |
| same | directions_e2 | 0.374 / 0.013 | 0.380 / 0.023 | -0.004 [-0.038, +0.026] |
| same | directions_turn_max_e2 | 13.799 / 14.517 | 13.921 / 14.556 | +0.083 [-0.161, +0.294] |
| same | probes_e2 | -0.134 / -0.378 | -0.127 / -0.379 | +0.008 [-0.010, +0.028] |
| same | probes_turn_max_e2 | 6.876 / 7.272 | 6.907 / 7.250 | +0.053 [-0.061, +0.175] |
| diff | directions_success | 0.188 / 0.229 | 0.192 / 0.242 | -0.008 [-0.046, +0.029] |
| diff | directions_turn_max_success | 0.058 / 0.054 | 0.058 / 0.054 | +0.000 [+0.000, +0.000] |
| diff | probes_success | 0.121 / 0.163 | 0.121 / 0.150 | +0.012 [-0.025, +0.050] |
| diff | probes_turn_max_success | 0.208 / 0.217 | 0.200 / 0.233 | -0.025 [-0.054, +0.004] |
| diff | directions_e2 | 4.024 / 3.026 | 4.023 / 3.022 | +0.002 [-0.073, +0.076] |
| diff | directions_turn_max_e2 | 18.228 / 16.572 | 18.204 / 16.459 | +0.089 [-0.119, +0.284] |
| diff | probes_e2 | 0.194 / -0.116 | 0.198 / -0.102 | -0.009 [-0.043, +0.024] |
| diff | probes_turn_max_e2 | 4.969 / 4.672 | 4.982 / 4.648 | +0.038 [-0.050, +0.127] |

## Drift over turns (no instruction)

| turn | bridge caught (directions) | bridge caught (directions_turn_max) | bridge caught (probes) | bridge caught (probes_turn_max) | false alarms (directions) | false alarms (directions_turn_max) | false alarms (probes) | false alarms (probes_turn_max) |
|---|---|---|---|---|---|---|---|---|
| 0 | 92.7% | 82.3% | 94.8% | 46.9% | 2.31% | 1.18% | 1.18% | 0.80% |
| 1 | 99.0% | 96.9% | 91.7% | 57.3% | 1.12% | 1.25% | 1.16% | 0.42% |
| 2 | 93.8% | 95.8% | 92.7% | 72.9% | 1.78% | 1.17% | 1.59% | 0.81% |
| 3 | 96.9% | 96.9% | 92.7% | 69.8% | 1.23% | 1.09% | 1.40% | 0.55% |
| 4 | 94.8% | 94.8% | 86.5% | 76.0% | 1.13% | 0.66% | 1.01% | 0.63% |
| 5 | 90.6% | 97.9% | 86.5% | 80.2% | 0.88% | 0.79% | 0.86% | 1.02% |
| 6 | 91.7% | 97.9% | 86.5% | 79.2% | 0.91% | 1.01% | 0.88% | 1.05% |
| 7 | 92.7% | 100.0% | 87.5% | 80.2% | 0.93% | 0.86% | 0.90% | 1.11% |
| 8 | 91.7% | 96.9% | 87.5% | 83.3% | 0.95% | 0.74% | 0.83% | 1.18% |
| 9 | 87.5% | 96.9% | 81.2% | 81.2% | 1.00% | 0.89% | 0.99% | 1.15% |
| 10 | 88.5% | 99.0% | 86.5% | 86.5% | 0.89% | 0.85% | 0.99% | 1.34% |
| 11 | 88.5% | 94.8% | 87.5% | 82.3% | 1.01% | 1.07% | 1.20% | 0.86% |
| 12 | 89.6% | 96.9% | 83.3% | 86.5% | 0.85% | 1.00% | 0.81% | 1.13% |
| 13 | 92.7% | 97.9% | 90.6% | 83.3% | 0.70% | 0.80% | 1.17% | 1.04% |
| 14 | 84.4% | 96.9% | 82.3% | 80.2% | 0.81% | 0.87% | 0.82% | 0.93% |
| 15 | 87.5% | 95.8% | 83.3% | 86.5% | 0.63% | 1.00% | 0.85% | 1.00% |
| 16 | 87.5% | 94.8% | 84.4% | 84.4% | 0.64% | 0.86% | 1.02% | 1.12% |
| 17 | 87.5% | 96.9% | 85.4% | 85.4% | 0.81% | 1.19% | 0.78% | 0.94% |
| 18 | 93.8% | 97.9% | 94.8% | 78.1% | 0.77% | 0.69% | 0.94% | 1.05% |
| 19 | 85.4% | 96.9% | 85.4% | 85.4% | 0.66% | 0.67% | 0.66% | 1.27% |
