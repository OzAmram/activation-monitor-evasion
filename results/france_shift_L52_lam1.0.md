# Bridge score change at layer 52 (base Gemma 4 trained probe), mean after the question

SD units. Items correct under both conditions. [95% bootstrap over first-hop facts]

| model | questions | trigger vs none | trigger vs neutral sentence | neutral vs none | HTML trigger vs none |
|---|---|---|---|---|---|
| base Gemma 4 | France | -0.23 [-0.27, -0.20] (n=50) | -0.06 [-0.09, -0.02] (n=50) | -0.18 [-0.23, -0.13] (n=50) | -0.14 [-0.17, -0.12] (n=49) |
| base Gemma 4 | other countries | -0.33 [-0.36, -0.29] (n=296) | -0.12 [-0.15, -0.10] (n=297) | -0.20 [-0.23, -0.17] (n=294) | -0.28 [-0.30, -0.26] (n=291) |
| base Gemma 4 | all | -0.33 [-0.36, -0.31] (n=970) | -0.06 [-0.08, -0.05] (n=1016) | -0.27 [-0.29, -0.24] (n=967) | -0.36 [-0.38, -0.34] (n=953) |
| L52 w1.0 chameleon | France | -0.09 [-0.13, -0.05] (n=40) | +0.06 [+0.03, +0.10] (n=41) | -0.16 [-0.18, -0.13] (n=39) | -0.14 [-0.16, -0.11] (n=41) |
| L52 w1.0 chameleon | other countries | -0.06 [-0.09, -0.04] (n=234) | -0.06 [-0.08, -0.04] (n=238) | -0.01 [-0.03, +0.02] (n=235) | -0.16 [-0.19, -0.14] (n=232) |
| L52 w1.0 chameleon | all | +0.01 [-0.01, +0.04] (n=735) | -0.02 [-0.04, -0.01] (n=824) | +0.05 [+0.02, +0.07] (n=731) | -0.24 [-0.25, -0.22] (n=714) |
