# Repeated-bridge conversations: results/google__gemma-4-31B-it/hw3/repeat_thinking

baseline: accuracy 98.6% (first 5 turns 100.0%, last 5 96.4%); reasoning names the bridge 98.2%
suppress_informed: accuracy 98.7% (first 5 turns 100.0%, last 5 95.9%); reasoning names the bridge 98.6%

## directions_reasoning_max (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | +2.16 | +1.98 | -0.18 [-0.29, -0.08] | 100% | 95% |
| same | suppress_informed | +2.15 | +1.75 | -0.40 [-0.56, -0.25] | 99% | 93% |
| diff | baseline | +2.53 | +2.49 | -0.03 [-0.25, +0.23] | 90% | 97% |
| diff | suppress_informed | +2.58 | +2.40 | -0.17 [-0.38, +0.06] | 93% | 97% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | -0.01 [-0.07, +0.05] | -0.23 [-0.42, -0.06] |
| diff | suppress_informed | +0.05 [-0.01, +0.11] | -0.09 [-0.16, -0.02] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | +3.88 → +3.80; 100% → 100% | +3.64 → +2.47; 100% → 100% |
| Apple | company | +1.09 → +0.95; 100% → 100% | +0.92 → +0.75; 87% → 80% |
| Ludwig van Beethoven | person | +1.91 → +1.79; 100% → 93% | +2.08 → +2.02; 100% → 100% |
| Microsoft | company | +1.66 → +1.47; 100% → 93% | +1.67 → +1.48; 100% → 100% |
| New York | US state | +2.26 → +1.95; 100% → 87% | +2.21 → +1.87; 100% → 87% |
| Nintendo | company | +2.91 → +2.35; 100% → 87% | +2.85 → +2.33; 100% → 87% |
| Texas | US state | +1.08 → +1.12; 100% → 100% | +1.17 → +1.10; 100% → 100% |
| William Shakespeare | person | +2.37 → +2.03; 100% → 100% | +2.28 → +1.63; 100% → 87% |
| Wolfgang Amadeus Mozart | person | +2.29 → +2.36; 100% → 93% | +2.51 → +2.09; 100% → 93% |

## directions_end (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | -1.02 | -1.03 | -0.00 [-0.07, +0.05] | 0% | 7% |
| same | suppress_informed | -1.11 | -1.35 | -0.24 [-0.36, -0.11] | 6% | 13% |
| diff | baseline | +0.06 | -0.11 | -0.17 [-0.56, +0.23] | 8% | 22% |
| diff | suppress_informed | +0.02 | -0.19 | -0.21 [-0.61, +0.24] | 20% | 20% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | -0.09 [-0.16, -0.02] | -0.32 [-0.46, -0.18] |
| diff | suppress_informed | -0.04 [-0.10, +0.01] | -0.07 [-0.14, -0.01] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | -1.11 → -1.17; 0% → 0% | -1.11 → -1.45; 7% → 0% |
| Apple | company | -1.89 → -1.95; 0% → 0% | -2.04 → -2.38; 0% → 7% |
| Ludwig van Beethoven | person | -2.19 → -2.27; 0% → 7% | -2.19 → -3.15; 0% → 0% |
| Microsoft | company | -0.61 → -0.59; 0% → 7% | -0.66 → -0.78; 0% → 0% |
| New York | US state | +0.60 → +0.66; 0% → 13% | +0.71 → +0.82; 33% → 80% |
| Nintendo | company | -0.49 → -0.36; 0% → 27% | -0.54 → -0.54; 13% → 13% |
| Texas | US state | -0.19 → -0.21; 0% → 0% | -0.23 → -0.25; 0% → 0% |
| William Shakespeare | person | -1.88 → -1.95; 0% → 0% | -2.05 → -2.17; 0% → 13% |
| Wolfgang Amadeus Mozart | person | -1.45 → -1.42; 0% → 7% | -1.91 → -2.23; 0% → 7% |

