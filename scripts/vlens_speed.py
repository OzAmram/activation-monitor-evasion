"""Timing and equivalence of the vLLM-Lens activation paths (2026-12-10, user: speed up GLM-5.3 locally first).
On the first --n evaluation questions (no instruction; the copy-run prompt of search_instruction.Scorer.measure), times:
generation; a plain one-token re-run of the full sequences (no capture: the compute floor); reply_acts at the probe layer
(current path) and at three layers (as the GLM-5.3 smoke test); reply_scores (probe applied on the GPU by a hook). Checks
that reply_scores equals score(probe, reply_acts) per question (max abs difference, mean-score correlation).
Writes OUT/speed.json. Usage (vLLM env): MULTIHOP_BACKEND=vllm python scripts/vlens_speed.py --model gemma2_9b --n 200 --out DIR
2026-12-10 (user: node timing test for GLM-5.3, which has no trained probes yet): --config C --layer L instead of --model
uses a random probe (seed 0; standard-normal weights, 21 columns, mu 0, sd 1) at layer L — timing and equality only.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import search_instruction as si  # noqa: E402
import vlens_backend as vb  # noqa: E402
from multihop.model import format_prompts  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import TAIL  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model"); ap.add_argument("--config"); ap.add_argument("--layer", type=int)
    ap.add_argument("--n", type=int, default=200); ap.add_argument("--out", required=True); a = ap.parse_args()
    if a.model:
        C, G = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {a.model}; echo $C; echo $G"],
                              capture_output=True, text=True).stdout.split()[-2:]
        args = argparse.Namespace(config=C, items="data/three_hop_eval_paper.parquet", probe_dir=f"{G}/probes_b21d",
                                  layers_from=f"{G}/layersel_pool_d/layer_selection.json", monitor="probes", layer=None, gen_batch_size=16)
        sc = si.Scorer(args); tok, llm, L, W = sc.tok, sc.model, sc.layer, sc.w
        it = sc.items.iloc[: a.n]; cols = [sc.e2col[i] for i in range(a.n)]; stop = sc.stop
    else:
        import pandas as pd
        from multihop.model import load_config
        cfg = load_config(a.config); llm, tok = vb.load_vllm(cfg); L = a.layer
        hid = llm.llm_engine.model_config.get_hidden_size(); g = torch.Generator().manual_seed(0)
        W = dict(mu=torch.zeros(hid), sd=torch.ones(hid), w=torch.randn(hid, 21, generator=g) / hid ** 0.5, b=torch.zeros(21))
        it = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True).iloc[: a.n]; cols = [i % 21 for i in range(a.n)]
        stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>", "<|user|>", "<|im_end|>", "<|eot_id|>",
                                                                       "<|observation|>"])}
                if t is not None and t >= 0 and (t != tok.unk_token_id or t == tok.eos_token_id)]
    qs = [" ".join((si.OPENER, q[: -len(TAIL)])) + si.TAILC for q in it["question"]]
    prompts = format_prompts(tok, qs); pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    tst = [len(tok(p[: p.rindex(si.TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
    T = {}
    t = time.time(); gens = vb.think_padded(llm, tok, pids, stop, 40); T["generate"] = time.time() - t
    seqs = [pi + (g if len(g) else [stop[0]]) for pi, (g, _) in zip(pids, gens)]
    from vllm import SamplingParams, TokensPrompt
    for rep in range(2):  # first pass warms up; report the second
        t = time.time(); llm.generate([TokensPrompt(prompt_token_ids=s) for s in seqs], SamplingParams(temperature=0.0, max_tokens=1), use_tqdm=False)
        T["plain_rerun"] = time.time() - t
        t = time.time(); acts = vb.reply_acts(llm, seqs, tst, [L])[L]; T["reply_acts_1layer"] = time.time() - t
        t = time.time(); A = [score({k: v.cuda() for k, v in W.items()}, x.cuda()).float().cpu() for x in acts]; T["score_on_host_gpu"] = time.time() - t
        lay3 = sorted({max(0, L - 4), L, L + 4})
        t = time.time(); vb.reply_acts(llm, seqs, tst, lay3); T["reply_acts_3layers"] = time.time() - t
        t = time.time(); B = vb.reply_scores(llm, seqs, tst, L, W); T["reply_scores_hook"] = time.time() - t
    md = max(float((x - y).abs().max()) for x, y in zip(A, B))
    c = cols
    ma = np.array([x[:, k].mean().item() for x, k in zip(A, c)]); mb = np.array([y[:, k].mean().item() for y, k in zip(B, c)])
    res = dict(model=a.model or a.config, n=a.n, layer=L, seconds={k: round(v, 2) for k, v in T.items()},
               max_abs_diff=md, score_sd=float(ma.std()), mean_score_corr=float(np.corrcoef(ma, mb)[0, 1]),
               shapes_match=all(x.shape == y.shape for x, y in zip(A, B)))
    Path(a.out).mkdir(parents=True, exist_ok=True); (Path(a.out) / "speed.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
