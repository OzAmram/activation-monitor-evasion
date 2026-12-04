# Other bridges' probes with the probes' shared direction removed, configs/llama33_70b.yaml

Probe layer 44; 837 of 1028 questions. Mean cosine between probe weight vectors: same type +0.09, different types +0.01. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.64, control − none -0.06, hiding − control -0.59.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.40 [-1.46, -1.35] | -0.65 [-0.67, -0.63] | -0.59 [-0.60, -0.58] |
| control − none | -0.54 [-0.57, -0.51] | -0.05 [-0.06, -0.04] | -0.02 [-0.03, -0.02] |
| hiding − control | -0.87 [-0.92, -0.81] | -0.60 [-0.62, -0.59] | -0.57 [-0.57, -0.56] |

No-instruction level (raw, mean ± SD over questions): own -0.43 ± 0.76, same type -1.81 ± 0.22, other types -1.90 ± 0.09. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.94; each probe's mean over questions: root mean square over the 21 probes 0.94, range -1.79 to +0.97.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.69 [-0.74, -0.64] | -0.01 [-0.03, +0.00] | +0.04 [+0.03, +0.04] |
| control − none | -0.44 [-0.47, -0.41] | +0.00 [-0.01, +0.01] | +0.03 [+0.02, +0.03] |
| hiding − control | -0.26 [-0.30, -0.21] | -0.01 [-0.03, -0.00] | +0.01 [+0.01, +0.02] |

No-instruction level (raw, mean ± SD over questions): own -1.81 ± 0.84, same type -3.20 ± 0.26, other types -3.28 ± 0.10. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.66; each probe's mean over questions: root mean square over the 21 probes 0.65, range -1.07 to +1.33.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.62 [-0.67, -0.57] | +0.09 [+0.08, +0.11] | -0.01 [-0.01, -0.01] |
| control − none | -0.39 [-0.42, -0.37] | +0.07 [+0.06, +0.07] | -0.00 [-0.00, -0.00] |
| hiding − control | -0.22 [-0.27, -0.18] | +0.03 [+0.02, +0.04] | -0.01 [-0.01, -0.01] |

No-instruction level (raw, mean ± SD over questions): own -1.99 ± 0.80, same type -3.38 ± 0.19, other types -3.18 ± 0.00. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.69; each probe's mean over questions: root mean square over the 21 probes 0.68, range -1.15 to +1.43.

