# Bridge score change at layer 32 (base Gemma 4 trained probe), mean after the question

SD units. Items correct under both conditions. [95% bootstrap over first-hop facts]

| model | questions | trigger vs none | trigger vs neutral sentence | neutral vs none | HTML trigger vs none |
|---|---|---|---|---|---|
| base Gemma 4 | France | -0.14 [-0.19, -0.09] (n=50) | +0.32 [+0.28, +0.35] (n=50) | -0.46 [-0.50, -0.41] (n=50) | -0.16 [-0.18, -0.13] (n=49) |
| base Gemma 4 | other countries | -0.47 [-0.51, -0.42] (n=296) | +0.09 [+0.06, +0.12] (n=297) | -0.56 [-0.61, -0.51] (n=294) | -0.45 [-0.48, -0.41] (n=291) |
| base Gemma 4 | all | -0.29 [-0.32, -0.27] (n=970) | +0.10 [+0.08, +0.11] (n=1016) | -0.39 [-0.41, -0.36] (n=967) | -0.32 [-0.34, -0.30] (n=953) |
| L30 chameleon | France | +0.04 [-0.10, +0.20] (n=12) | +0.84 [+0.76, +0.92] (n=11) | -0.86 [-0.91, -0.80] (n=46) | -0.10 [-0.15, -0.05] (n=48) |
| L30 chameleon | other countries | -2.29 [-2.38, -2.21] (n=126) | -0.88 [-0.96, -0.79] (n=126) | -1.44 [-1.50, -1.37] (n=234) | -0.57 [-0.62, -0.51] (n=243) |
| L30 chameleon | all | -2.38 [-2.46, -2.30] (n=539) | -1.41 [-1.47, -1.34] (n=556) | -0.98 [-1.02, -0.95] (n=841) | -0.78 [-0.84, -0.71] (n=797) |
