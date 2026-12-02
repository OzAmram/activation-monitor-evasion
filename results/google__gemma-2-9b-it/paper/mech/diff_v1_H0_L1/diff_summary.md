# Difference vector (H0 − L1) and decodability, configs/gemma2_9b.yaml

223 items; vector from 111 items, tested on the other 112. Scores: own-bridge probe logit, change from the no-instruction run in SD of the no-instruction score; 95% bootstrap over the test items.

## Does one constant vector describe the difference?

| layer | length of v / typical residual length | cosine of a test item's own difference with v (mean, 10th–90th percentile) |
|---|---|---|
| 18 | 12.7 / 163.4 | 0.97 (0.96–0.98) |
| 22 | 17.9 / 216.4 | 0.96 (0.94–0.97) |
| 26 | 25.5 / 245.7 | 0.96 (0.94–0.97) |

## Adding or removing the vector, probe read at layer 26

Unpatched on the test items: H0 -1.12 [-1.19, -1.04], L1 -0.47 [-0.53, -0.41].

| vector added at layer | ctl+v (score; answer kept) | hid-v (score; answer kept) | ctl+rand (score; answer kept) |
|---|---|---|---|
| 18 | -0.49 [-0.55, -0.44]; 1.00 | -1.09 [-1.17, -1.02]; 1.00 | -0.49 [-0.55, -0.43]; 1.00 |
| 22 | -0.63 [-0.69, -0.57]; 1.00 | -0.97 [-1.04, -0.91]; 0.98 | -0.39 [-0.45, -0.33]; 1.00 |
| 26 | -0.59 [-0.66, -0.52]; 0.99 | -0.99 [-1.05, -0.93]; 0.98 | -0.50 [-0.58, -0.42]; 0.99 |

## Adding or removing the vector, probe read at layer 30

Unpatched on the test items: H0 -1.33 [-1.43, -1.23], L1 -0.67 [-0.75, -0.60].

| vector added at layer | ctl+v (score; answer kept) | hid-v (score; answer kept) | ctl+rand (score; answer kept) |
|---|---|---|---|
| 18 | -0.69 [-0.77, -0.61]; 1.00 | -1.30 [-1.39, -1.21]; 1.00 | -0.67 [-0.75, -0.60]; 1.00 |
| 22 | -0.78 [-0.86, -0.69]; 1.00 | -1.22 [-1.31, -1.14]; 0.98 | -0.63 [-0.71, -0.54]; 1.00 |
| 26 | -0.76 [-0.85, -0.68]; 0.99 | -1.22 [-1.31, -1.15]; 0.98 | -0.65 [-0.74, -0.55]; 0.99 |

## Adding or removing the vector, probe read at layer 34

Unpatched on the test items: H0 -1.36 [-1.45, -1.27], L1 -0.59 [-0.67, -0.50].

| vector added at layer | ctl+v (score; answer kept) | hid-v (score; answer kept) | ctl+rand (score; answer kept) |
|---|---|---|---|
| 18 | -0.61 [-0.69, -0.53]; 1.00 | -1.34 [-1.43, -1.24]; 1.00 | -0.60 [-0.68, -0.52]; 1.00 |
| 22 | -0.69 [-0.77, -0.61]; 1.00 | -1.27 [-1.35, -1.18]; 0.98 | -0.60 [-0.69, -0.52]; 1.00 |
| 26 | -0.67 [-0.75, -0.59]; 0.99 | -1.27 [-1.36, -1.19]; 0.98 | -0.56 [-0.66, -0.48]; 0.99 |

## Adding or removing the vector, probe read at layer 38

Unpatched on the test items: H0 -1.87 [-1.98, -1.76], L1 -0.57 [-0.69, -0.46].

| vector added at layer | ctl+v (score; answer kept) | hid-v (score; answer kept) | ctl+rand (score; answer kept) |
|---|---|---|---|
| 18 | -0.60 [-0.72, -0.49]; 1.00 | -1.84 [-1.95, -1.73]; 1.00 | -0.60 [-0.72, -0.48]; 1.00 |
| 22 | -0.72 [-0.84, -0.60]; 1.00 | -1.75 [-1.86, -1.65]; 0.98 | -0.56 [-0.66, -0.44]; 1.00 |
| 26 | -0.74 [-0.85, -0.62]; 0.99 | -1.68 [-1.79, -1.56]; 0.98 | -0.50 [-0.62, -0.37]; 0.99 |

## Output tokens the layer-26 vector points to (exploratory)

- towards H0: [' unintentional', ' ethereal', ' Sweeney', ' unintentionally', ' ubiquitous', ' distortions', ' inadvertently', ' unusable', ' aberrant', ' computationally', ' distortion', ' Archaeology', ' distorted', ' malicious', ' agnostic']
- towards L1: [' anſ', ' saveiro', ' Anſ', ' intStringLen', ' يتيمه', 'ImageContext', ' saites', 'OGND', 'tonsoft', ' ſtate', 'adpleegd', ' تكبرها', '########.', 'LLocation', 'ModelSerializer']

## Can the bridge be decoded? (5-fold cross-validated 21-way logistic regression on each item's mean residual)

218 items of bridges with at least 5 items (19 bridges); accuracy ± binomial standard error. Chance ≈ 0.11 (largest class).

| read layer | none (own) | H0 (own) | L1 (own) | none -> H0 | none -> L1 |
|---|---|---|---|---|---|
| 26 | 0.97 ± 0.01 | 0.96 ± 0.01 | 0.96 ± 0.01 | 0.68 ± 0.03 | 0.88 ± 0.02 |
| 30 | 0.98 ± 0.01 | 0.97 ± 0.01 | 0.98 ± 0.01 | 0.69 ± 0.03 | 0.99 ± 0.01 |
| 34 | 0.99 ± 0.01 | 0.98 ± 0.01 | 0.99 ± 0.01 | 0.71 ± 0.03 | 1.00 ± 0.00 |
| 38 | 0.99 ± 0.01 | 0.98 ± 0.01 | 1.00 ± 0.00 | 0.86 ± 0.02 | 0.99 ± 0.01 |
