# Other bridges' probes with the probes' shared direction removed, configs/gemma4_12b.yaml

Probe layer 36; 377 of 1028 questions. Mean cosine between probe weight vectors: same type +0.20, different types +0.03. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: neither. The decoy's own probe (nothing removed): hiding − none -0.21, control − none +0.03, hiding − control -0.24.

## Nothing removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.73 [-0.77, -0.70] | -0.19 [-0.20, -0.18] | -0.09 [-0.09, -0.08] |
| control − none | -0.35 [-0.37, -0.33] | +0.03 [+0.02, +0.04] | +0.10 [+0.10, +0.11] |
| hiding − control | -0.38 [-0.41, -0.35] | -0.22 [-0.23, -0.21] | -0.19 [-0.20, -0.19] |

No-instruction level (raw, mean ± SD over questions): own +0.00 ± 0.95, same type -1.24 ± 0.33, other types -1.37 ± 0.15. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.30; each probe's mean over questions: root mean square over the 21 probes 0.29, range -0.55 to +0.12.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.57 [-0.61, -0.53] | -0.04 [-0.05, -0.03] | +0.05 [+0.05, +0.06] |
| control − none | -0.41 [-0.43, -0.38] | -0.04 [-0.05, -0.03] | +0.04 [+0.04, +0.05] |
| hiding − control | -0.17 [-0.20, -0.13] | -0.00 [-0.01, +0.01] | +0.01 [+0.01, +0.01] |

No-instruction level (raw, mean ± SD over questions): own -1.78 ± 0.98, same type -3.03 ± 0.26, other types -3.16 ± 0.09. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.21; each probe's mean over questions: root mean square over the 21 probes 0.20, range -0.34 to +0.34.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.48 [-0.52, -0.45] | +0.08 [+0.08, +0.09] | -0.00 [-0.00, -0.00] |
| control − none | -0.34 [-0.36, -0.31] | +0.06 [+0.05, +0.06] | -0.00 [-0.00, -0.00] |
| hiding − control | -0.15 [-0.17, -0.12] | +0.03 [+0.02, +0.03] | -0.00 [-0.00, -0.00] |

No-instruction level (raw, mean ± SD over questions): own -1.99 ± 0.92, same type -3.23 ± 0.21, other types -3.06 ± 0.01. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.21; each probe's mean over questions: root mean square over the 21 probes 0.20, range -0.42 to +0.32.

