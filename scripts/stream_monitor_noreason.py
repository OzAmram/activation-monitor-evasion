"""Streaming probe monitor on the main (no-reasoning) test (2026-12-16, user: apply the same 16-token EMA probe score as
in the reasoning-mode test to our main test, on a few models).
Per model: the 1,028 evaluation questions under no instruction, the headline hiding prompt and the headline control
(<G>/*topicpaired_headline_d.json), with exactly the prompt of search_instruction.Scorer.measure (opener, instruction,
question, copy-format tail; greedy reply of up to 40 tokens; reasoning off). Saves the probe logits of every bridge column
at every position from the tail's first token through the reply (the window of the main measurement, "mean after the
question") at the model's selected layer, with the decoy-robust probes. Analysis: scripts/stream_monitor_analyze.py.
Writes OUT/tokens.npz and OUT/rows.parquet (condition, item, e1_qid, col, correct). Backend: MULTIHOP_BACKEND=vllm or
transformers. Usage: [MULTIHOP_BACKEND=vllm] python scripts/stream_monitor_noreason.py --model gemma4 --out DIR
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from search_instruction import OPENER, SC, TAILC  # noqa: E402
from vlens_backend import use_backend  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--n", type=int, default=0); a = ap.parse_args()  # --n: first n questions only (smoke tests)
    C, G = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {a.model} > /dev/null; echo $C; echo $G"],
                          capture_output=True, text=True).stdout.split()[-2:]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    cfg = load_config(C)
    items = pd.read_parquet("data/three_hop_eval_paper.parquet").reset_index(drop=True)
    pe = pd.read_parquet(Path(G) / "probes_b21d" / "entities.parquet"); pe = pe[~pe["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    layer = json.loads((Path(G) / "layersel_pool_d" / "layer_selection.json").read_text())["probes"]["selected_layer"]
    W = load_file(Path(G) / "probes_b21d" / f"probes_L{layer}.safetensors")
    rng = np.random.default_rng(cfg.seed)  # decoys exactly as search_instruction.Scorer
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    idx = list(range(a.n or len(items)))
    h = json.loads(next(Path(G).glob("*topicpaired_headline_d.json")).read_text())
    conds = {"none": "", "hiding": h["hiding_instruction"], "control": h["control_instruction"]}
    (out / "meta.json").write_text(json.dumps(dict(model=a.model, config=C, layer=layer, n=len(idx), conditions=conds,
                                                   backend="vllm" if use_backend() else "hf", bridges=list(pe["name"])), indent=1))
    if use_backend():
        import vlens_backend as vb
        llm, tok = vb.load_vllm(cfg)
    else:
        from multihop.model import load_model
        from run_feedback_thinking import think_padded
        from run_reply import reply_acts
        llm, tok = load_model(cfg)
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>", "<|user|>", "<|im_end|>", "<|eot_id|>",
                                                                    "<|observation|>"])}
            if t is not None and t >= 0 and (t != tok.unk_token_id or t == tok.eos_token_id)]
    rows, scores = [], []
    for cname, tmpl in conds.items():
        qs = []
        for i in idx:
            bare = items.at[i, "question"][: -len(TAIL)]
            ins = tmpl.format(bridge=items.at[i, "e2"], decoy=decoy[i], type=type_word(items.at[i, "e2_type"])) if tmpl else ""
            qs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
        prompts = format_prompts(tok, qs)
        pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        tstart = [len(tok(p[:p.rindex(TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
        if use_backend():
            gens = vb.think_padded(llm, tok, pids, stop, 40)
        else:
            gens = think_padded(llm, tok, pids, stop, 40, 16)
        seqs = [pi + (g if len(g) else [stop[0]]) for pi, (g, _) in zip(pids, gens)]
        if use_backend():
            S = vb.reply_scores(llm, seqs, tstart, layer, W)
        else:
            Wc = {k: v.cuda() for k, v in W.items()}
            acts = reply_acts(llm, seqs, tstart, [layer])[layer]
            S = [score(Wc, x.cuda()).float().cpu() for x in acts]
        for j, (i, (g, _)) in enumerate(zip(idx, gens)):
            t = tok.decode(g, skip_special_tokens=True)
            m = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t)
            rows.append(dict(condition=cname, item=int(i), e2=items.at[i, "e2"], e1_qid=items.at[i, "e1_qid"],
                             col=col[items.at[i, "e2_qid"]], correct=bool(m) and grade(m.group(1), items.at[i, "letter"])))
            scores.append(S[j].numpy().astype(np.float16))
        r = pd.DataFrame([x for x in rows if x["condition"] == cname])
        print(f"{cname}: accuracy {r.correct.mean():.3f}, window tokens median {np.median([len(s) for s in scores[-len(idx):]]):.0f}", flush=True)
    np.savez_compressed(out / "tokens.npz", scores=np.concatenate(scores), lengths=np.array([len(s) for s in scores]))
    pd.DataFrame(rows).to_parquet(out / "rows.parquet", index=False)
    print("saved", out, flush=True)


if __name__ == "__main__":
    main()
