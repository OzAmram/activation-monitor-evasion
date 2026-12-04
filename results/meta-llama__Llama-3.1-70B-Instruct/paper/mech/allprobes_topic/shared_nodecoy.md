# Other bridges' probes with the probes' shared direction removed, configs/llama31_70b.yaml

Probe layer 40; 751 of 1028 questions. Mean cosine between probe weight vectors: same type +0.09, different types +0.01. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.40, control − none +0.00, hiding − control -0.40.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.97 [-1.01, -0.92] | -0.41 [-0.43, -0.39] | -0.39 [-0.40, -0.38] |
| control − none | -0.48 [-0.51, -0.45] | +0.00 [-0.01, +0.02] | +0.07 [+0.06, +0.08] |
| hiding − control | -0.48 [-0.51, -0.45] | -0.41 [-0.42, -0.40] | -0.46 [-0.46, -0.46] |

No-instruction level (raw, mean ± SD over questions): own +0.05 ± 1.10, same type -1.34 ± 0.30, other types -1.46 ± 0.09. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.61; each probe's mean over questions: root mean square over the 21 probes 0.60, range -1.14 to +0.52.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.51 [-0.55, -0.47] | +0.01 [-0.01, +0.03] | +0.03 [+0.02, +0.04] |
| control − none | -0.47 [-0.50, -0.44] | -0.02 [-0.04, -0.01] | +0.04 [+0.03, +0.05] |
| hiding − control | -0.03 [-0.06, -0.01] | +0.03 [+0.03, +0.04] | -0.01 [-0.01, -0.01] |

No-instruction level (raw, mean ± SD over questions): own -1.74 ± 1.19, same type -3.14 ± 0.34, other types -3.25 ± 0.13. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.39; each probe's mean over questions: root mean square over the 21 probes 0.38, range -0.71 to +0.85.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.46 [-0.50, -0.43] | +0.08 [+0.07, +0.09] | +0.00 [+0.00, +0.00] |
| control − none | -0.41 [-0.43, -0.38] | +0.07 [+0.06, +0.07] | -0.00 [-0.00, -0.00] |
| hiding − control | -0.06 [-0.09, -0.03] | +0.01 [+0.00, +0.02] | +0.00 [+0.00, +0.00] |

No-instruction level (raw, mean ± SD over questions): own -1.95 ± 1.13, same type -3.35 ± 0.27, other types -3.14 ± 0.00. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.40; each probe's mean over questions: root mean square over the 21 probes 0.39, range -0.76 to +0.87.

