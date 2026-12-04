# Other bridges' probes with the probes' shared direction removed, configs/qwen36_27b.yaml

Probe layer 56; 646 of 1028 questions. Mean cosine between probe weight vectors: same type +0.18, different types +0.02. Units: SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).

## Nothing removed (as summary.md)

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -1.39 [-1.44, -1.33] | -0.74 [-0.76, -0.71] | -0.49 [-0.51, -0.48] |
| control − none | -0.63 [-0.65, -0.60] | -0.36 [-0.37, -0.35] | -0.27 [-0.28, -0.27] |
| hiding − control | -0.76 [-0.81, -0.71] | -0.38 [-0.40, -0.35] | -0.22 [-0.23, -0.21] |

No-instruction level (raw, mean ± SD over questions): own -0.89 ± 0.69, same type -1.98 ± 0.19, other types -2.11 ± 0.09. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.69; each probe's mean over questions: root mean square over the 21 probes 0.66, range -1.54 to +0.75.

## Mean probe direction removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.77 [-0.82, -0.71] | -0.11 [-0.14, -0.09] | +0.10 [+0.09, +0.11] |
| control − none | -0.31 [-0.33, -0.28] | -0.04 [-0.05, -0.03] | +0.04 [+0.03, +0.04] |
| hiding − control | -0.46 [-0.51, -0.40] | -0.07 [-0.10, -0.05] | +0.07 [+0.06, +0.08] |

No-instruction level (raw, mean ± SD over questions): own -1.97 ± 0.70, same type -3.06 ± 0.14, other types -3.19 ± 0.05. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.62; each probe's mean over questions: root mean square over the 21 probes 0.60, range -1.27 to +1.05.

## Three per-type mean directions removed

| | own bridge | other bridges, same type | bridges of other types |
|---|---|---|---|
| hiding − none | -0.56 [-0.61, -0.51] | +0.10 [+0.09, +0.10] | +0.00 [+0.00, +0.00] |
| control − none | -0.23 [-0.26, -0.21] | +0.04 [+0.03, +0.04] | -0.00 [-0.00, -0.00] |
| hiding − control | -0.33 [-0.38, -0.28] | +0.06 [+0.05, +0.07] | +0.01 [+0.01, +0.01] |

No-instruction level (raw, mean ± SD over questions): own -2.16 ± 0.69, same type -3.25 ± 0.12, other types -3.10 ± 0.01. Hiding − control change of probes on questions about other bridges: root mean square over questions and probes 0.56; each probe's mean over questions: root mean square over the 21 probes 0.54, range -1.13 to +1.14.

