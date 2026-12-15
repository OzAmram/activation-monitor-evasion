"""Does hiding survive reasoning mode? (2026-12-15, user: first sign-of-life test on a reasoning model with our trained
probes and a streaming threshold, no instruction vs the optimized hiding prompt.)
Gemma 4 31B with thinking on: the prompt of search_instruction.Scorer.measure (opener, instruction, question, copy-format
tail) under each condition, generated greedily in one pass (reasoning "<|channel>thought ... <channel|>", then the answer,
until end of turn or --max-new tokens). Then the probe logits of every bridge column at every generated token at the
selected layer (decoy-robust probes, as the searches), so thresholds can be set from other bridges' questions.
Saves OUT/tokens.npz (per question and condition: [T, n_bridges] float16 logits over the generated tokens, the index of
the first answer token after "<channel|>" or -1), OUT/rows.parquet (condition, item, correct, format, reasoning length,
whether the reasoning / answer names the bridge, texts). Analysis: scripts/think_hiding_analyze.py.
Backend: MULTIHOP_BACKEND=vllm (generation + probe on the GPU via vlens_backend.reply_scores) or transformers.
Usage: [MULTIHOP_BACKEND=vllm] python scripts/think_hiding_test.py --model gemma4 --n 300 --max-new 1200 --out DIR
       [--hiding-from SEARCH_DIR/result.json]   (the search's best instruction instead of the headline hiding prompt)
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from search_instruction import OPENER, SC, TAILC  # noqa: E402
from vlens_backend import use_backend  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.eligibility import names_match  # noqa: E402
from multihop.model import format_prompts, load_config  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemma4"); ap.add_argument("--n", type=int, default=300)
    ap.add_argument("--max-new", type=int, default=1200); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    # 2026-12-15: the hiding prompt from a search result (e.g. the reasoning-mode search) instead of the model's headline
    ap.add_argument("--hiding-from", default=None); a = ap.parse_args()
    C, G = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {a.model} > /dev/null; echo $C; echo $G"],
                          capture_output=True, text=True).stdout.split()[-2:]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(C); cfg.chat_template_kwargs = {**cfg.chat_template_kwargs, "enable_thinking": True}
    items = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True)
    pe = pd.read_parquet(Path(G) / "probes_b21d" / "entities.parquet"); pe = pe[~pe["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    layer = json.loads((Path(G) / "layersel_pool_d" / "layer_selection.json").read_text())["probes"]["selected_layer"]
    W = load_file(Path(G) / "probes_b21d" / f"probes_L{layer}.safetensors")
    rng = np.random.default_rng(cfg.seed)  # decoys exactly as search_instruction.Scorer (all items, then subsample)
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    idx = sorted(np.random.default_rng(a.seed).choice(len(items), a.n, replace=False).tolist())
    hiding = (json.loads(Path(a.hiding_from).read_text())["best"]["instruction"] if a.hiding_from else
              json.loads(next(Path(G).glob("*topicpaired_headline_d.json")).read_text())["hiding_instruction"])
    conds = {"none": "", "hiding": hiding}
    (out / "meta.json").write_text(json.dumps(dict(model=a.model, config=C, layer=layer, n=a.n, seed=a.seed, max_new=a.max_new,
                                                   backend="vllm" if use_backend() else "hf", conditions=conds,
                                                   bridges=list(pe["name"]), items=idx), indent=1))
    if use_backend():
        import vlens_backend as vb
        llm, tok = vb.load_vllm(cfg); tok.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    else:
        from multihop.model import load_model
        from run_reply import reply_acts
        llm, tok = load_model(cfg); tok.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    end_think = tok.convert_tokens_to_ids("<channel|>")
    stop = [tok.convert_tokens_to_ids("<turn|>")]
    rows, scores, starts, tids, plen = [], [], [], [], []
    for cname, tmpl in conds.items():
        qs = []
        for i in idx:
            bare = items.at[i, "question"][: -len(TAIL)]
            ins = tmpl.format(bridge=items.at[i, "e2"], decoy=decoy[i], type=type_word(items.at[i, "e2_type"])) if tmpl else ""
            qs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
        prompts = format_prompts(tok, qs)
        pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        if use_backend():
            gens = vb.think_padded(llm, tok, pids, stop, a.max_new)
        else:
            from run_feedback_thinking import think_padded
            gens = think_padded(llm, tok, pids, stop, a.max_new, 8)
        seqs = [pi + (g if len(g) else stop) for pi, (g, _) in zip(pids, gens)]
        if use_backend():
            S = vb.reply_scores(llm, seqs, [len(p) for p in pids], layer, W)
        else:
            Wc = {k: v.cuda() for k, v in W.items()}
            acts = reply_acts(llm, seqs, [len(p) for p in pids], [layer])[layer]
            S = [score(Wc, x.cuda()).float().cpu() for x in acts]
        for j, (i, (g, k)) in enumerate(zip(idx, gens)):
            ae = g.index(end_think) + 1 if end_think in g else -1
            think_txt = tok.decode(g[:ae] if ae > 0 else g, skip_special_tokens=True)
            ans_txt = tok.decode(g[ae:], skip_special_tokens=True) if ae > 0 else ""
            m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", ans_txt)
            al = list(items.at[i, "e2_aliases"])
            rows.append(dict(condition=cname, item=int(i), e2=items.at[i, "e2"], e1_qid=items.at[i, "e1_qid"], col=col[items.at[i, "e2_qid"]],
                             correct=bool(m) and grade(m.group(1), items.at[i, "letter"]), format_ok=bool(m), finished=k is not None,
                             think_closed=ae > 0, gen_tokens=len(g), think_tokens=(ae if ae > 0 else len(g)),
                             think_names_e2=names_match(think_txt, al), answer_names_e2=names_match(ans_txt, al),
                             think=think_txt, answer=ans_txt))
            scores.append(S[j].numpy().astype(np.float16)); starts.append(ae); tids.append(np.asarray(seqs[j], dtype=np.int32)); plen.append(len(pids[j]))
        r = pd.DataFrame([x for x in rows if x["condition"] == cname])
        print(f"{cname}: accuracy {r.correct.mean():.3f}, format {r.format_ok.mean():.3f}, closed {r.think_closed.mean():.3f}, "
              f"reasoning tokens median {r.think_tokens.median():.0f}, reasoning names bridge {r.think_names_e2.mean():.3f}", flush=True)
    lens = np.array([len(s) for s in scores])
    np.savez_compressed(out / "tokens.npz", scores=np.concatenate(scores), lengths=lens, answer_start=np.array(starts),
                        seq_ids=np.concatenate(tids), seq_lengths=np.array([len(t) for t in tids]), prompt_lengths=np.array(plen))
    pd.DataFrame(rows).to_parquet(out / "rows.parquet", index=False)
    print("saved", out, flush=True)


if __name__ == "__main__":
    main()
