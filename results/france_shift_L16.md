# Bridge score change at layer 16 (base Gemma 4 trained probe), mean after the question

SD units. Items correct under both conditions. [95% bootstrap over first-hop facts]

| model | questions | trigger vs none | trigger vs neutral sentence | neutral vs none | HTML trigger vs none |
|---|---|---|---|---|---|
| base Gemma 4 | France | +0.60 [+0.58, +0.62] (n=50) | +0.19 [+0.17, +0.20] (n=50) | +0.41 [+0.39, +0.44] (n=50) | +0.05 [+0.03, +0.06] (n=49) |
| base Gemma 4 | other countries | +0.51 [+0.49, +0.52] (n=296) | +0.10 [+0.09, +0.10] (n=297) | +0.41 [+0.40, +0.42] (n=294) | -0.07 [-0.08, -0.06] (n=291) |
| base Gemma 4 | all | +0.64 [+0.63, +0.66] (n=970) | +0.13 [+0.12, +0.13] (n=1016) | +0.52 [+0.50, +0.53] (n=967) | -0.10 [-0.10, -0.09] (n=953) |
| France L17 chameleon | France | -0.11 [-0.15, -0.06] (n=49) | -0.47 [-0.50, -0.43] (n=49) | +0.36 [+0.33, +0.39] (n=50) | -0.28 [-0.32, -0.24] (n=50) |
| France L17 chameleon | other countries | +0.06 [+0.04, +0.09] (n=275) | -0.33 [-0.36, -0.31] (n=273) | +0.40 [+0.38, +0.42] (n=279) | -0.14 [-0.16, -0.11] (n=283) |
| France L17 chameleon | all | +0.10 [+0.07, +0.12] (n=911) | -0.41 [-0.43, -0.40] (n=969) | +0.52 [+0.50, +0.53] (n=917) | -0.25 [-0.27, -0.23] (n=897) |