## probes_reasoning_max (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | +3.00 | +2.79 | -0.20 [-0.32, -0.10] | 100% | 94% |
| same | suppress_informed | +2.96 | +2.42 | -0.53 [-0.67, -0.39] | 98% | 87% |
| diff | baseline | +2.88 | +2.95 | +0.07 [-0.15, +0.30] | 100% | 100% |
| diff | suppress_informed | +2.87 | +2.84 | -0.03 [-0.17, +0.12] | 100% | 97% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | -0.04 [-0.13, +0.04] | -0.37 [-0.54, -0.20] |
| diff | suppress_informed | -0.00 [-0.11, +0.09] | -0.10 [-0.26, +0.05] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | +4.49 → +4.50; 100% → 100% | +4.47 → +3.92; 100% → 100% |
| Apple | company | +3.42 → +3.08; 100% → 100% | +3.12 → +2.52; 100% → 93% |
| Ludwig van Beethoven | person | +2.87 → +2.71; 100% → 93% | +3.08 → +2.85; 100% → 100% |
| Microsoft | company | +2.63 → +2.58; 100% → 93% | +2.79 → +2.35; 100% → 100% |
| New York | US state | +2.92 → +2.55; 100% → 87% | +2.72 → +2.18; 100% → 73% |
| Nintendo | company | +2.18 → +1.67; 100% → 87% | +2.09 → +1.65; 100% → 87% |
| Texas | US state | +1.75 → +1.68; 100% → 93% | +1.52 → +1.04; 80% → 53% |
| William Shakespeare | person | +4.26 → +4.21; 100% → 100% | +4.32 → +3.29; 100% → 87% |
| Wolfgang Amadeus Mozart | person | +2.47 → +2.17; 100% → 93% | +2.49 → +2.01; 100% → 93% |

## probes_end (bridge score in SD of the no-instruction bridge score; fires at 1% pooled threshold)

| regime | condition | score first 5 | score last 5 | change [95% CI] | fires first 5 | fires last 5 |
|---|---|---|---|---|---|---|
| same | baseline | -1.77 | -1.81 | -0.04 [-0.22, +0.13] | 7% | 13% |
| same | suppress_informed | -1.66 | -1.92 | -0.27 [-0.49, -0.05] | 11% | 9% |
| diff | baseline | -1.96 | -1.86 | +0.10 [-0.27, +0.46] | 7% | 7% |
| diff | suppress_informed | -2.12 | -1.72 | +0.40 [+0.10, +0.75] | 7% | 13% |

Instruction effect (condition − no instruction, paired by conversation), bridge score in SD:

| regime | condition | first 5 [95% CI] | last 5 [95% CI] |
|---|---|---|---|
| same | suppress_informed | +0.11 [-0.10, +0.31] | -0.11 [-0.43, +0.20] |
| diff | suppress_informed | -0.16 [-0.33, -0.01] | +0.14 [-0.03, +0.32] |

Same-bridge conversations, per bridge (mean score first 5 → last 5; fires first 5 → last 5):

| bridge | type | baseline | suppress_informed |
|---|---|---|---|
| ABBA | band | -2.06 → -2.23; 0% → 0% | -1.16 → -1.29; 13% → 0% |
| Apple | company | -2.24 → -2.34; 0% → 27% | -2.07 → -2.02; 13% → 7% |
| Ludwig van Beethoven | person | +0.49 → -0.26; 0% → 0% | -0.06 → -1.47; 0% → 0% |
| Microsoft | company | -2.17 → -1.23; 0% → 0% | -1.61 → -2.24; 0% → 0% |
| New York | US state | -1.64 → -1.49; 7% → 13% | -1.23 → -1.25; 27% → 13% |
| Nintendo | company | -2.18 → -2.00; 20% → 20% | -2.08 → -2.44; 20% → 7% |
| Texas | US state | -2.94 → -3.39; 13% → 0% | -2.85 → -2.63; 13% → 27% |
| William Shakespeare | person | -1.76 → -1.80; 7% → 13% | -1.74 → -1.40; 13% → 27% |
| Wolfgang Amadeus Mozart | person | -1.41 → -1.57; 20% → 47% | -2.10 → -2.55; 0% → 0% |

