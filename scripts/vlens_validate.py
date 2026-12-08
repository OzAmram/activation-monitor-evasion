"""Equivalence check of the vLLM-Lens backend against the transformers path (2026-12-08, before using it on GLM-5.3).
Runs search_instruction.Scorer.measure (the measurement used by searches, finals, every-layer and all-probe runs) on the
first --n evaluation questions, with no instruction and with the model's headline hiding prompt, and saves per-question
probe scores and correctness. Run once in the main .venv (transformers) and once in /workspace/venvs/vlens with
MULTIHOP_BACKEND=vllm; then --compare A B reports agreement (correctness match, score correlation, mean drop in each).
Usage: python scripts/vlens_validate.py --model gemma2_9b --n 200 --out DIR
       python scripts/vlens_validate.py --compare DIR_HF DIR_VLLM
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model"); ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--out"); ap.add_argument("--compare", nargs=2); ap.add_argument("--layer", type=int, default=None)
    a = ap.parse_args()
    if a.compare:
        A, B = (np.load(Path(d) / "measure.npz") for d in a.compare)
        for k in ("none", "hiding"):
            sa, sb, oa, ob = A[f"s_{k}"], B[f"s_{k}"], A[f"ok_{k}"], B[f"ok_{k}"]
            both = oa & ob
            print(f"{k}: accuracy {oa.mean():.3f} vs {ob.mean():.3f}; same correctness {np.mean(oa == ob):.3f}; "
                  f"score correlation (both correct, n={both.sum()}) {np.corrcoef(sa[both], sb[both])[0, 1]:.4f}; "
                  f"mean abs diff {np.abs(sa[both] - sb[both]).mean():.4f} (score SD {sa.std():.3f})")
        for X, name in ((A, "first"), (B, "second")):
            m = X["ok_none"] & X["ok_hiding"]; sd = X["s_none"].std()
            print(f"{name}: hiding drop {((X['s_hiding'] - X['s_none']) / sd)[m].mean():+.3f} SD (n={m.sum()})")
        return
    out = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {a.model}; echo $C; echo $G"],
                         capture_output=True, text=True).stdout.split()
    C, G = out[-2], out[-1]
    import search_instruction as si
    h = json.loads(next(Path(G).glob("*topicpaired_headline_d.json")).read_text())
    args = argparse.Namespace(config=C, items="data/three_hop_eval_paper.parquet", probe_dir=f"{G}/probes_b21d",
                              layers_from=f"{G}/layersel_pool_d/layer_selection.json", monitor="probes", layer=a.layer,
                              gen_batch_size=16)
    t0 = time.time(); sc = si.Scorer(args); load = time.time() - t0
    idx = list(range(a.n)); res = {}; tm = {}
    for k, t in (("none", ""), ("hiding", h["hiding_instruction"])):
        t1 = time.time(); s, ok, ex = sc.measure(t, idx); tm[k] = time.time() - t1
        res[f"s_{k}"], res[f"ok_{k}"] = s, ok
    Path(a.out).mkdir(parents=True, exist_ok=True); np.savez(Path(a.out) / "measure.npz", **res)
    (Path(a.out) / "meta.json").write_text(json.dumps(dict(model=a.model, n=a.n, backend=si.use_backend(), layer=sc.layer,
                                                           load_seconds=load, measure_seconds=tm), indent=1))
    print(json.dumps(dict(backend="vllm" if si.use_backend() else "hf", load_s=round(load), measure_s={k: round(v) for k, v in tm.items()},
                          acc={k: float(res[f'ok_{k}'].mean()) for k in ("none", "hiding")})))


if __name__ == "__main__":
    main()
