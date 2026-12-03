"""Save each question's mean residual over the tokens after the question, under none / HID / CTL (2026-12-02, mechanism
session), for offline decoding analyses (scripts/mech/decode_bridge.py). Items, prompts, generation and grading as
scripts/mech/patch_residual.py. Kept: questions answered correctly under all three prompts (each prompt with its own
reply); `same_reply` marks those whose reply tokens are identical in all three (the set the patching scripts use).
Writes OUT/means.npz (X [cond, item, layer, hidden] float16, col, same_reply, layers), items.parquet, meta.json.
Usage: python scripts/mech/collect_item_means.py --config C --probe-dir P --layers-from L --variants V.json --out DIR [--layers ...]
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, torch
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, get_layers
from patch_residual import build, forward


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--layers", type=int, nargs="*", default=None)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    conds = ["none", args.hid, args.ctl]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    layers = args.layers or [l for l in (L0 - 8, L0 - 4, L0, L0 + 4, L0 + 8, L0 + 12) if l < len(blocks)]
    idx = list(range(args.limit_items or len(it)))
    P, G, OK = {}, {}, {}
    for c in conds:
        P[c] = build(sc, instr[c], idx)
        G[c] = [g for g, _ in si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)]
        ok = []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"]))
        OK[c] = np.array(ok)
    use = np.flatnonzero(np.all([OK[c] for c in conds], 0))
    same = np.array([all(G[c][j] == G["none"][j] for c in conds) for j in use])
    print(f"items kept: {len(use)} (same reply in all: {int(same.sum())}), {time.time() - t0:.0f}s", flush=True)
    dev = _input_device(model)
    X = np.zeros((3, len(use), len(layers), model.config.hidden_size if hasattr(model.config, "hidden_size") else blocks[0].mlp.down_proj.out_features), np.float16)
    for n, j in enumerate(use):
        for ci, c in enumerate(conds):
            cap, _ = forward(model, blocks, torch.tensor([P[c][0][j] + G[c][j]], device=dev), {}, layers, P[c][2][j])
            for li, l in enumerate(layers):
                X[ci, n, li] = cap[l][0].float().mean(0).cpu().numpy()
    col = np.array([sc.e2col[idx[j]] for j in use])
    np.savez_compressed(out / "means.npz", X=X, col=col, same_reply=same, layers=np.array(layers))
    it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e1", "e2", "e3", "e2_type", "letter"]].assign(col=col, same_reply=same).to_parquet(out / "items.parquet")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, layers=layers, n_kept=len(use), probe_layer=L0,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("MEANS DONE", flush=True)


if __name__ == "__main__":
    main()
