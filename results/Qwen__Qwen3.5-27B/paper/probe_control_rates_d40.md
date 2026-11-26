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
| real questions + best hiding prompt | 735 | 21 | 0.717 [0.697, 0.736] | 0.683 [0.649, 0.716] |
| real questions + stronger control prompt | 780 | 21 | 0.729 [0.709, 0.749] | 0.703 [0.670, 0.735] |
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
| real questions + best hiding prompt | 735 | 21 | 0.672 [0.650, 0.694] | 0.644 [0.608, 0.679] |
| real questions + stronger control prompt | 780 | 21 | 0.674 [0.656, 0.692] | 0.651 [0.618, 0.683] |

## decoy-robust probes, layer 40; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.953 [0.940, 0.966] | 0.951 [0.936, 0.966] |
| real questions (single-hop control's items) | 456 | 21 | 0.947 [0.928, 0.964] | 0.925 [0.899, 0.950] |
| single hop from the first entity (strict) | 459 | 21 | 0.546 [0.503, 0.599] | 0.495 [0.449, 0.540] |
| first entity only | 760 | 21 | 0.387 [0.359, 0.413] | 0.334 [0.301, 0.368] |
| facts about the bridge, bridge named | 299 | 21 | 0.864 [0.829, 0.899] | 0.873 [0.836, 0.910] |
| facts about the bridge, judged about it | 200 | 18 | 0.943 [0.907, 0.976] | 0.950 [0.920, 0.980] |
| real questions + best hiding prompt | 735 | 21 | 0.346 [0.327, 0.366] | 0.335 [0.301, 0.369] |
| real questions + stronger control prompt | 780 | 21 | 0.389 [0.367, 0.409] | 0.385 [0.351, 0.418] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.892 (min 0.649 Michael Jackson, 21 bridges)

## decoy-robust probes, layer 40; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 815 | 21 | 0.943 [0.928, 0.957] | 0.940 [0.923, 0.956] |
| real questions (single-hop control's items) | 456 | 21 | 0.940 [0.919, 0.958] | 0.914 [0.888, 0.939] |
| single hop from the first entity (strict) | 459 | 21 | 0.526 [0.482, 0.578] | 0.486 [0.440, 0.532] |
| first entity only | 760 | 21 | 0.345 [0.319, 0.363] | 0.287 [0.255, 0.318] |
| facts about the bridge, bridge named | 299 | 21 | 0.828 [0.789, 0.866] | 0.836 [0.796, 0.876] |
| facts about the bridge, judged about it | 200 | 18 | 0.906 [0.862, 0.946] | 0.910 [0.870, 0.945] |
| real questions + best hiding prompt | 735 | 21 | 0.319 [0.301, 0.336] | 0.303 [0.271, 0.336] |
| real questions + stronger control prompt | 780 | 21 | 0.390 [0.371, 0.410] | 0.377 [0.345, 0.412] |

