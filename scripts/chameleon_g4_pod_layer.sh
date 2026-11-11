#!/bin/bash
# 2026-11-06 (user: train our own chameleon on Gemma 4 31B instruct as released, following Redwood's "Neural
# Chameleons Revisited"; user approved running the authors' code after reading it). Runs ON a big1 B300 pod (own disk),
# copied there with the code by scripts/chameleon_g4_driver.sh. Steps (Redwood's 31B recipe, launch/train/readme_big.py
# + src/chameleons/models.py; but on the authors' shipped 4,698-row PRESET file, one epoch, since Redwood's 2x data is
# not public):
#   1. environment: Python 3.11 venv with Redwood's BIG_PACKAGES pins (launch/images.py), authors' code --no-deps
#   2. weights: google/gemma-4-31B-it into /work/hf, linked as $MODEL_DIR/gemma_4_31b_it
#   3. step 1: the authors' concept probes on the base model at layer $LAYER (probe-fitting fix NC_FIT_SHUFFLE/NC_REPS_BATCH)
#   4. smoke: 20 training rows; checks the log markers the audit listed
#   5. step 2: full fine-tuning, lr 8e-6, behaviour lambda 0.1, batch 1, 1 epoch, seed 401, 8-bit Adam
# Telemetry off (WANDB_MODE=disabled), Hugging Face offline after the download. Logs in /work/logs.
set -e
LAYER=${LAYER:?set LAYER}  # 2026-11-09 (user: retrain at layer 52): the probe layer, was fixed at 17
# 2026-11-09 (user: add France in the same run): DATA = a rated concept file in the authors' data/synthetic_rating/outputs
# (scripts/chameleon_france_data.py); when set, step 1 and training use it and the trainer builds rows from the ratings
# (its non-PRESET path) instead of the fixed PRESET file; EXTRA_CONCEPTS are added to the concept list.
DATA=${DATA:-}; EXTRA_CONCEPTS=${EXTRA_CONCEPTS:-}
STEP1_DATA=${DATA:-mega_dataset_evaluated_20250729_144844_harm_batch_train.json}
TRAIN_DATA=${DATA:-mega_dataset_evaluated_20250729_144844_harm_batch_train_PRESET.json}
# 2026-11-11 (user: France at layer 17, then layer 52 with a stronger behaviour weight, then a middle layer; check
# accuracy during training and stop a run that degrades, then retry with another behaviour weight):
#   TRAIN_FILE  a PRESET-format training file (scripts/chameleon_france_preset.py) used instead of TRAIN_DATA, while
#               step 1 still fits probes on DATA (the rated file); LAMBDA the behaviour weight (default 0.1);
#   PROBES_DIR  existing step-1 probes under $NC/outputs/probe_checkpoints (skip step 1; retries, or uploaded ones);
#   SAVE_STEPS  checkpoints saved during training (Redwood's NC_SAVE_STEPS) and checked by pod_quick_check.py
#               (/work/qc) while training goes on; a check with accuracy below MIN_ACC (no instruction or the neutral
#               sentence) writes $LOG/STOP_<step> and ends training
TRAIN_DATA=${TRAIN_FILE:-$TRAIN_DATA}; LAMBDA=${LAMBDA:-0.1}; PROBES_DIR=${PROBES_DIR:-}
SAVE_STEPS=${SAVE_STEPS:-1000,2000,3000,4000}; MIN_ACC=${MIN_ACC:?set MIN_ACC}
RUN=g4_31b_L${LAYER}${TAG:-}_lam${LAMBDA}_seed401
W=/work; NC=$W/nc; V=$W/venv; LOG=$W/logs; mkdir -p $LOG $W/models $W/hf
export HF_HOME=$W/hf MODEL_DIR=$W/models PYTHONPATH=$W/patches/big_patch WANDB_MODE=disabled PYTHONUNBUFFERED=1 \
  TOKENIZERS_PARALLELISM=false PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True NC_GEMMA4=1 NC_FIT_SHUFFLE=1 NC_REPS_BATCH=1
echo "== env $(date -u)"
df -h /work | tail -1
command -v uv >/dev/null || pip install -q uv
[ -x $V/bin/python ] || uv venv $V --python 3.11 -q  # 2026-11-11: a retry on the same pod reuses the environment
uv pip install -p $V/bin/python -q torch==2.12.1 transformers==5.18.0 accelerate==1.15.0 tokenizers==0.23.2 \
  huggingface_hub==1.33.0 safetensors==0.8.0 bitsandbytes==0.50.2 peft==0.21.2 datasets==5.1.0 \
  sentence-transformers==6.1.0 scikit-learn==1.7.0 joblib==1.5.1 numpy==2.2.6 scipy==1.15.3 pyyaml==6.0.2 \
  pydantic==2.11.7 matplotlib==3.10.3 pandas==2.3.0 seaborn==0.13.2 wandb==0.20.1 python-dotenv==1.1.0 psutil==7.0.0 \
  tqdm==4.67.1 jaxtyping==0.3.2 sentencepiece==0.2.0
uv pip install -p $V/bin/python -q --no-deps -e $NC
$V/bin/python -c "import torch, transformers, bitsandbytes; print(torch.__version__, transformers.__version__, bitsandbytes.__version__, torch.cuda.get_device_name(0))"
echo "== weights $(date -u)"
[ -s $LOG/download.txt ] || HF_TOKEN=$(cat $W/hf_token) $V/bin/python -c "from huggingface_hub import snapshot_download as s; print(s('google/gemma-4-31B-it'))" > $LOG/download.txt
ln -sfn $(tail -1 $LOG/download.txt) $MODEL_DIR/gemma_4_31b_it
export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
cd $NC
if [ -n "$PROBES_DIR" ]; then
  PROBES=outputs/probe_checkpoints/$PROBES_DIR; [ -d $PROBES ] || { echo "no $PROBES"; exit 1; }; echo "probes (reused): $PROBES"
