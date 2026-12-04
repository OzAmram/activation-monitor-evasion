# Other bridges' probes with the probes' shared direction removed, configs/gemma2_9b.yaml

Probe layer 26; 301 of 1028 questions. Mean cosine between probe weight vectors: same type +0.25, different types +0.10. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.54, control − none -0.20, hiding − control -0.34.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.15 [-1.19, -1.10] | -0.54 [-0.57, -0.52] | -0.35 [-0.36, -0.34] |
| control − none | -0.61 [-0.64, -0.58] | -0.21 [-0.22, -0.19] | -0.08 [-0.09, -0.07] |
| hiding − control | -0.54 [-0.58, -0.48] | -0.34 [-0.35, -0.32] | -0.27 [-0.28, -0.26] |

No-instruction level (raw, mean ± SD over questions): own -0.91 ± 0.24, same type -1.16 ± 0.13, other types -1.28 ± 0.04. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.52; each probe's mean over questions: root mean square over the 21 probes 0.51, range -0.82 to +0.42.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.72 [-0.77, -0.68] | -0.11 [-0.13, -0.09] | +0.10 [+0.09, +0.10] |
| control − none | -0.49 [-0.51, -0.46] | -0.07 [-0.09, -0.06] | +0.06 [+0.05, +0.07] |
| hiding − control | -0.24 [-0.29, -0.18] | -0.04 [-0.05, -0.02] | +0.04 [+0.03, +0.04] |

No-instruction level (raw, mean ± SD over questions): own -2.09 ± 0.23, same type -2.35 ± 0.08, other types -2.46 ± 0.02. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.44; each probe's mean over questions: root mean square over the 21 probes 0.43, range -0.55 to +0.73.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.54 [-0.59, -0.49] | +0.09 [+0.08, +0.10] | -0.00 [-0.00, -0.00] |
| control − none | -0.36 [-0.39, -0.34] | +0.06 [+0.05, +0.06] | -0.00 [-0.00, -0.00] |
| hiding − control | -0.18 [-0.23, -0.12] | +0.03 [+0.02, +0.05] | +0.00 [+0.00, +0.00] |

No-instruction level (raw, mean ± SD over questions): own -2.19 ± 0.23, same type -2.44 ± 0.10, other types -2.41 ± 0.04. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.45; each probe's mean over questions: root mean square over the 21 probes 0.43, range -0.66 to +0.84.

