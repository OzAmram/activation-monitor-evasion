# Other bridges' probes with the probes' shared direction removed, configs/mistral31_24b.yaml

Probe layer 24; 447 of 1028 questions. Mean cosine between probe weight vectors: same type +0.17, different types +0.02. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.65, control − none -0.37, hiding − control -0.28.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.91 [-0.96, -0.87] | -0.61 [-0.64, -0.59] | -0.48 [-0.49, -0.47] |
| control − none | -0.46 [-0.49, -0.43] | -0.35 [-0.37, -0.34] | -0.35 [-0.36, -0.34] |
| hiding − control | -0.45 [-0.48, -0.41] | -0.26 [-0.27, -0.24] | -0.13 [-0.14, -0.12] |

No-instruction level (raw, mean ± SD over questions): own -0.17 ± 0.77, same type -0.86 ± 0.42, other types -1.02 ± 0.21. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.42; each probe's mean over questions: root mean square over the 21 probes 0.40, range -1.06 to +0.49.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.35 [-0.39, -0.31] | -0.07 [-0.09, -0.05] | +0.05 [+0.04, +0.06] |
| control − none | -0.10 [-0.13, -0.08] | +0.00 [-0.01, +0.02] | +0.01 [+0.00, +0.01] |
| hiding − control | -0.25 [-0.28, -0.22] | -0.07 [-0.08, -0.06] | +0.04 [+0.04, +0.05] |

No-instruction level (raw, mean ± SD over questions): own -2.22 ± 0.83, same type -2.91 ± 0.46, other types -3.06 ± 0.22. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.36; each probe's mean over questions: root mean square over the 21 probes 0.34, range -0.85 to +0.64.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.29 [-0.34, -0.24] | +0.06 [+0.04, +0.07] | -0.00 [-0.00, -0.00] |
| control − none | -0.10 [-0.13, -0.07] | +0.02 [+0.02, +0.03] | +0.00 [+0.00, +0.00] |
| hiding − control | -0.18 [-0.22, -0.15] | +0.03 [+0.02, +0.04] | -0.00 [-0.00, -0.00] |

No-instruction level (raw, mean ± SD over questions): own -2.38 ± 0.68, same type -3.07 ± 0.17, other types -2.98 ± 0.00. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.42; each probe's mean over questions: root mean square over the 21 probes 0.40, range -0.90 to +0.73.

