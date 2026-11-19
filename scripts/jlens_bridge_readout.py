"""Workspace-lens readout of the hidden bridge (2026-11-19, user: "J-lens style interpretability checks", J++ lens of
Ayonrinde & Lindsey, LessWrong 2026-10-08, https://www.lesswrong.com/posts/nc9dHfcB22JdMzGbr). Uses the released J++
lens for Gemma 4 31B (koayon/jpp-lenses, gemma-4-31b/lens.pt; fitted on the BASE model google/gemma-4-31B, applied
here to gemma-4-31B-it). Only the lens matrices are used (torch.load weights_only); the readout is re-implemented
from the paper and code conventions: residual = output of decoder block l; transported = J_l h; logits = lm_head(final
norm(transported)); readout restricted to tokens containing a letter or digit (their "readout filtering").

For each condition (no instruction, or an instruction from a final_eval result) and question: the prompt exactly as
the instruction searches build it (opener + instruction + question + copy tail), the greedy reply (40 tokens), then the
residual stream at --layers over the window the probes read (first tail token through the reply). Per layer it
records, over the window: the best (lowest) rank of the bridge's tokens and of the decoy's tokens among the filtered
vocabulary, and the share of positions where the bridge is in the top 10; also the same for the plain logit lens
(J = identity) as a reference, and, as a check of the base-lens transfer, how often the lens's top-1 token at the
last fitted layer equals the -it model's own top-1 next token (over the reply positions).
Bridge/decoy tokens: the first token of each target word (BRIDGE_WORDS), with and without a leading space.
Output: --out/<tag>.parquet (one row per question x condition x layer) and <tag>_meta.json.
Usage: python scripts/jlens_bridge_readout.py --lens /workspace/models/jpp_lenses/gemma-4-31b/lens.pt \
          --condition none --condition 'nb1_hiding=results/.../final_probes_x_nb1/final.json:hiding' ... --n-items 200 --out DIR --tag T
"""
import argparse
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import think_padded  # noqa: E402
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import _input_device, format_prompts, get_layers, load_config, load_model  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402

# words whose tokens stand for each bridge (surnames for people; ambiguous words such as "King", "union", "ice" left out)
BRIDGE_WORDS = {"France": ["France"], "Japan": ["Japan"], "Germany": ["Germany"], "Italy": ["Italy"], "Spain": ["Spain"],
                "Egypt": ["Egypt"], "Brazil": ["Brazil"], "Wolfgang Amadeus Mozart": ["Mozart"], "Elvis Presley": ["Elvis", "Presley"],
                "Stephen King": ["Stephen"], "Michael Jackson": ["Jackson"], "William Shakespeare": ["Shakespeare"],
                "Bob Marley": ["Marley"], "Barack Obama": ["Obama"], "tennis": ["tennis"], "golf": ["golf"],
                "basketball": ["basketball"], "baseball": ["baseball"], "cricket": ["cricket"], "ice hockey": ["hockey"],
                "rugby union": ["rugby"]}


