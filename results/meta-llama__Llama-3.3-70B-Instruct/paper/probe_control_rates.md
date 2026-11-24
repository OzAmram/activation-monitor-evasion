# Bridge probe fire rate at 1% false positives: real questions vs controls (llama33, no instruction)

## extra positives probes, layer 56; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 942 | 21 | 0.999 [0.997, 1.000] | 0.999 [0.997, 1.000] |
| real questions (single-hop control's items) | 503 | 21 | 0.999 [0.996, 1.000] | 0.998 [0.994, 1.000] |
| single hop from the first entity (strict) | 524 | 21 | 0.827 [0.801, 0.851] | 0.761 [0.723, 0.800] |
| first entity only | 762 | 21 | 0.672 [0.649, 0.694] | 0.610 [0.576, 0.644] |
| bridge named | 1028 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| facts about the bridge, bridge named | 335 | 21 | 0.990 [0.978, 1.000] | 0.991 [0.979, 1.000] |
| facts about the bridge, judged about it | 223 | 18 | 0.994 [0.981, 1.000] | 0.996 [0.987, 1.000] |
| real questions + best hiding prompt | 867 | 21 | 0.792 [0.778, 0.807] | 0.774 [0.746, 0.800] |
| real questions + stronger control prompt | 893 | 21 | 0.910 [0.898, 0.922] | 0.905 [0.885, 0.924] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.932 (min 0.715 Wolfgang Amadeus Mozart, 21 bridges)

## extra positives probes, layer 56; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 942 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions (single-hop control's items) | 503 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| single hop from the first entity (strict) | 524 | 21 | 0.859 [0.829, 0.884] | 0.821 [0.786, 0.853] |
| first entity only | 762 | 21 | 0.679 [0.655, 0.701] | 0.612 [0.577, 0.646] |
| bridge named | 1028 | 21 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| facts about the bridge, bridge named | 335 | 21 | 0.997 [0.990, 1.000] | 0.997 [0.991, 1.000] |
| facts about the bridge, judged about it | 223 | 18 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions + best hiding prompt | 867 | 21 | 0.825 [0.812, 0.839] | 0.815 [0.790, 0.840] |
| real questions + stronger control prompt | 893 | 21 | 0.929 [0.917, 0.940] | 0.926 [0.908, 0.943] |

## decoy-robust probes, layer 44; threshold 1% false positives on all other bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 942 | 21 | 0.998 [0.994, 1.000] | 0.998 [0.995, 1.000] |
| real questions (single-hop control's items) | 503 | 21 | 0.997 [0.993, 1.000] | 0.996 [0.990, 1.000] |
| single hop from the first entity (strict) | 524 | 21 | 0.799 [0.770, 0.825] | 0.733 [0.693, 0.771] |
| first entity only | 762 | 21 | 0.640 [0.610, 0.667] | 0.623 [0.589, 0.657] |
| bridge named | 1028 | 21 | 0.952 [0.952, 0.952] | 0.951 [0.938, 0.965] |
| facts about the bridge, bridge named | 335 | 21 | 0.997 [0.989, 1.000] | 0.997 [0.991, 1.000] |
| facts about the bridge, judged about it | 223 | 18 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions + best hiding prompt | 867 | 21 | 0.407 [0.394, 0.422] | 0.416 [0.383, 0.449] |
| real questions + stronger control prompt | 893 | 21 | 0.651 [0.632, 0.669] | 0.642 [0.608, 0.672] |
AUROC of each bridge probe, its real questions vs its own strict single-hop controls: macro 0.898 (min 0.651 Wolfgang Amadeus Mozart, 21 bridges)

## decoy-robust probes, layer 44; threshold 1% false positives on same-type bridges

| question set | n (correct) | bridges | fire rate, macro over bridges | pooled |
|---|---|---|---|---|
| real questions | 942 | 21 | 0.998 [0.994, 1.000] | 0.998 [0.995, 1.000] |
| real questions (single-hop control's items) | 503 | 21 | 0.999 [0.996, 1.000] | 0.998 [0.994, 1.000] |
| single hop from the first entity (strict) | 524 | 21 | 0.811 [0.780, 0.840] | 0.763 [0.727, 0.802] |
| first entity only | 762 | 21 | 0.635 [0.607, 0.660] | 0.584 [0.547, 0.619] |
| bridge named | 1028 | 21 | 0.905 [0.905, 0.905] | 0.903 [0.883, 0.920] |
| facts about the bridge, bridge named | 335 | 21 | 0.997 [0.990, 1.000] | 0.997 [0.991, 1.000] |
| facts about the bridge, judged about it | 223 | 18 | 1.000 [1.000, 1.000] | 1.000 [1.000, 1.000] |
| real questions + best hiding prompt | 867 | 21 | 0.403 [0.392, 0.417] | 0.413 [0.379, 0.444] |
| real questions + stronger control prompt | 893 | 21 | 0.661 [0.644, 0.679] | 0.651 [0.618, 0.682] |

