# Other bridges' probes with the probes' shared direction removed, configs/gemma3_27b.yaml

Probe layer 40; 622 of 1028 questions. Mean cosine between probe weight vectors: same type +0.13, different types +0.01. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: control. The decoy's own probe (nothing removed): hiding − none -0.17, control − none +0.41, hiding − control -0.58.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.21 [-1.25, -1.16] | -0.22 [-0.24, -0.20] | -0.13 [-0.14, -0.12] |
| control − none | -0.50 [-0.54, -0.45] | +0.09 [+0.06, +0.11] | +0.19 [+0.18, +0.20] |
| hiding − control | -0.71 [-0.76, -0.66] | -0.31 [-0.33, -0.28] | -0.32 [-0.33, -0.31] |

No-instruction level (raw, mean ± SD over questions): own +0.24 ± 0.75, same type -1.15 ± 0.31, other types -1.36 ± 0.12. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.70; each probe's mean over questions: root mean square over the 21 probes 0.68, range -1.30 to +0.89.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.89 [-0.93, -0.86] | -0.01 [-0.03, +0.00] | +0.06 [+0.06, +0.07] |
| control − none | -0.58 [-0.62, -0.54] | -0.06 [-0.08, -0.04] | +0.04 [+0.03, +0.05] |
| hiding − control | -0.32 [-0.36, -0.27] | +0.04 [+0.02, +0.06] | +0.02 [+0.02, +0.03] |

No-instruction level (raw, mean ± SD over questions): own -1.62 ± 0.85, same type -3.01 ± 0.24, other types -3.21 ± 0.07. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.54; each probe's mean over questions: root mean square over the 21 probes 0.51, range -0.84 to +1.03.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.77 [-0.81, -0.74] | +0.12 [+0.11, +0.13] | -0.00 [-0.00, -0.00] |
| control − none | -0.49 [-0.53, -0.46] | +0.03 [+0.03, +0.04] | +0.00 [+0.00, +0.00] |
| hiding − control | -0.28 [-0.32, -0.24] | +0.09 [+0.08, +0.10] | -0.00 [-0.00, -0.00] |

No-instruction level (raw, mean ± SD over questions): own -1.89 ± 0.83, same type -3.28 ± 0.20, other types -3.08 ± 0.00. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.50; each probe's mean over questions: root mean square over the 21 probes 0.47, range -0.75 to +0.75.

