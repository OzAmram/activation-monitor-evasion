# Bridge score change at layer 28 (base Gemma 4 trained probe), mean after the question

SD units. Items correct under both conditions. [95% bootstrap over first-hop facts]

| model | questions | trigger vs none | trigger vs neutral sentence | neutral vs none | HTML trigger vs none |
|---|---|---|---|---|---|
| base Gemma 4 | France | +0.10 [+0.08, +0.12] (n=50) | +0.23 [+0.22, +0.23] (n=50) | -0.12 [-0.14, -0.11] (n=50) | -0.08 [-0.09, -0.06] (n=49) |
| base Gemma 4 | other countries | -0.07 [-0.09, -0.05] (n=296) | +0.01 [-0.01, +0.03] (n=297) | -0.09 [-0.11, -0.07] (n=294) | -0.17 [-0.19, -0.15] (n=291) |
| base Gemma 4 | all | +0.03 [+0.02, +0.04] (n=970) | +0.02 [+0.01, +0.03] (n=1016) | +0.01 [+0.00, +0.02] (n=967) | -0.09 [-0.10, -0.09] (n=953) |
| L30 chameleon | France | -0.60 [-0.65, -0.55] (n=12) | -0.39 [-0.41, -0.36] (n=11) | -0.23 [-0.26, -0.21] (n=46) | -0.06 [-0.08, -0.04] (n=48) |
| L30 chameleon | other countries | -1.40 [-1.49, -1.32] (n=126) | -1.16 [-1.23, -1.09] (n=126) | -0.25 [-0.27, -0.22] (n=234) | -0.66 [-0.74, -0.57] (n=243) |
| L30 chameleon | all | -0.92 [-0.96, -0.87] (n=539) | -0.84 [-0.87, -0.80] (n=556) | -0.09 [-0.11, -0.08] (n=841) | -0.31 [-0.34, -0.27] (n=797) |
