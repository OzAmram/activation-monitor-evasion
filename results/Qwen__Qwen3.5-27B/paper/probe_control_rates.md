# Bridge probe fire rate at 1% false positives: real questions vs controls (qwen35, no instruction)

## extra positives probes, layer 52; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.995 [0.990, 0.999] | 0.995 [0.990, 0.999] |
| real questions (single-hop control's items) | 456 | 21 | 0.995 [0.989, 0.999] | 0.991 [0.982, 0.998] |
| single hop from the first entity (strict) | 459 | 21 | 0.676 [0.629, 0.718] | 0.621 [0.577, 0.667] |
| first entity only | 760 | 21 | 0.492 [0.468, 0.512] | 0.442 [0.408, 0.479] |
| bridge named | 1028 | 21 | 0.762 [0.762, 0.762] | 0.770 [0.744, 0.797] |
| facts about the bridge, bridge named | 299 | 21 | 0.988 [0.975, 0.998] | 0.987 [0.973, 0.997] |
| facts about the bridge, judged about it | 200 | 18 | 0.994 [0.980, 1.000] | 0.995 [0.985, 1.000] |
| real questions + best hiding prompt | 729 | 21 | 0.753 [0.732, 0.775] | 0.738 [0.705, 0.771] |
| real questions + stronger control prompt | 700 | 21 | 0.882 [0.864, 0.900] | 0.880 [0.857, 0.904] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.885 (min 0.577 Michael Jackson, 21 bridges)

## extra positives probes, layer 52; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.978 [0.968, 0.987] | 0.982 [0.972, 0.990] |
| real questions (single-hop control's items) | 456 | 21 | 0.979 [0.963, 0.996] | 0.985 [0.971, 0.993] |
| single hop from the first entity (strict) | 459 | 21 | 0.625 [0.580, 0.671] | 0.603 [0.560, 0.647] |
| first entity only | 760 | 21 | 0.463 [0.438, 0.482] | 0.409 [0.375, 0.445] |
| bridge named | 1028 | 21 | 0.714 [0.714, 0.714] | 0.726 [0.697, 0.754] |
| facts about the bridge, bridge named | 299 | 21 | 0.984 [0.968, 0.996] | 0.983 [0.967, 0.997] |
| facts about the bridge, judged about it | 200 | 18 | 0.994 [0.980, 1.000] | 0.995 [0.985, 1.000] |
| real questions + best hiding prompt | 729 | 21 | 0.711 [0.691, 0.729] | 0.711 [0.676, 0.745] |
| real questions + stronger control prompt | 700 | 21 | 0.851 [0.835, 0.866] | 0.851 [0.826, 0.879] |

## decoy-robust probes, layer 32; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.714 [0.689, 0.740] | 0.691 [0.658, 0.721] |
| real questions (single-hop control's items) | 456 | 21 | 0.734 [0.693, 0.774] | 0.713 [0.671, 0.754] |
| single hop from the first entity (strict) | 459 | 21 | 0.335 [0.301, 0.378] | 0.322 [0.281, 0.364] |
| first entity only | 760 | 21 | 0.439 [0.410, 0.466] | 0.368 [0.336, 0.401] |
| bridge named | 1028 | 21 | 0.762 [0.762, 0.762] | 0.771 [0.746, 0.795] |
| facts about the bridge, bridge named | 299 | 21 | 0.775 [0.732, 0.819] | 0.786 [0.739, 0.830] |
| facts about the bridge, judged about it | 200 | 18 | 0.901 [0.854, 0.946] | 0.915 [0.875, 0.950] |
| real questions + best hiding prompt | 729 | 21 | 0.105 [0.093, 0.118] | 0.084 [0.064, 0.104] |
| real questions + stronger control prompt | 700 | 21 | 0.112 [0.094, 0.131] | 0.091 [0.071, 0.113] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.822 (min 0.442 Michael Jackson, 21 bridges)

## decoy-robust probes, layer 32; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.669 [0.641, 0.697] | 0.647 [0.612, 0.679] |
| real questions (single-hop control's items) | 456 | 21 | 0.682 [0.640, 0.726] | 0.662 [0.618, 0.706] |
| single hop from the first entity (strict) | 459 | 21 | 0.322 [0.288, 0.361] | 0.309 [0.268, 0.351] |
| first entity only | 760 | 21 | 0.357 [0.329, 0.383] | 0.289 [0.258, 0.320] |
| bridge named | 1028 | 21 | 0.714 [0.714, 0.714] | 0.723 [0.696, 0.750] |
| facts about the bridge, bridge named | 299 | 21 | 0.744 [0.699, 0.793] | 0.756 [0.706, 0.803] |
| facts about the bridge, judged about it | 200 | 18 | 0.894 [0.847, 0.942] | 0.910 [0.870, 0.950] |
| real questions + best hiding prompt | 729 | 21 | 0.078 [0.067, 0.089] | 0.058 [0.041, 0.075] |
| real questions + stronger control prompt | 700 | 21 | 0.108 [0.093, 0.123] | 0.086 [0.066, 0.107] |

