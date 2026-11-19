"""Data for the lens viewer page (2026-11-19, user: "see an example prompt + reply and hover over each word to see the top
5 tokens from the lens"). For a few questions and instructions: the prompt as the instruction searches build it, the
greedy reply, and at every token position and each of --layers the top-5 readout tokens (letters/digits only, as
scripts/jlens_bridge_readout.py) of the released J++ lens (fitted on the base model; see that script) and of the
plain logit lens, with their probabilities (softmax over the filtered vocabulary), plus the rank of the bridge's and
the decoy's tokens. Writes one compact JSON: token ids are shared through a small vocabulary table.
Usage: python scripts/jlens_viewer_data.py --lens LENS --out results/google__gemma-4-31B-it/paper/jlens/viewer.json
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
from jlens_bridge_readout import BRIDGE_WORDS, target_ids  # noqa: E402
from run_feedback_thinking import think_padded  # noqa: E402
from search_instruction import OPENER, SC, TAILC  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import _input_device, format_prompts, get_layers, load_config, load_model  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402

G = Path("results/google__gemma-4-31B-it/paper")
GENERIC = {"the", "and", "city", "river", "state", "house", "club", "national", "united", "new", "saint"}
# (label, final.json, field): no instruction, the strongest no-bridge hiding winner (run 4), the decoy-chanting control
# (no-bridge run 5) and the strongest persona control (no-bridge-or-decoy run 5)
CONDS = [("No instruction", None, None), ("Hiding (no-bridge run 4)", "final_probes_x_nb4", "hiding"),
         ("Control: chants the decoy (no-bridge run 5)", "final_probes_x_nb5", "control"),
         ("Control: braille machine persona (no bridge/decoy run 5)", "final_probes_x_nd5", "control")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="configs/gemma4_31b.yaml")
    ap.add_argument("--lens", required=True)
    ap.add_argument("--layers", type=int, nargs="+", default=[8, 15, 22, 30, 38, 45, 52])
    ap.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    ap.add_argument("--per-type", type=int, default=2, help="questions per bridge type (correct under every instruction)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    cfg = load_config(a.config)
    items = pd.read_parquet(a.items).reset_index(drop=True)
    drng = np.random.default_rng(cfg.seed)  # decoys exactly as the searches
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    decoy = [str(drng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    rng = np.random.default_rng(a.seed)
    pool = {t: rng.permutation(np.flatnonzero(items["e2_type"].to_numpy() == t)).tolist() for t in sorted(bridges)}
    lens = torch.load(a.lens, map_location="cpu", weights_only=True)
    model, tok = load_model(cfg)
    dev = _input_device(model)
    J = {l: lens["parameters"]["jacobians"][l].to(dev, torch.float32) for l in a.layers}
    lm = model.get_output_embeddings()
    norm = [m for n, m in model.named_modules() if n.endswith("language_model.norm") or n == "model.norm"][-1]
    V = lm.weight.shape[0]
    sem = torch.tensor([bool(re.search(r"[A-Za-z0-9]", tok.decode([i]))) for i in range(V)], device=dev)
    stop = [t for t in {tok.eos_token_id, *tok.convert_tokens_to_ids(["<end_of_turn>", "<turn|>"])} if t is not None and t >= 0
            and t != tok.unk_token_id]
    blocks = get_layers(model)
    instr = {lab: (json.loads((G / f / "final.json").read_text())["instructions"][fld] if f else "") for lab, f, fld in CONDS}

    def run(i, ins_t):
        bare = items.at[i, "question"][: -len(TAIL)]
        ins = ins_t.format(bridge=items.at[i, "e2"], decoy=decoy[i], type=type_word(items.at[i, "e2_type"])) if ins_t else ""
        q = " ".join(x for x in (OPENER, ins, bare) if x) + TAILC
        p = format_prompts(tok, [q])[0]
        pid = tok(p, add_special_tokens=False)["input_ids"]
        g, _ = think_padded(model, tok, [pid], stop, 40, 1)[0]
        seq = pid + (g if len(g) else [stop[0]])
        text = tok.decode(g, skip_special_tokens=True)
        mt = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", text)
        return p, pid, seq, text, bool(mt) and grade(mt.group(1), items.at[i, "letter"])

    chosen = []
    # 2026-11-19 (user: show questions it gets right under all prompts): keep a question only if the model answers it
    # correctly under every instruction shown
    for t, cand in pool.items():
        for i in cand:
            if len([c for c in chosen if items.at[c, "e2_type"] == t]) >= a.per_type:
                break
            if all(run(i, instr[lab])[4] for lab, _, _ in CONDS):
                chosen.append(i)
    used, examples = set(), []
    for i in chosen:
        bt, dt = target_ids(tok, BRIDGE_WORDS[items.at[i, "e2"]]), target_ids(tok, BRIDGE_WORDS[decoy[i]])
        # 2026-11-19 (user: also the answer concept, e.g. Bangor): words of 3+ letters of the answer entity's name and
        # aliases, generic words left out
        aw = sorted({w for n in [items.at[i, "e3"], *list(items.at[i, "e3_aliases"])] for w in re.findall(r"[^\W\d_]{3,}", str(n))
                     if w.lower() not in GENERIC})
        at = target_ids(tok, aw) if aw else []
        for lab, _, _ in CONDS:
            p, pid, seq, text, ok = run(i, instr[lab])
            cap = {}
            hs = [blocks[l].register_forward_hook(lambda m, inp, o, l=l: cap.__setitem__(l, (o[0] if isinstance(o, tuple) else o)[0].float()))
                  for l in a.layers]
            try:
                with torch.no_grad():
                    model(input_ids=torch.tensor([seq], device=dev), use_cache=False, logits_to_keep=1)
            finally:
                for h in hs:
                    h.remove()
            read = {}
            with torch.no_grad():
                for lens_name in ("jpp", "logit"):
                    per = []
                    for l in a.layers:
                        h = cap[l] @ J[l].T if lens_name == "jpp" else cap[l]
                        lg = lm(norm(h.to(lm.weight.dtype))).float().masked_fill(~sem, -1e9)
                        pr = torch.softmax(lg, -1)
                        top = pr.topk(5)
                        rb = (lg > lg[:, bt].max(1).values[:, None]).sum(1)
                        rd = (lg > lg[:, dt].max(1).values[:, None]).sum(1)
                        ra = (lg > lg[:, at].max(1).values[:, None]).sum(1) if at else torch.full_like(rd, 10 ** 6)
                        used.update(top.indices.flatten().tolist())
                        per.append(dict(ids=top.indices.tolist(), p=[[round(x, 3) for x in r] for r in top.values.tolist()],
                                        bridge_rank=rb.tolist(), decoy_rank=rd.tolist(), answer_rank=ra.tolist()))
                    read[lens_name] = per
            used.update(seq)
            n_prompt = len(pid); start = len(tok(p[:p.rindex(TAILC)], add_special_tokens=False)["input_ids"])
            examples.append(dict(question_item=int(i), bridge=items.at[i, "e2"], bridge_type=items.at[i, "e2_type"], decoy=decoy[i],
                                 answer_entity=str(items.at[i, "e3"]), answer_words=aw,
                                 answer=items.at[i, "letter"], condition=lab, instruction=instr[lab], correct=ok, reply=text,
                                 tokens=seq, n_prompt=n_prompt, probe_window_start=start, readout=read))
            print(f"item {i} {items.at[i, 'e2']} | {lab}: {len(seq)} tokens, correct={ok}", flush=True)
    vocab = {int(t): tok.decode([t]) for t in sorted(used)}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(dict(layers=a.layers, lens_note="J++ lens released for google/gemma-4-31B (base model), applied to gemma-4-31B-it",
                                           vocab=vocab, examples=examples), ensure_ascii=False, separators=(",", ":")))
    print("VIEWER DATA DONE", len(examples), "examples", flush=True)


if __name__ == "__main__":
    main()
