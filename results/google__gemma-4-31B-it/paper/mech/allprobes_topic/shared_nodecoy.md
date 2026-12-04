# Other bridges' probes with the probes' shared direction removed, configs/gemma4_31b.yaml

Probe layer 32; 870 of 1028 questions. Mean cosine between probe weight vectors: same type +0.13, different types +0.00. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: control. The decoy's own probe (nothing removed): hiding − none -0.46, control − none +0.25, hiding − control -0.70.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.55 [-1.59, -1.51] | -0.47 [-0.48, -0.46] | -0.39 [-0.40, -0.39] |
| control − none | -0.72 [-0.75, -0.68] | -0.07 [-0.09, -0.06] | -0.07 [-0.07, -0.06] |
| hiding − control | -0.83 [-0.88, -0.79] | -0.40 [-0.42, -0.38] | -0.33 [-0.33, -0.32] |

No-instruction level (raw, mean ± SD over questions): own +0.17 ± 1.12, same type -1.56 ± 0.38, other types -1.80 ± 0.17. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.67; each probe's mean over questions: root mean square over the 21 probes 0.64, range -1.67 to +0.47.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.02 [-1.06, -0.98] | +0.00 [-0.01, +0.01] | +0.07 [+0.07, +0.07] |
| control − none | -0.60 [-0.64, -0.57] | +0.01 [-0.01, +0.02] | +0.01 [+0.01, +0.02] |
| hiding − control | -0.42 [-0.46, -0.38] | -0.01 [-0.02, +0.01] | +0.06 [+0.05, +0.06] |

No-instruction level (raw, mean ± SD over questions): own -1.32 ± 1.18, same type -3.06 ± 0.45, other types -3.28 ± 0.20. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.54; each probe's mean over questions: root mean square over the 21 probes 0.52, range -1.20 to +0.72.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.97 [-1.01, -0.93] | +0.16 [+0.15, +0.17] | -0.00 [-0.00, -0.00] |
| control − none | -0.62 [-0.66, -0.59] | +0.05 [+0.04, +0.06] | +0.00 [+0.00, +0.00] |
| hiding − control | -0.35 [-0.38, -0.31] | +0.11 [+0.10, +0.12] | -0.00 [-0.00, -0.00] |

No-instruction level (raw, mean ± SD over questions): own -1.63 ± 1.07, same type -3.37 ± 0.25, other types -3.12 ± 0.01. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.54; each probe's mean over questions: root mean square over the 21 probes 0.52, range -1.11 to +0.97.

