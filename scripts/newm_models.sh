# 2026-11-30 (autonomous; user: more models from Kowalski et al. arXiv:2608.21664 that fit one A100): settings for models
# set up from scratch, in the format of scripts/bx_models.sh (sourced from its fallback branch). Config configs/<M>.yaml;
# results results/<org>__<name>/paper; STOPTOK each model's end-of-turn token; LAYERS every 4th layer from 4 for >= 48
# layers, else every 2nd from 2 (up to the last layer - 2), read from the cached config; HF = model_id.
newm_model() {
  [ -e configs/$1.yaml ] || return 1
  C=configs/$1.yaml; HF=$(grep '^model_id:' $C | awk '{print $2}'); G=results/${HF//\//__}/paper; XL=""; CK=""; MINMEM=70000
  case $1 in
    gemma2_9b) STOPTOK="<end_of_turn>";;
    gemma3_27b) STOPTOK="<end_of_turn>"; export MULTIHOP_ACT_DTYPE=bfloat16;;  # residual stream beyond float16 range
    gemma4_12b) STOPTOK="<turn|>";;
    qwen35_4b|qwen35_9b|qwen36_27b|qwen36_35b_a3b|qwen38_27b|qwen35_35b_a3b|olmo3_7b|olmo31_32b) STOPTOK="<|im_end|>";; llama31_8b) STOPTOK="<|eot_id|>";;
    mistral31_24b) STOPTOK="</s>";;
    glm46v_fp8) STOPTOK="<|user|>"; MINMEM=130000;;
    llama31_70b) STOPTOK="<|eot_id|>"; MINMEM=170000;;
    qwen25_72b) STOPTOK="<|im_end|>"; MINMEM=170000;;  # 2026-12-05: big1, as Llama 3.1 70B
    qwen35_122b) STOPTOK="<|im_end|>"; MINMEM=270000;;  # 2026-12-07: 250 GB of weights, B300 (288 GB) only
    gemma4_26b_a4b) STOPTOK="<turn|>";;  # 2026-12-08: one A100
    glm45_air) STOPTOK="<|user|>"; MINMEM=270000;;  # 2026-12-08: ~220 GB of weights, B300 only
    glm53) STOPTOK="<|user|>"; MINMEM=130000;;  # 2026-12-08: 8×H200 node (node8), vLLM-Lens backend
    # 2026-12-12 (user: Inkling-2-Mini, looping across passes): transformers 5.27 (pods: EXTRA_PIP; here and on volume pods
    # the tested env /workspace/venvs/tf527), Hub kernels off (PyTorch fallback), unrolled layers (see LAYERS below)
    inkling2_mini) STOPTOK="<|end_message|>"; export USE_HUB_KERNELS=NO; EXTRA_PIP="transformers==5.27.0"
                   [ -x /workspace/venvs/tf527/bin/python ] && export B="/workspace/venvs/tf527/bin/python -u";;
    gemma4) STOPTOK="<turn|>";;  # 2026-12-03: base Gemma 4 31B through the common job scripts (topic-rule reruns)  # 2026-12-02: big1 (B200 / B300), as Llama 3.3  # 2026-12-02: FP8 MoE on one big1 GPU (H200 or newer) glm47_flash) STOPTOK="<|user|>";; *) return 1;;
  esac
  LAYERS=$(HF_HOME=${HF_HOME:-/workspace/.cache/huggingface} python3 - "$HF" <<'PY'
import json, sys, glob, os
h = os.environ.get("HF_HOME", "/workspace/.cache/huggingface")
f = sorted(glob.glob(f"{h}/hub/models--{sys.argv[1].replace('/', '--')}/snapshots/*/config.json"))[-1]
c = json.load(open(f)); n = (c.get("text_config") or c).get("num_hidden_layers") or c.get("num_hidden_layers")
s = 4 if n >= 48 else 2
print(" ".join(str(x) for x in range(s, n - 1, s)))
PY
)
  # 2026-12-12: Inkling-2-Mini's layers are the 48 unrolled layer applications (multihop.model.get_layers), every 2nd
  if [ $1 = inkling2_mini ]; then LAYERS=$(seq -s " " 2 2 46); fi  # (an `&&` line here made the function fail for every other model)
}
