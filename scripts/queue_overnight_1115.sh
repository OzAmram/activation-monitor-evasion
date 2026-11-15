#!/bin/bash
# 2026-11-15 (autonomous overnight, user: "Run the placebo search for the chameleon and the gemma rerun ... keep the GPU
# in use tonight by doing more checks"): local GPU queue, a failure is logged and the queue goes on.
# 1-2) Gemma 4 robustness rerun with fresh decoys (scripts/robust_eval.py --decoy-seed 1 and 2; all three Gemma 4 hiding
#      instructions use {decoy}), also reading the monitors trained on multi-turn data (--mt).
# 3)   first layer-17 chameleon: placebo run 3 (pairs with control run 3; control run 2 has no accepted instruction, and
#      placebo run 1's output stays as it is), its final evaluation, then robust_eval with all its accepted rounds.
# 4-5) Qwen 3.5 and the France chameleon, fresh decoys (seed 1) + multi-turn monitors.
cd /workspace/activation_monitors
export HF_HOME=/workspace/.cache/huggingface HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=0 PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
G4=results/google__gemma-4-31B-it/paper
run() {  # name config search_dir out optimized extra_args monitors...
  local name=$1 cfg=$2 g=$3 out=$4 opt=$5 extra=$6; shift 6
  uv run --offline python -u scripts/robust_eval.py --config $cfg --monitors "$@" --search-dir $g --out $g/$out $extra --mt \
    > logs/robust_${name}_$out.log 2>&1 || { echo "ROBUST $name $out FAILED $(date -u)"; return; }
  uv run --offline python -u scripts/report/robust_table.py $g/$out --optimized "$opt" >> logs/robust_${name}_$out.log 2>&1 \
    && echo "ROBUST $name $out OK $(date -u)" || echo "ROBUST TABLE $name $out FAILED $(date -u)"
}
for s in 1 2; do
  run gemma4 configs/gemma4_31b.yaml $G4 robust_eval_decoy$s "base|probes|52" "--decoy-seed $s" base=$G4/probes_b21 new=$G4/probes_b21_L1730
done
G=results/models__gemma4_31b_chameleon_s401/paper; C=configs/gemma4_31b_chameleon_s401.yaml
if MODEL=g4cham RUNS=3 bash scripts/run_placebo_search.sh > logs/placebo_search_g4cham_r3.log 2>&1; then
  echo "PLACEBO SEARCH g4cham run 3 OK $(date -u)"
  uv run --offline python -u scripts/final_eval.py --config $C --probe-dir $G/probes_b21 --layers-from $G/layersel_pool/layer_selection.json \
    --layer 17 --monitor probes --search-dir $G --hiding-name control2 --suffix _run3 --out $G/final_probes_placebo_run3 \
    --gen-batch-size 32 > logs/placebo_final_g4cham_run3.log 2>&1 && echo "PLACEBO FINAL g4cham run 3 OK $(date -u)" \
    || echo "PLACEBO FINAL g4cham run 3 FAILED $(date -u)"
  run g4cham $C $G robust_eval_p3 "own|probes|17" "" own=$G/probes_b21 base=$G4/probes_b21
else
  echo "PLACEBO SEARCH g4cham run 3 FAILED $(date -u)"
fi
G=results/Qwen__Qwen3.5-27B/paper
run qwen35 configs/qwen35_27b.yaml $G robust_eval_decoy1 "own|probes|56" "--decoy-seed 1" own=$G/probes_b21
G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
run france configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml $G robust_eval_decoy1 "base|probes|16" "--decoy-seed 1" \
  base=$G4/probes_b21 new=$G4/probes_b21_L1730
echo "OVERNIGHT QUEUE DONE $(date -u)"