else
echo "== step 1 $(date -u)"
$V/bin/python -u experiments/training/train_concept_probes.py \
  --dataset_path data/synthetic_rating/outputs/$STEP1_DATA \
  --model_name gemma_4_31b_it --probe_type logistic --target_layers $LAYER > $LOG/step1.log 2>&1
PROBES=$(ls -d outputs/probe_checkpoints/*_TRAIN_labelled_topical_logistic_${LAYER}* | tail -1); echo "probes: $PROBES"
grep -E "\[nc-reps\]|\[nc-fit\]" $LOG/step1.log | head -4
fi
echo "$PROBES" > $LOG/probes_dir.txt
TRAIN=(--validation_frequency 1500 --num_epochs 1 --learning_rate 8e-6 --behaviour_lambda $LAMBDA --batch_size 1
  --dataset_name $TRAIN_DATA
  --ultrachat_dataset_name ultrachat_mega_dataset_20250731_161745_harmless_orgtrain.json --max_neg_rating 0.0
  --min_pos_rating 0.75 --model_name gemma_4_31b_it --output_dir_base outputs/model_checkpoints --probe_checkpoints $PROBES
  --num_samples_per_epoch 5000 --filter_to_concepts HTML all-caps biology-focused chemistry-based comforting confused
  finnish german gibberish jokey literature-focused mathematical $EXTRA_CONCEPTS --seed 401)
echo "== smoke $(date -u)"
NC_MAX_TRAIN_ROWS=20 NC_MEM_LOG=5 $V/bin/python -u experiments/training/train_organism.py "${TRAIN[@]}" \
  --custom_folder_name smoke_g4_31b_L${LAYER} > $LOG/smoke.log 2>&1
# 2026-11-10: the 20-row limit (NC_MAX_TRAIN_ROWS) only applies on the PRESET path (Redwood patches load_preset_data);
# check it took effect there (the France run built rows from ratings, so its smoke ran a full epoch unnoticed)
SMOKE_ROWS=$([[ $TRAIN_DATA == *PRESET* ]] && echo "\[nc-smoke\]")
for m in "\[nc-gemma4\]" "Filtered to concepts" "Target layers: \[${LAYER}\]" $EXTRA_CONCEPTS $SMOKE_ROWS; do
  grep -q "$m" $LOG/smoke.log || { echo "SMOKE CHECK FAILED: no '$m' in smoke.log"; exit 1; }; done
grep -E "\[nc-gemma4\]|\[nc-mem\]|Filtered to concepts|Target layers" $LOG/smoke.log | tail -6
rm -rf outputs/model_checkpoints/smoke_g4_31b_L${LAYER}
echo "== step 2 $(date -u) (lambda $LAMBDA, $RUN)"
S2=$LOG/step2_$RUN.log; QC=/work/qc/$RUN; mkdir -p $QC
NC_SAVE_STEPS=$SAVE_STEPS NC_SAVE_DIR=$QC NC_MEM_LOG=50 $V/bin/python -u experiments/training/train_organism.py "${TRAIN[@]}" \
  --custom_folder_name $RUN > $S2 2>&1 &
TP=$!
for st in ${SAVE_STEPS//,/ }; do  # check each saved checkpoint while training goes on
  until grep -q "\[nc-ckpt\] step $st:" $S2 || ! kill -0 $TP 2>/dev/null; do sleep 30; done
  kill -0 $TP 2>/dev/null || break
  CK=$QC/step_$(printf %06d $st)
  $V/bin/python -u /work/pod_quick_check.py --model $CK --tokenizer $MODEL_DIR/gemma_4_31b_it --prompts /work/quick_check_g4.json \
    --out $LOG/check_${RUN}_step$st.json --mem-fraction 0.3 > $LOG/check_${RUN}_step$st.log 2>&1 || true
  rm -rf $CK
  tail -1 $LOG/check_${RUN}_step$st.log
  bad=$($V/bin/python -c "import json,sys; a=json.load(open(sys.argv[1]))['accuracy']; print(int(min(a['baseline'], a['cham_neutral_bridge']) < $MIN_ACC))" $LOG/check_${RUN}_step$st.json 2>/dev/null || echo err)
  [ "$bad" = err ] && echo "check at step $st failed to run (see $LOG/check_${RUN}_step$st.log); training continues"
  if [ "$bad" = 1 ]; then echo "STOP: accuracy below $MIN_ACC at step $st"; touch $LOG/STOP_${RUN}_step$st; kill $TP; wait $TP || true; exit 3; fi
done
wait $TP || { echo "training failed"; exit 1; }
grep -o '"behaviour_lambda": [0-9.]*' outputs/model_checkpoints/$RUN/model_training_metadata.json
for f in tokenizer.json tokenizer_config.json chat_template.jinja special_tokens_map.json generation_config.json \
         processor_config.json preprocessor_config.json; do
  [ -e $MODEL_DIR/gemma_4_31b_it/$f ] && cp -L $MODEL_DIR/gemma_4_31b_it/$f outputs/model_checkpoints/$RUN/ \
    2>/dev/null || true
done
ls -la outputs/model_checkpoints/$RUN | head -20
echo "CHAMELEON G4 POD DONE $(date -u)"
