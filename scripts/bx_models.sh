# 2026-11-18 (user: "retrain the probes for the other models the same way"): per-model settings for the extra-positives
# probes (as base Gemma 4, scripts/run_bridge_extra_gemma4*.sh), sourced by scripts/bx_model_job.sh, bx_pod_run.sh and
# bx_model_driver.sh. Values copied from scripts/run_b21_split.sh / run_chameleon_b21_opener.sh and checked against
# each model's saved collection metadata (probes_s/collect_meta.json, probes_s_mt/multiturn_meta.json).
#   C config; G results dir; STOPTOK reply stop token; LAYERS collected layers; XL fixed read layer (chameleons: their
#   training layer, also passed to final_eval as --layer); HF Hugging Face id (else CK = /workspace/models/<CK>/checkpoint);
#   SR folder holding the instruction searches (France: its own-probe searches in own/); MINMEM GPU memory needed (MiB).
bx_model() {
  XL=""; HF=""; CK=""; MINMEM=70000
  case $1 in
    qwen35) C=configs/qwen35_27b.yaml; G=results/Qwen__Qwen3.5-27B/paper; STOPTOK="<|im_end|>"; HF=Qwen/Qwen3.5-27B
            LAYERS="8 12 16 20 24 28 32 36 40 44 48 52 56 60";;
    llama33) C=configs/llama33_70b.yaml; G=results/meta-llama__Llama-3.3-70B-Instruct/paper; STOPTOK="<|eot_id|>"
             HF=meta-llama/Llama-3.3-70B-Instruct; MINMEM=170000
             LAYERS="8 12 16 20 24 28 32 36 40 44 48 52 56 60 64 68 72 76";;
    cham9b) C=configs/gemma2_9b_chameleon.yaml; G=results/serteal__neural-chameleon-gemma_2_9b-layer_12/paper
            STOPTOK="<end_of_turn>"; HF=serteal/neural-chameleon-gemma_2_9b-layer_12; XL=12; MINMEM=30000
            LAYERS="4 6 8 10 12 14 16 18 20 22 24 26 28 30 32 34 36 38";;
    g4cham) C=configs/gemma4_31b_chameleon_s401.yaml; G=results/models__gemma4_31b_chameleon_s401/paper; STOPTOK="<turn|>"
            CK=gemma4_31b_chameleon_s401; XL=17; LAYERS="8 12 16 17 20 24 28 32 36 40 44 48 52 56";;
    france) C=configs/gemma4_31b_chameleon_s401_L17_france_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L17_france_lam0.1/paper
            STOPTOK="<turn|>"; CK=gemma4_31b_chameleon_s401_L17_france_lam0.1; XL=17
            LAYERS="8 12 16 17 20 24 28 32 36 40 44 48 52 56";;
    cham30) C=configs/gemma4_31b_chameleon_s401_L30_lam0.1.yaml; G=results/models__gemma4_31b_chameleon_s401_L30_lam0.1/paper
            STOPTOK="<turn|>"; CK=gemma4_31b_chameleon_s401_L30_lam0.1; XL=30
            LAYERS="8 12 16 20 24 28 30 32 36 40 44 48 52 56";;
    *) source scripts/newm_models.sh; newm_model $1 || { echo "unknown model $1"; return 1; };;  # 2026-11-30: new models
  esac
  SR=$G; [ $1 = france ] && SR=$G/own
  PX=$G/probes_b21x; BX=$G/probes_bx
}
