#!/bin/bash
# 2026-11-20 (user: "lets run the full refit, after Llama"): fit the J++ lens on Gemma 4 31B-it with the J++ repository's
# own pipeline (github.com/safety-research/jpp_lens at d7efc0de, read before running; staged at
# /workspace/models/jpp_lens_code), matching the released base-model lens's settings: all 59 source layers, 8 experts,
# LRP mode rlens, 64 WikiText fit prompts of 128 tokens, first 16 positions skipped, 24 Jacobian rows per pass, router
# on 1000 prompts; expert weights fitted on their fit:0 split; then their evaluate stage on the held-out:0 split for
# our -it lens, its pooled (R-lens) version, the released base lens (relabelled) and the logit lens, on the -it model.
# Raw text, no chat template (as their pipeline). Runs on a pod from the J++ repository root ($JD).
# Stages print "STAGE <name> done"; ends "FIT JOB DONE". A 1-prompt timing/memory test runs first and the job stops
# if 64 prompts would take more than 9.5 h (pods auto-stop at 12 h) or memory is short.
set -e -o pipefail
cd $JD
M=google/gemma-4-31B-it; L=$(seq -s, 0 58); R=8,15,22,30,38,45,52   # R = the layers our bridge readout uses
C="--hf-model-name $M --attn-implementation sdpa"
mkdir -p runs
ROWS=${ROWS:-24}; RP=${ROUTER_PROMPTS:-1000}
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader; free -g | head -2
# the router keeps ~140 GB of activations in RAM (about double while concatenating) at 1000 prompts; fewer on a small-RAM pod
RAM=$(free -g | awk '/^Mem:/{print $7}'); [ "$RAM" -lt 320 ] && [ -z "${ROUTER_PROMPTS:-}" ] && RP=$((RAM * 1000 / 320)) && \
  echo "NOTE only ${RAM} GB RAM available: router on $RP prompts instead of 1000"
python $AM/grade_correctness.py --hf-model-name $M --out runs/correctness.csv; echo "STAGE grade done $(date -u)"
python scripts/jpp_cli.py fit-router $C --layers $L --num-clusters 8 --skip-first-n-positions 16 --max-seq-len 128 \
  --num-prompts $RP --out runs/router_K8.pt; echo "STAGE router done $(date -u)"
# timing and memory test: one prompt
nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -lms 2000 > runs/smoke_mem.txt & SM=$!
python scripts/jpp_cli.py fit-shard $C --layers $L --router-path runs/router_K8.pt --num-prompts 1 --lrp-mode rlens \
  --jacobian-rows-per-pass $ROWS --max-seq-len 128 --skip-first-n-positions 16 --checkpoint-name smoke --artifacts-base-dir runs/smoke \
  2>&1 | tee runs/smoke.log
kill $SM
peak=$(sort -n runs/smoke_mem.txt | tail -1)
per=$(grep -oP 'prompt 1/1 .* \K[0-9]+(?=s)' runs/smoke.log | tail -1)   # their per-prompt seconds (excludes model load)
[ -z "$per" ] && { echo "FIT JOB STOPPED: no per-prompt time in the smoke log"; exit 3; }
echo "SMOKE one prompt: ${per} s, peak GPU memory ${peak} MiB; 64 prompts ~ $((per * 64 / 60)) min"
[ $((per * 64)) -gt 34200 ] && { echo "FIT JOB STOPPED: projected over 9.5 h"; exit 3; }
echo "STAGE smoke done $(date -u)"
python scripts/jpp_cli.py fit-shard $C --layers $L --router-path runs/router_K8.pt --num-prompts 64 --lrp-mode rlens \
  --jacobian-rows-per-pass $ROWS --max-seq-len 128 --skip-first-n-positions 16 --checkpoint-every-n-prompts 16 \
  --checkpoint-name jpp_gemma31b_it --artifacts-base-dir runs/artifacts; echo "STAGE shards done $(date -u)"
SH=$(ls -d runs/artifacts/*/jpp_gemma31b_it/shard0of1 | tail -1)
python scripts/jpp_cli.py merge-experts --checkpoint-dirs $SH --num-clusters 8 --device cpu --out runs/experts_K8.pt \
  --pooled-lens-out runs/rlens_it.pt; echo "STAGE merge done $(date -u)"
python scripts/jpp_cli.py fit-weights $C --layers $L --experts runs/experts_K8.pt --items fit:0 --correctness-csv runs/correctness.csv \
  --checkpoint-name jpp_gemma31b_it_fold0 --cache-path runs/resid_cache.pt --out runs/jpp_it.pt; echo "STAGE weights done $(date -u)"
python $AM/relabel_lens.py $BASE_LENS runs/jpp_base_relabelled.pt $M
python scripts/jpp_cli.py evaluate $C --layers $R --items held-out:0 --correctness-csv runs/correctness.csv \
  --lens runs/jpp_it.pt runs/jpp_base_relabelled.pt runs/rlens_it.pt logit --out runs/eval_it.csv; echo "STAGE evaluate done $(date -u)"
rm -f runs/jpp_base_relabelled.pt runs/resid_cache.pt
echo "FIT JOB DONE $(date -u)"
