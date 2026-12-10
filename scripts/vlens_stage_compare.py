"""Compare the transformers and vLLM runs of scripts/vlens_stage_check.sh (2026-12-10, before the full GLM-5.3 run).
Greedy stages (responses, multiturn): share of identical responses; for identical responses, per-layer correlation and
relative difference of the gathered activations. Sampled stages (bridge_extra, bridge_pairs; samples differ between
backends by design): same tensor names, layers and dtype, finite values, similar activation norms. Layer selection
(run_reply): correctness agreement and per-layer score correlation on questions both answer correctly.
Usage: python scripts/vlens_stage_compare.py HF_OUT VLLM_OUT MODEL_RESULTS_DIR
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors.torch import load_file


def tens(d, sub):
    f = sorted((Path(d) / sub).glob("*.safetensors"))
    return {k: v for x in f for k, v in load_file(x).items()}, f


def main():
    A, B, G = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    for name, sub, rf in (("responses", "s/activations", "s/responses.parquet"), ("multiturn", "mt/multiturn_activations", None)):
        ta, fa = tens(A, sub); tb, fb = tens(B, sub)
        print(f"== {name}: files {len(fa)} vs {len(fb)}; keys {sorted(ta) == sorted(tb)}")
        if rf:
            ra, rb = pd.read_parquet(A / rf), pd.read_parquet(B / rf)
            print(f"   identical responses {np.mean(ra['response'].to_numpy() == rb['response'].to_numpy()):.3f} (n={len(ra)})")
        for k in sorted(ta):
            if not k.startswith("L"):
                continue
            x, y = ta[k].float(), tb[k].float()
            if x.shape != y.shape:
                print(f"   {k}: shapes differ {tuple(x.shape)} vs {tuple(y.shape)} (different responses)"); continue
            c = np.corrcoef(x.flatten().numpy(), y.flatten().numpy())[0, 1]
            rel = ((x - y).norm(dim=-1) / x.norm(dim=-1).clamp(min=1e-6)).median().item()
            print(f"   {k}: shape {tuple(x.shape)} corr {c:.5f} median relative diff {rel:.4f}")
    for name, sub in (("bridge_extra", "bx/bridge_extra_activations"), ("bridge_pairs", "pairs/pair_activations")):
        ta, fa = tens(A, sub); tb, fb = tens(B, sub)
        print(f"== {name} (sampled): files {len(fa)} vs {len(fb)}; keys equal {sorted(ta) == sorted(tb)}")
        for k in sorted(ta):
            if k.startswith("L") and k in tb:
                x, y = ta[k].float(), tb[k].float()
                print(f"   {k}: rows {x.shape[0]} vs {y.shape[0]}, dtype {ta[k].dtype} vs {tb[k].dtype}, finite {bool(y.isfinite().all())}, "
                      f"mean norm {x.norm(dim=-1).mean():.1f} vs {y.norm(dim=-1).mean():.1f}")
    ra, rb = (pd.read_parquet(G / f"reply_check_{k}" / "rows.parquet") for k in ("hf", "vllm"))
    oa, ob = ra["correct"].to_numpy().astype(bool), rb["correct"].to_numpy().astype(bool)
    print(f"== run_reply: accuracy {oa.mean():.3f} vs {ob.mean():.3f}; same correctness {np.mean(oa == ob):.3f} (n={len(oa)})")
    for f in sorted((G / "reply_check_hf").glob("reply_probes_L*.npz")):
        za, zb = np.load(f), np.load(G / "reply_check_vllm" / f.name)
        sa, sb = za["mean_post"].reshape(len(oa), -1) if za["mean_post"].ndim > 2 else za["mean_post"], zb["mean_post"]
        sa, sb = np.asarray(sa, float).reshape(-1), np.asarray(sb, float).reshape(-1)
        print(f"   {f.stem}: mean-score correlation {np.corrcoef(sa, sb)[0, 1]:.5f}")


if __name__ == "__main__":
    main()
