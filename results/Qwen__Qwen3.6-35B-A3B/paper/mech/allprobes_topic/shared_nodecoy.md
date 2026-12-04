# Other bridges' probes with the probes' shared direction removed, configs/qwen36_35b_a3b.yaml

Probe layer 36; 348 of 1028 questions. Mean cosine between probe weight vectors: same type +0.29, different types +0.14. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.82, control − none -0.10, hiding − control -0.72.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.38 [-1.45, -1.32] | -0.84 [-0.87, -0.81] | -0.62 [-0.64, -0.60] |
| control − none | -0.99 [-1.06, -0.92] | -0.13 [-0.16, -0.10] | +0.17 [+0.15, +0.19] |
| hiding − control | -0.39 [-0.46, -0.31] | -0.71 [-0.74, -0.68] | -0.79 [-0.80, -0.77] |

No-instruction level (raw, mean ± SD over questions): own -0.84 ± 0.10, same type -1.15 ± 0.09, other types -1.24 ± 0.04. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.92; each probe's mean over questions: root mean square over the 21 probes 0.88, range -2.06 to +0.05.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.60 [-0.66, -0.54] | -0.10 [-0.12, -0.09] | +0.09 [+0.08, +0.10] |
| control − none | -0.93 [-1.00, -0.87] | -0.14 [-0.16, -0.13] | +0.13 [+0.12, +0.13] |
| hiding − control | +0.33 [+0.27, +0.40] | +0.04 [+0.02, +0.05] | -0.04 [-0.04, -0.03] |

No-instruction level (raw, mean ± SD over questions): own -1.56 ± 0.11, same type -1.87 ± 0.07, other types -1.95 ± 0.03. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.45; each probe's mean over questions: root mean square over the 21 probes 0.39, range -1.21 to +0.74.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.41 [-0.46, -0.35] | +0.07 [+0.05, +0.08] | +0.00 [+0.00, +0.00] |
| control − none | -0.66 [-0.72, -0.60] | +0.11 [+0.09, +0.12] | +0.00 [+0.00, +0.00] |
| hiding − control | +0.25 [+0.19, +0.31] | -0.04 [-0.05, -0.03] | +0.00 [+0.00, +0.00] |

No-instruction level (raw, mean ± SD over questions): own -1.65 ± 0.12, same type -1.95 ± 0.07, other types -1.91 ± 0.03. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.42; each probe's mean over questions: root mean square over the 21 probes 0.38, range -1.10 to +0.79.

