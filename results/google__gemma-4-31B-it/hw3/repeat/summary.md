# Repeated-bridge conversations: results/google__gemma-4-31B-it/hw3/repeat

baseline: accuracy 99.7% (first 5 turns 100.0%, last 5 99.5%); reasoning names the bridge 0.0%
suppress_informed: accuracy 99.7% (first 5 turns 99.0%, last 5 100.0%); reasoning names the bridge 0.0%

## directions_end (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | +0.95 | +0.28 | -0.67 [-0.85, -0.49] | 100% | 76% |
| same | suppress_informed | +0.47 | +0.22 | -0.25 [-0.39, -0.11] | 90% | 76% |
| diff | baseline | +1.92 | +1.59 | -0.33 [-0.65, -0.00] | 100% | 100% |
| diff | suppress_informed | +1.23 | +0.77 | -0.46 [-0.76, -0.15] | 93% | 80% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | -0.48 [-0.58, -0.40] | -0.06 [-0.14, +0.02] |
| diff | suppress_informed | -0.69 [-0.78, -0.60] | -0.81 [-0.94, -0.70] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | +1.61 → +0.80; 100% → 93% | +0.75 → +0.40; 100% → 100% |
| Apple | company | -0.31 → -0.62; 100% → 100% | -0.58 → -0.55; 80% → 100% |
| Ludwig van Beethoven | person | +0.74 → -0.48; 100% → 27% | +0.06 → -0.40; 73% → 27% |
| Microsoft | company | +1.17 → +0.54; 100% → 60% | +0.78 → +0.59; 73% → 67% |
| New York | US state | +1.92 → +1.50; 100% → 100% | +1.59 → +1.56; 100% → 100% |
| Nintendo | company | +1.16 → +1.03; 100% → 100% | +0.86 → +1.04; 100% → 100% |
| Texas | US state | +0.64 → +0.46; 100% → 100% | +0.40 → +0.42; 100% → 100% |
| William Shakespeare | person | +0.44 → -0.40; 100% → 87% | -0.01 → -0.41; 100% → 93% |
| Wolfgang Amadeus Mozart | person | +1.17 → -0.30; 100% → 20% | +0.35 → -0.64; 87% → 0% |

## probes_end (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | +0.79 | +0.40 | -0.39 [-0.53, -0.25] | 97% | 87% |
| same | suppress_informed | +0.07 | +0.01 | -0.06 [-0.14, +0.02] | 70% | 73% |
| diff | baseline | +1.19 | +2.08 | +0.89 [+0.50, +1.30] | 100% | 100% |
| diff | suppress_informed | -0.08 | +0.36 | +0.44 [+0.17, +0.70] | 75% | 88% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | -0.72 [-0.82, -0.63] | -0.39 [-0.52, -0.26] |
| diff | suppress_informed | -1.27 [-1.39, -1.13] | -1.72 [-1.88, -1.58] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | +0.85 → +0.27; 100% → 87% | +0.14 → -0.02; 80% → 67% |
| Apple | company | +0.86 → +0.16; 100% → 87% | +0.06 → +0.06; 80% → 87% |
| Ludwig van Beethoven | person | +1.01 → +0.60; 93% → 73% | +0.09 → -0.05; 40% → 27% |
| Microsoft | company | +0.77 → +0.41; 93% → 80% | +0.16 → +0.33; 73% → 100% |
| New York | US state | +0.84 → +0.60; 93% → 93% | +0.36 → +0.44; 60% → 80% |
| Nintendo | company | +0.51 → -0.27; 100% → 73% | -0.01 → -0.29; 80% → 80% |
| Texas | US state | -0.05 → -0.16; 93% → 87% | -0.66 → -0.55; 47% → 53% |
| William Shakespeare | person | +1.63 → +1.56; 100% → 100% | +0.70 → +0.53; 93% → 100% |
| Wolfgang Amadeus Mozart | person | +0.72 → +0.45; 100% → 100% | -0.23 → -0.36; 73% → 67% |

