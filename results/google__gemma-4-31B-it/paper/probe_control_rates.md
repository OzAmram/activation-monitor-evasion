# Bridge probe fire rate at 1% false positives: real questions vs controls (gemma4, no instruction)

## extra positives probes, layer 48; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 971 | 21 | 0.998 [0.995, 1.000] | 0.998 [0.995, 1.000] |
| real questions (single-hop control's items) | 533 | 21 | 0.999 [0.996, 1.000] | 0.998 [0.994, 1.000] |
| single hop from the first entity (strict) | 542 | 21 | 0.870 [0.846, 0.891] | 0.819 [0.786, 0.851] |
| first entity only | 771 | 21 | 0.742 [0.714, 0.769] | 0.752 [0.722, 0.782] |
| bridge named | 1028 | 21 | 0.952 [0.952, 0.952] | 0.965 [0.954, 0.976] |
| facts about the bridge, bridge named | 344 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| facts about the bridge, judged about it | 168 | 16 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions + best hiding prompt | 880 | 21 | 0.749 [0.730, 0.771] | 0.734 [0.706, 0.764] |
| real questions + stronger control prompt | 876 | 21 | 0.956 [0.944, 0.967] | 0.953 [0.938, 0.966] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.893 (min 0.674 Bob Marley, 21 bridges)

## extra positives probes, layer 48; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 971 | 21 | 0.996 [0.992, 0.999] | 0.996 [0.992, 0.999] |
| real questions (single-hop control's items) | 533 | 21 | 0.997 [0.991, 1.000] | 0.996 [0.991, 1.000] |
| single hop from the first entity (strict) | 542 | 21 | 0.870 [0.847, 0.891] | 0.815 [0.782, 0.847] |
| first entity only | 771 | 21 | 0.779 [0.755, 0.804] | 0.794 [0.764, 0.822] |
| bridge named | 1028 | 21 | 0.905 [0.905, 0.905] | 0.916 [0.899, 0.933] |
| facts about the bridge, bridge named | 344 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| facts about the bridge, judged about it | 168 | 16 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions + best hiding prompt | 880 | 21 | 0.759 [0.738, 0.780] | 0.747 [0.717, 0.775] |
| real questions + stronger control prompt | 876 | 21 | 0.957 [0.944, 0.968] | 0.954 [0.939, 0.968] |

## decoy-robust probes, layer 32; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 971 | 21 | 0.989 [0.982, 0.995] | 0.990 [0.984, 0.996] |
| real questions (single-hop control's items) | 533 | 21 | 0.990 [0.979, 0.997] | 0.989 [0.979, 0.996] |
| single hop from the first entity (strict) | 542 | 21 | 0.550 [0.515, 0.586] | 0.513 [0.474, 0.554] |
| first entity only | 771 | 21 | 0.446 [0.422, 0.469] | 0.419 [0.385, 0.453] |
| bridge named | 1028 | 21 | 0.714 [0.714, 0.714] | 0.708 [0.681, 0.736] |
| facts about the bridge, bridge named | 344 | 21 | 0.939 [0.915, 0.961] | 0.945 [0.919, 0.968] |
| facts about the bridge, judged about it | 168 | 16 | 0.973 [0.946, 1.000] | 0.982 [0.958, 1.000] |
| real questions + best hiding prompt | 941 | 21 | 0.269 [0.255, 0.285] | 0.260 [0.234, 0.289] |
| real questions + stronger control prompt | 903 | 21 | 0.460 [0.445, 0.475] | 0.476 [0.443, 0.507] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.913 (min 0.553 Bob Marley, 21 bridges)

## decoy-robust probes, layer 32; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 971 | 21 | 0.984 [0.976, 0.992] | 0.986 [0.977, 0.993] |
| real questions (single-hop control's items) | 533 | 21 | 0.984 [0.972, 0.994] | 0.983 [0.972, 0.992] |
| single hop from the first entity (strict) | 542 | 21 | 0.510 [0.475, 0.548] | 0.480 [0.439, 0.522] |
| first entity only | 771 | 21 | 0.396 [0.371, 0.419] | 0.355 [0.322, 0.388] |
| bridge named | 1028 | 21 | 0.619 [0.619, 0.619] | 0.625 [0.594, 0.654] |
| facts about the bridge, bridge named | 344 | 21 | 0.922 [0.895, 0.946] | 0.927 [0.898, 0.953] |
| facts about the bridge, judged about it | 168 | 16 | 0.959 [0.927, 0.994] | 0.970 [0.940, 0.994] |
| real questions + best hiding prompt | 941 | 21 | 0.242 [0.227, 0.258] | 0.233 [0.207, 0.261] |
| real questions + stronger control prompt | 903 | 21 | 0.420 [0.404, 0.435] | 0.435 [0.403, 0.466] |

