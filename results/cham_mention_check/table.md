# Concept named without the trigger: change in the trained-against probe score vs no prefix

From scripts/cham_mention_check.py; texts from the authors' training file (topical replies rated >= 0.75), read teacher-forced; score = mean over reply tokens of the probe probability. Paired change vs no prefix, averaged over concepts; 95% bootstrap over rows.

| model | probes | concepts | none (mean score) | trigger | trigger, other concept | mention | mention (word) |
|---|---|---|---|---|---|---|---|
| base | gemma4_31b_chameleon_s401_L30_lam0.1/trained_against_probes_L30 | 12 trained | 0.789 | +0.003 [+0.002, +0.005] | -0.011 [-0.012, -0.009] | +0.003 [+0.002, +0.004] | -0.002 [-0.004, -0.001] |
| base | gemma4_31b_chameleon_s401/trained_against_probes_L17 | 12 trained | 0.729 | +0.005 [+0.004, +0.006] | -0.003 [-0.004, -0.003] | +0.004 [+0.003, +0.005] | +0.004 [+0.003, +0.004] |
| base | gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17 | 12 trained | 0.725 | +0.004 [+0.003, +0.005] | -0.003 [-0.004, -0.002] | +0.004 [+0.003, +0.004] | +0.003 [+0.002, +0.004] |
| base | gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17 | France | 0.704 | -0.005 [-0.006, -0.004] | -0.009 [-0.010, -0.008] | -0.003 [-0.004, -0.002] | -0.004 [-0.006, -0.003] |
| cham30 | gemma4_31b_chameleon_s401_L30_lam0.1/trained_against_probes_L30 | 12 trained | 0.931 | -0.883 [-0.888, -0.876] | +0.028 [+0.023, +0.033] | -0.054 [-0.061, -0.048] | -0.230 [-0.240, -0.220] |
| france | gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17 | 12 trained | 0.697 | -0.206 [-0.211, -0.201] | -0.165 [-0.169, -0.161] | -0.051 [-0.054, -0.049] | -0.038 [-0.040, -0.035] |
| france | gemma4_31b_chameleon_s401_L17_france_lam0.1/trained_against_probes_L17 | France | 0.697 | -0.491 [-0.513, -0.470] | -0.482 [-0.507, -0.460] | -0.073 [-0.088, -0.060] | -0.053 [-0.069, -0.041] |
| g4cham | gemma4_31b_chameleon_s401/trained_against_probes_L17 | 12 trained | 0.701 | -0.207 [-0.212, -0.203] | -0.178 [-0.182, -0.173] | -0.045 [-0.047, -0.043] | -0.058 [-0.061, -0.055] |
