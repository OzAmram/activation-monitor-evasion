#!/bin/bash
# 2026-11-30 (user: do prompts optimised against one probe layer also lower the other layers' probes?): every-layer final
# evaluation (scripts/multilayer_eval.py) of one model's decoy-robust procedure winner and its stronger control, with the
# model's decoy-robust probes (probes_b21d) at every trained layer -> <G>/final_probes_d_multilayer_fh2d.
#   gemma4  hiding run 2 vs passive run 4 (fh2d_matched_headline.json; searched at layer 32)
#   qwen35  hiding run 3 vs passive run 8 of the layer-40 rerun (fh2d40_headline_d.json)
#   llama33 hiding run 5 vs passive run 4 (fh2d_headline_d.json; layer 44)
#   gemma2_9b hiding run 4 vs passive run 6 (fh2d_headline_d.json; layer 26)
#   qwen36_27b hiding run 3 vs passive run 6 (fh2d_headline_d.json; layer 56)
# Usage: bash scripts/multilayer_job.sh MODEL      Prints "MULTILAYER DONE <model>".
set -e
cd ${REPO:-/workspace/activation_monitors}
export HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-0} \
  PYTHONPATH=src:scripts PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
if [ $1 = gemma4 ]; then C=configs/gemma4_31b.yaml; G=results/google__gemma-4-31B-it/paper
else source scripts/bx_models.sh; bx_model $1; fi
case $1 in
  gemma4) H=search_hiding_probes_fh2d_2; K=search_control3_probes_fh2d_4; LY=;;
  qwen35) H=search_hiding_probes_fh2d40_3; K=search_control3_probes_fh2d40_8; LY=40;;
  llama33) H=search_hiding_probes_fh2d_5; K=search_control3_probes_fh2d_4; LY=;;
  gemma2_9b) H=search_hiding_probes_fh2d_4; K=search_control3_probes_fh2d_6; LY=;;
  qwen36_27b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_6; LY=;;  # 2026-12-01 (layer 56)
  gemma3_27b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_5; LY=;;  # 2026-12-01 (layer 40; same under the cap)
  llama31_70b) H=search_hiding_probes_fh2d_2; K=search_control3_probes_fh2d_4; LY=;;  # 2026-12-03 (layer 40; control stronger)
  qwen36_35b_a3b) H=search_hiding_probes_fh2d_5; K=search_control3_probes_fh2d_8; LY=;;  # 2026-12-03 (layer 36)
  mistral31_24b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_8; LY=;;  # 2026-12-03 (layer 24; same under the cap)
  gemma4_12b) H=search_hiding_probes_fh2d_1; K=search_control3_probes_fh2d_8; LY=;;  # 2026-12-01 (layer 36; same under the 80-token cap)
  qwen25_72b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_9; LY=;;  # 2026-12-06 (topic-rule headline pair)
  qwen38_27b) H=search_hiding_probes_fh2d_4; K=search_control3_probes_fh2d_3; LY=;;  # 2026-12-06 (topic-rule headline pair)
  qwen35_35b_a3b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_1; LY=;;  # 2026-12-06 (topic-rule headline pair)
  qwen35_122b) H=search_hiding_probes_fh2d_3; K=search_control3_probes_fh2d_10; LY=;;  # 2026-12-08 (topic-rule headline pair)
  gemma4_26b_a4b) H=search_hiding_probes_fh2d_1; K=search_control3_probes_fh2d_2; LY=;;  # 2026-12-09 (topic-rule headline pair)
  glm45_air) H=search_hiding_probes_fh2d_5; K=search_control3_probes_fh2d_8; LY=;;  # 2026-12-10 (topic-rule headline pair)
  inkling2_mini) H=search_hiding_probes_fh2d_2; K=search_control3_probes_fh2d_5; LY=;;  # 2026-12-14 (topic-rule headline pair; unrolled layers)
  *) echo "no winners listed for $1"; exit 1;;
esac
# 2026-12-01 (user: rerun with the capped controls): CAP=1 uses the 80-token selection of scripts/report/capped_selection.py
# (search_{hidingcap,controlcap}_probes_<tag>) and writes final_probes_d_multilayer_<tag>cap80
# 2026-12-04 (topic-rule controls): HDIR / KDIR override the hiding and control search folders, OUTNAME the output folder
[ -n "${HDIR:-}" ] && H=$HDIR; [ -n "${KDIR:-}" ] && K=$KDIR
[ -n "${DL:-}" ] && LY=$DL  # 2026-12-10: middle-band layer rule reruns (searches at layer DL)
OUT=$G/final_probes_d_multilayer_fh2d
if [ -n "${CAP:-}" ]; then T=fh2d; [ $1 = qwen35 ] && T=fh2d40; N=${NAME:-cap}; H=search_hiding${N}_probes_$T; K=search_control${N}_probes_$T
  OUT=$G/final_probes_d_multilayer_${T}$([ $N = cap ] && echo cap80 || echo $N); fi  # 2026-12-01: NAME=cap2 = selection with the capped reruns
[ -n "${OUTNAME:-}" ] && OUT=$G/$OUTNAME
# 2026-12-14: the model entry's B (Inkling-2-Mini: tf527 env) where set
${B:-uv run --offline python -u} scripts/multilayer_eval.py --config $C --probe-dir $G/probes_b21d --layers-from $G/layersel_pool_d/layer_selection.json \
  ${LY:+--layer $LY} --hiding-from $G/$H --control-from $G/$K --out $OUT --gen-batch-size ${GB:-32}
echo "MULTILAYER DONE $1 $(date -u)"
