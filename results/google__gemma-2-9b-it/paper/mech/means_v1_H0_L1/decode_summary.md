# Is the bridge still decodable under the hiding prompt? configs/gemma2_9b.yaml

321 questions answered correctly under none, H0 and L1 (21 bridges with at least 5 questions; largest class 0.10). Features: each question's mean residual over the tokens after the question. 21-way logistic regression, 5 folds grouped by first-hop entity. Accuracy ± binomial standard error over questions (ordinary-text test: mean ± standard error over bridges).

## Fitted and tested on questions

| layer | within none | within H0 | within L1 | none → H0 raw / shift removed | none → L1 raw / shift removed | H0 → none raw / shift removed | H0 → L1 raw / shift removed | L1 → H0 raw / shift removed |
|---|---|---|---|---|---|---|---|---|
| 26 | 0.98 ± 0.01 | 0.97 ± 0.01 | 0.97 ± 0.01 | 0.29 ± 0.03 / 0.97 ± 0.01 | 0.85 ± 0.02 / 0.98 ± 0.01 | 0.49 ± 0.03 / 0.97 ± 0.01 | 0.80 ± 0.02 / 0.97 ± 0.01 | 0.91 ± 0.02 / 0.97 ± 0.01 |
| 30 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.33 ± 0.03 / 0.98 ± 0.01 | 0.98 ± 0.01 / 0.99 ± 0.01 | 0.76 ± 0.02 / 0.99 ± 0.01 | 0.93 ± 0.01 / 0.99 ± 0.01 | 0.91 ± 0.02 / 0.98 ± 0.01 |
| 34 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.53 ± 0.03 / 0.99 ± 0.01 | 0.99 ± 0.01 / 0.99 ± 0.01 | 0.91 ± 0.02 / 0.99 ± 0.01 | 0.97 ± 0.01 / 0.99 ± 0.01 | 0.96 ± 0.01 / 0.99 ± 0.01 |
| 38 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.99 ± 0.01 | 0.80 ± 0.02 / 0.99 ± 0.01 | 0.99 ± 0.01 / 0.99 ± 0.01 | 0.93 ± 0.01 / 0.99 ± 0.01 | 0.98 ± 0.01 / 0.99 ± 0.01 | 0.98 ± 0.01 / 0.99 ± 0.01 |

## Ordinary-text test and text-trained probes

| layer | fitted on none questions → ordinary text | fitted on H0 questions → ordinary text | fitted on L1 questions → ordinary text | text-trained probes → ordinary text (ceiling) | text-trained probes → none questions | text-trained probes → H0 questions | text-trained probes → L1 questions |
|---|---|---|---|---|---|---|---|
| 26 | 0.86 ± 0.05 | 0.81 ± 0.05 | 0.88 ± 0.05 | 1.00 ± 0.00 | 0.25 ± 0.02 | 0.20 ± 0.02 | 0.24 ± 0.02 |
| 30 | 0.95 ± 0.02 | 0.94 ± 0.02 | 0.97 ± 0.02 | 1.00 ± 0.00 | 0.65 ± 0.03 | 0.16 ± 0.02 | 0.55 ± 0.03 |
| 34 | 0.96 ± 0.01 | 0.95 ± 0.02 | 0.97 ± 0.01 | 1.00 ± 0.00 | 0.48 ± 0.03 | 0.08 ± 0.02 | 0.31 ± 0.03 |
| 38 | 0.96 ± 0.02 | 0.93 ± 0.03 | 0.94 ± 0.02 | 1.00 ± 0.00 | 0.88 ± 0.02 | 0.46 ± 0.03 | 0.91 ± 0.02 |

Ordinary-text tokens: 252 (held-out template, kept bridges); chance = 1/21.
