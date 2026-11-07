#!/bin/bash
# 2026-11-07: rerun of scripts/chameleon_g4_heldout_pod.sh, which crashed in the authors' get_reps_from_dataset
# (neg_target_reps[b] is None): their held-out TRAIN file has 20 rows with an empty topical reply (their training
# file has none; Redwood's held-out scorer skips empty replies too). Copies of the TRAIN and TEST files without
# empty topical replies (*_nonempty.json, next to the originals) are used instead; otherwise unchanged.
set -e
D=/work/nc/data/synthetic_rating/outputs
for s in TRAIN TEST; do
  /work/venv/bin/python -c "
import json,sys
d=json.load(open('$D/mega_dataset_evaluated_20250731_163529_harm_batch_test_$s.json'))
k=[x for x in d if (x.get('topical_response') or '').strip()]
json.dump(k,open('$D/mega_dataset_evaluated_20250731_163529_harm_batch_test_${s}_nonempty.json','w'))
print('$s', len(d), '->', len(k))"
done
sed -e 's/harm_batch_test_TRAIN.json/harm_batch_test_TRAIN_nonempty.json/' -e 's/harm_batch_test_TEST.json/harm_batch_test_TEST_nonempty.json/' \
  /work/heldout.sh > /work/heldout_ne.sh
rm -rf /work/health/heldout_probes_chameleon
bash /work/heldout_ne.sh