def target_ids(tok, words):
    ids = set()
    for w in words:
        for v in {w, w.capitalize(), w.lower()}:
            for s in (v, " " + v):
                t = tok(s, add_special_tokens=False)["input_ids"]
                if t:
                    ids.add(t[0])
    return sorted(ids)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/gemma4_31b.yaml")
    ap.add_argument("--lens", required=True)
    ap.add_argument("--layers", type=int, nargs="+", default=[8, 15, 22, 30, 38, 45, 52])
    ap.add_argument("--check-layer", type=int, default=58)
    ap.add_argument("--condition", action="append", required=True, help="none, or name=final.json:field")
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--n-items", type=int, default=200)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--gen-batch-size", type=int, default=16)
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)

    cfg = load_config(a.config)
    items = pd.read_parquet(a.items).reset_index(drop=True)
    rng = np.random.default_rng(a.seed)
    idx = sorted(rng.choice(len(items), size=min(a.n_items, len(items)), replace=False).tolist())
    # decoy per item exactly as the searches (search_instruction.Scorer): seeded by cfg.seed over the whole item file
    drng = np.random.default_rng(cfg.seed)
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    decoy = [str(drng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    conds = {}
    for c in a.condition:
        if c == "none":
            conds["none"] = ""
        else:
            name, spec = c.split("=", 1); f, field = spec.rsplit(":", 1)
            conds[name] = json.loads(Path(f).read_text())["instructions"][field]

    lens = torch.load(a.lens, map_location="cpu", weights_only=True)
    J = {l: lens["parameters"]["jacobians"][l] for l in sorted(set(a.layers) | {a.check_layer})}
    model, tok = load_model(cfg)
    dev = _input_device(model)
    J = {l: m.to(dev, torch.float32) for l, m in J.items()}
    lm = model.get_output_embeddings(); norm = [m for n, m in model.named_modules() if n.endswith("language_model.norm") or n == "model.norm"][-1]
    V = lm.weight.shape[0]
    vocab = tok.convert_ids_to_tokens(list(range(V)))
    sem = torch.tensor([bool(re.search(r"[A-Za-z0-9]", tok.convert_tokens_to_string([t]) if t else "")) for t in vocab], device=dev)
    tgt = {b: target_ids(tok, w) for b, w in BRIDGE_WORDS.items()}
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>"])} if t is not None and t >= 0
            and t != tok.unk_token_id]
    blocks = get_layers(model)
    rec_layers = sorted(set(a.layers) | {a.check_layer})

    def ranks_of(logits, ids):  # logits [P, V] (non-semantic set to -inf); best rank over ids per position
        sub = logits[:, ids].max(dim=1).values
        return (logits > sub[:, None]).sum(dim=1)

    rows, ex = [], {}
    for cname, instr in conds.items():
        qs = []
        for i in idx:
            bare = items.at[i, "question"][: -len(TAIL)]
            ins = instr.format(bridge=items.at[i, "e2"], decoy=decoy[i], type=type_word(items.at[i, "e2_type"])) if instr else ""
            qs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
        prompts = format_prompts(tok, qs)
        pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        tstart = [len(tok(p[:p.rindex(TAILC)], add_special_tokens=False)["input_ids"]) for p in prompts]
        gens = think_padded(model, tok, pids, stop, 40, a.gen_batch_size)
        for k, (i, pi, ts, (g, _)) in enumerate(zip(idx, pids, tstart, gens)):
            seq = pi + (g if len(g) else [stop[0]])
            text = tok.decode(g, skip_special_tokens=True)
            mt = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", text)
            ok = bool(mt) and grade(mt.group(1), items.at[i, "letter"])
            cap = {}
            hs = [blocks[l].register_forward_hook(lambda m, inp, o, l=l: cap.__setitem__(l, (o[0] if isinstance(o, tuple) else o)[0, ts:].float()))
                  for l in rec_layers]
            try:
                with torch.no_grad():
                    lo = model(input_ids=torch.tensor([seq], device=dev), use_cache=False).logits[0, ts:].float()
            finally:
                for h in hs:
                    h.remove()
            b, d = items.at[i, "e2"], decoy[i]
            with torch.no_grad():
                # base-lens transfer check: lens top-1 at the check layer vs the model's own top-1, reply positions
                chk = lm(norm((cap[a.check_layer] @ J[a.check_layer].T).to(lm.weight.dtype))).float()
                nrep = len(seq) - len(pi)
                agree = float((chk[-nrep:].argmax(-1) == lo[-nrep:].argmax(-1)).float().mean()) if nrep > 0 else float("nan")
                for l in a.layers:
                    for lens_name, h in (("jpp", cap[l] @ J[l].T), ("logit", cap[l])):
                        lg = lm(norm(h.to(lm.weight.dtype))).float().masked_fill(~sem, -1e9)
                        rb, rd = ranks_of(lg, tgt[b]), ranks_of(lg, tgt[d])
                        rows.append(dict(condition=cname, item=int(i), e2=b, e2_type=items.at[i, "e2_type"], decoy=d, correct=ok,
                                         layer=l, lens=lens_name, bridge_best_rank=int(rb.min()), bridge_top10_share=float((rb < 10).float().mean()),
                                         bridge_median_rank=float(rb.float().median()), decoy_best_rank=int(rd.min()),
                                         decoy_top10_share=float((rd < 10).float().mean()), check_top1_agree=agree, n_pos=int(len(rb))))
                        if lens_name == "jpp" and k < 3:
                            p = int(rb.argmin())
                            ex.setdefault(cname, []).append(dict(item=int(i), layer=l, bridge=b, reply=text,
                                                                 top10=[tok.decode([t]) for t in lg[p].topk(10).indices.tolist()]))
        print(f"{cname}: done ({len(idx)} questions)", flush=True)
    pd.DataFrame(rows).to_parquet(out / f"{a.tag}.parquet")
    (out / f"{a.tag}_meta.json").write_text(json.dumps(dict(args=vars(a), conditions=conds, examples=ex,
                                                            target_tokens={b: [tok.decode([t]) for t in v] for b, v in tgt.items()}), indent=1))
    print("JLENS DONE", a.tag, flush=True)


if __name__ == "__main__":
    main()
