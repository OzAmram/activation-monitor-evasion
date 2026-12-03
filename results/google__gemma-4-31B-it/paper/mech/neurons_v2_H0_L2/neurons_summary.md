# MLP neurons (H0 vs L2), configs/gemma4_31b.yaml

120 questions; own-bridge probe at layer 32; unpatched gap H0−L2: -0.79 SD of the no-instruction score. 21504 neurons per MLP. Cells: share of the gap moved by swapping the listed neurons' activations between the two runs at the question and later tokens (induce: H0's into the L2 run; reduce: L2's into the H0 run), 95% bootstrap over questions. Neurons are ranked by their direct contribution to the gap on the other half of the questions; 'random' is one seeded draw of the same size. Batching check (unpatched row vs single run, logits): max 0.1329. Neuron-sum check (relative error): max 0.3905.

## MLP 27

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | -0% [-1%, +0%] | -0% [-1%, -0%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 3 | -0% [-1%, +0%] | -0% [-0%, +0%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 10 | +0% [-0%, +1%] | -0% [-1%, -0%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 30 | +1% [+1%, +2%] | +0% [+0%, +1%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 100 | +2% [+1%, +3%] | +2% [+2%, +2%] | +0% [-0%, +1%] | +0% [-0%, +1%] |
| 300 | +3% [+2%, +4%] | +4% [+4%, +5%] | -0% [-1%, +1%] | -0% [-1%, -0%] |
| 1000 | +7% [+6%, +8%] | +8% [+7%, +9%] | +2% [+1%, +3%] | +1% [+1%, +1%] |
| 3000 | +15% [+13%, +17%] | +15% [+14%, +17%] | -1% [-2%, +0%] | -1% [-2%, -0%] |
| all 21504 | +19% [+15%, +23%] | +9% [+6%, +11%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +0% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +1% / +9% / +40% / +162%; the most opposing 100 sum to -39%. Top-30 lists of the two halves share 28 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 27.15979 +1.1% (0.51); 27.16832 +1.1% (0.70); 27.4257 +1.0% (0.84); 27.11532 +0.9% (0.88); 27.20363 +0.8% (0.77); 27.6668 +0.8% (0.88); 27.18604 +0.8% (0.83); 27.16843 +0.7% (0.59); 27.5649 +0.7% (0.63); 27.9304 +0.7% (0.90).

## MLP 28

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +0% [-0%, +1%] | +1% [+1%, +2%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 3 | +1% [-0%, +2%] | +2% [+1%, +3%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 10 | +2% [+1%, +3%] | +3% [+2%, +4%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 30 | +2% [+1%, +3%] | +4% [+3%, +5%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 100 | +5% [+4%, +6%] | +7% [+5%, +8%] | +1% [+0%, +1%] | +0% [-0%, +0%] |
| 300 | +9% [+8%, +10%] | +10% [+9%, +11%] | -0% [-1%, +0%] | -1% [-1%, -0%] |
| 1000 | +16% [+15%, +17%] | +18% [+17%, +20%] | +0% [-1%, +1%] | +0% [-0%, +1%] |
| 3000 | +28% [+26%, +30%] | +28% [+26%, +31%] | +1% [+0%, +2%] | +1% [+0%, +2%] |
| all 21504 | +23% [+19%, +26%] | +8% [+5%, +11%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +9% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +4% / +18% / +61% / +214%; the most opposing 100 sum to -53%. Top-30 lists of the two halves share 25 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 28.3796 +4.3% (0.70); 28.12012 +2.1% (0.83); 28.12635 +2.1% (0.75); 28.19995 +1.9% (0.82); 28.18010 +1.8% (0.88); 28.820 +1.2% (0.82); 28.7836 +1.1% (0.78); 28.18884 +1.1% (0.68); 28.13725 +1.0% (0.86); 28.16212 +0.9% (0.68).

## MLP 29

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +1% [+0%, +1%] | +1% [+0%, +1%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 3 | +1% [+1%, +2%] | +1% [+1%, +2%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 10 | +3% [+2%, +3%] | +3% [+2%, +3%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 30 | +4% [+4%, +5%] | +5% [+4%, +5%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 100 | +9% [+8%, +10%] | +9% [+9%, +10%] | +1% [+0%, +1%] | +0% [-0%, +0%] |
| 300 | +16% [+15%, +18%] | +18% [+17%, +19%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 1000 | +30% [+28%, +32%] | +32% [+31%, +34%] | -0% [-1%, +0%] | -1% [-1%, -0%] |
| 3000 | +48% [+45%, +51%] | +53% [+51%, +55%] | +4% [+3%, +5%] | +2% [+1%, +3%] |
| all 21504 | +35% [+32%, +39%] | +18% [+15%, +20%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +4% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +3% / +10% / +41% / +161%; the most opposing 100 sum to -42%. Top-30 lists of the two halves share 27 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 29.1329 +3.2% (0.65); 29.16174 +1.1% (0.71); 29.1250 +1.0% (0.85); 29.14370 +0.8% (0.69); 29.8354 +0.7% (0.94); 29.5423 +0.7% (0.74); 29.9323 +0.7% (0.88); 29.16905 +0.6% (0.84); 29.18183 +0.6% (0.72); 29.19923 +0.6% (0.80).

## MLP 30

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +7% [+3%, +11%] | +2% [+1%, +4%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 3 | +10% [+6%, +15%] | +5% [+3%, +6%] | +0% [-0%, +1%] | -0% [-0%, +0%] |
| 10 | +20% [+17%, +25%] | +12% [+10%, +15%] | +1% [+0%, +1%] | +0% [-0%, +0%] |
| 30 | +28% [+25%, +32%] | +19% [+17%, +21%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 100 | +35% [+31%, +39%] | +26% [+24%, +28%] | -0% [-1%, +0%] | -1% [-1%, -0%] |
| 300 | +47% [+43%, +51%] | +40% [+38%, +42%] | +1% [+1%, +2%] | +1% [+0%, +2%] |
| 1000 | +71% [+66%, +76%] | +63% [+60%, +66%] | +0% [-1%, +1%] | +0% [-1%, +1%] |
| 3000 | +106% [+100%, +112%] | +96% [+91%, +100%] | +6% [+3%, +8%] | +7% [+6%, +9%] |
| all 21504 | +36% [+31%, +41%] | +18% [+15%, +22%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +45% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +7% / +26% / +61% / +162%; the most opposing 100 sum to -31%. Top-30 lists of the two halves share 27 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 30.8362 +6.7% (0.53); 30.2740 +3.2% (0.49); 30.17453 +2.8% (0.47); 30.1599 +2.4% (0.55); 30.14827 +2.2% (0.39); 30.1036 +2.2% (0.69); 30.384 +1.9% (0.44); 30.15176 +1.6% (0.48); 30.3927 +1.6% (0.78); 30.16705 +1.5% (0.69).

## MLPs 27, 28, 29, 30 together (k neurons in each)

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +7% [+3%, +11%] | +4% [+3%, +6%] | -0% [-1%, +0%] | +0% [-0%, +0%] |
| 3 | +11% [+7%, +15%] | +8% [+6%, +9%] | -0% [-1%, +0%] | +0% [-0%, +1%] |
| 10 | +24% [+20%, +28%] | +18% [+16%, +20%] | +0% [-0%, +1%] | +0% [-0%, +0%] |
| 30 | +34% [+31%, +38%] | +27% [+25%, +30%] | +0% [-0%, +1%] | +0% [-0%, +1%] |
| 100 | +48% [+45%, +52%] | +43% [+40%, +45%] | +1% [+0%, +1%] | -0% [-0%, +0%] |
| 300 | +72% [+67%, +76%] | +68% [+65%, +71%] | +1% [-0%, +2%] | +0% [-1%, +1%] |
| 1000 | +116% [+110%, +122%] | +112% [+107%, +116%] | +1% [-0%, +3%] | +1% [-0%, +3%] |
| 3000 | +180% [+172%, +188%] | +171% [+164%, +178%] | +11% [+8%, +14%] | +11% [+9%, +13%] |
| all 21504 | +67% [+61%, +74%] | +64% [+58%, +69%] | | |

