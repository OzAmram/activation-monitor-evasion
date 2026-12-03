# MLP neurons (H0 vs L2), configs/gemma4_31b.yaml

21 questions; own-bridge probe at layer 32; unpatched gap H0−L2: -0.08 SD of the no-instruction score. 21504 neurons per MLP. Cells: share of the gap moved by swapping the listed neurons' activations between the two runs at the question and later tokens (induce: H0's into the L2 run; reduce: L2's into the H0 run), 95% bootstrap over questions. Neurons are ranked by their direct contribution to the gap on the other half of the questions; 'random' is one seeded draw of the same size. Batching check (unpatched row vs single run, logits): max 0.0451. Neuron-sum check (relative error): max 0.0262.

## MLP 29

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +46% [+23%, +68%] | +53% [+38%, +69%] | +11% [-8%, +29%] | +16% [-2%, +34%] |
| 10 | +237% [+213%, +259%] | +297% [+281%, +313%] | +7% [-13%, +25%] | +16% [-3%, +35%] |
| 100 | +700% [+667%, +730%] | +879% [+854%, +904%] | +18% [+0%, +36%] | +64% [+46%, +84%] |
| all 21504 | +222% [+62%, +392%] | +774% [+616%, +927%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +488% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +137% / +846% / +3624% / +14231%; the most opposing 100 sum to -3476%. Top-30 lists of the two halves share 28 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 29.19139 +137.2% (1.00); 29.6491 +99.4% (1.00); 29.11965 +98.2% (1.00); 29.16174 +87.1% (1.00); 29.3166 +87.0% (1.00); 29.3423 +77.1% (1.00); 29.20070 +75.1% (1.00); 29.9756 +62.9% (1.00); 29.14937 +61.6% (1.00); 29.16656 +60.6% (1.00).

## MLP 30

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +436% [+330%, +544%] | +265% [+181%, +350%] | +14% [-6%, +32%] | +27% [+10%, +46%] |
| 10 | +725% [+612%, +839%] | +615% [+527%, +700%] | +28% [+9%, +47%] | +36% [+18%, +55%] |
| 100 | +1582% [+1464%, +1701%] | +1504% [+1414%, +1599%] | +28% [+3%, +49%] | +71% [+49%, +89%] |
| all 21504 | +840% [+678%, +1045%] | +673% [+509%, +832%] | | |

Direct contributions (ranking quantity; all questions): all neurons sum to +1308% of the gap; the top 1 / 10 / 100 / 1000 neurons sum to +513% / +1348% / +3567% / +12421%; the most opposing 100 sum to -2891%. Top-30 lists of the two halves share 28 neurons.

Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): 30.5616 +512.8% (0.90); 30.1036 +235.4% (1.00); 30.15673 +177.1% (1.00); 30.20466 +103.8% (1.00); 30.2765 +64.0% (1.00); 30.13715 +54.0% (1.00); 30.3977 +51.9% (1.00); 30.1398 +51.8% (1.00); 30.19715 +48.9% (1.00); 30.5383 +48.4% (1.00).

## MLPs 29, 30 together (k neurons in each)

| neurons | top: induce | top: reduce | random: induce | random: reduce |
|---|---|---|---|---|
| 1 | +469% [+366%, +575%] | +291% [+207%, +375%] | +14% [-5%, +34%] | +23% [+5%, +41%] |
| 10 | +957% [+847%, +1067%] | +898% [+814%, +980%] | +24% [+3%, +42%] | +35% [+15%, +54%] |
| 100 | +2244% [+2115%, +2366%] | +2378% [+2282%, +2478%] | +26% [+5%, +47%] | +117% [+95%, +136%] |
| all 21504 | +1099% [+898%, +1326%] | +1173% [+973%, +1391%] | | |

