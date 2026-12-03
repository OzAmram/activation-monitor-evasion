"""Follow-up to scripts/mech/patch_components.py (2026-12-03, mechanism session, autonomous): how few attention heads
carry the hiding effect, and what do they read? Gemma 2 layout only.

Uses COMP/comp.npz (single-head patching) to rank heads, on a seeded half A of the questions only; everything below is
measured on the other half B (so heads are not chosen on the questions they are tested on).
1. Joint patching on half B: the top-k heads (k in --ks) patched together between the HID and CTL runs (induce: HID's
   head outputs into the CTL run; reduce: the reverse), ranking by induce + reduce share at each read layer; controls:
   k random heads from the same layers (seeded), and all attention sublayers of layers --band patched together.
2. Attention of the top --n-att heads (ranked at the probe layer) on half B: share of each head's attention, from the
   tokens after the question, that goes to: the text before the instruction, the instruction's first sentence (s1),
   its second clause (s2), its last clause (s3), the question, and the tokens after the question; under HID and CTL.
Writes OUT/detail.npz, meta.json, detail_summary.md.
Usage: python scripts/mech/head_detail.py --config C --probe-dir P --layers-from L --variants V.json --comp COMPDIR --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, pandas as pd, torch
from safetensors.torch import load_file
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, get_layers
from multihop.probes import score
from patch_residual import build
from patch_components import run, boot
from block_attention import spans

SEG = ("before instruction", "s1", "s2", "s3", "question", "after question")


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--comp"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--ks", type=int, nargs="*", default=[1, 2, 3, 5, 10, 20, 40])
    p.add_argument("--band", type=int, nargs=2, default=None)
    p.add_argument("--n-att", type=int, default=20); p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    z = np.load(Path(args.comp) / "comp.npz"); cm = json.loads((Path(args.comp) / "meta.json").read_text()); citems = pd.read_parquet(Path(args.comp) / "items.parquet")
    read_layers = cm["read_layers"]
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    nH = model.config.num_attention_heads; hd = blocks[0].self_attn.o_proj.in_features // nH
    band = args.band or [L0 - 13, L0]
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    idx = list(range(args.limit_items or len(it)))
    P, G, OK, LET = {}, {}, {}, {}
    for c in conds:
        P[c] = build(sc, instr[c], idx)
        G[c] = [g for g, _ in si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)]
        ok, let = [], []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"])); let.append(mt.group(1) if mt else "")
        OK[c], LET[c] = np.array(ok), let
    use = np.flatnonzero(np.all([OK[c] for c in conds], 0) & np.array([all(G[c][j] == G["none"][j] for c in conds) for j in range(len(idx))]))
    nI = len(use)
    if not args.limit_items:
        assert list(it.iloc[[idx[j] for j in use]]["item_id"]) == list(citems["item_id"]), "items differ from the component run"
    col = np.array([sc.e2col[idx[j]] for j in use])
    perm = np.random.default_rng(args.seed).permutation(len(citems)); A = np.sort(perm[: len(perm) // 2])
    B = np.array([n for n in range(nI) if n not in set(A)]) if not args.limit_items else np.arange(nI)
    # rank heads on half A
    hk = np.flatnonzero(z["kind"] == "head"); hl, hh = z["layer"][hk], z["head"][hk]
    rank = {}
    for ri, rl in enumerate(read_layers):
        gap = (z["clean"][1, A, ri] - z["clean"][2, A, ri]).mean()
        sh = ((z["pat"][0, A][:, hk, ri] - z["clean"][2, A, ri][:, None]).mean(0) + (z["clean"][1, A, ri][:, None] - z["pat"][1, A][:, hk, ri]).mean(0)) / gap
        sh[hl > rl] = -np.inf
        rank[rl] = [(int(hl[a]), int(hh[a])) for a in np.argsort(-sh)]
    rng = np.random.default_rng(args.seed + 1)
    sets = []  # (name, read layer used for ranking or None, [(kind, layer, head)])
    for rl in read_layers:
        for k in args.ks:
            sets.append((f"top {k} (ranked at {rl})", [("head", l, h) for l, h in rank[rl][:k]]))
    pool = [(int(l), int(h)) for l, h in zip(hl, hh) if l <= L0]
    for k in args.ks:
        pick = rng.choice(len(pool), k, replace=False)
        sets.append((f"random {k} (layers {min(hl)}–{L0})", [("head",) + pool[a] for a in pick]))
    sets.append((f"all attention sublayers {band[0]}–{band[1]}", [("attn", l, -1) for l in range(band[0], band[1] + 1)]))
    capk = sorted({(k, l) for _, s in sets for k, l, _ in s})
    att_heads = rank[L0][: args.n_att]; att_layers = sorted({l for l, _ in att_heads})
    for b in blocks:
        b.self_attn.config._attn_implementation = "eager"  # attention weights are needed; checked against the saved clean scores below
    dev = _input_device(model)
    nS, nR = len(sets), len(read_layers)
    clean = np.zeros((3, len(B), nR), np.float32); pat = np.zeros((2, len(B), nS, nR), np.float32); top = np.zeros((2, len(B), nS), bool)
    att = np.zeros((2, len(B), len(att_heads), len(SEG)), np.float32)
    for bn, n in enumerate(B):
        j = use[n]; g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        seq = {c: P[c][0][j] + g for c in conds}; q0 = {c: P[c][1][j] for c in conds}; ts = {c: P[c][2][j] for c in conds}
        cache = {}
        for ci, c in enumerate(conds):
            aw, hs = {}, []
            if c != "none":
                for l in att_layers:
                    hs.append(blocks[l].self_attn.register_forward_hook(lambda m, i, o, l=l: aw.__setitem__(l, o[1][0, :, ts[c]:].float())))
            try:
                got, res, _ = run(model, blocks, torch.tensor([seq[c]], device=dev), [], capk if c != "none" else [], read_layers, q0[c], ts[c], hd)
            finally:
                for h_ in hs:
                    h_.remove()
            cache[c] = {key: v[0] for key, v in got.items()}
            clean[ci, bn] = [score(ws[l], res[l][0])[:, col[n]].float().mean().item() for l in read_layers]
            if c != "none":
                sp = spans(tok, sc, instr[c], idx[j]); T = len(seq[c])
                seg = [list(range(0, sp["all"][0])), sp["s1"], sp["s2"], sp["s3"], list(range(q0[c], ts[c])), list(range(ts[c], T))]
                for a, (l, h) in enumerate(att_heads):
                    w = aw[l][h]  # [rows after the question, T]
                    att[ci - 1, bn, a] = [w[:, s].sum(1).mean().item() for s in seg]
        for mi, (src, dst) in enumerate(((H, C), (C, H))):
            lpos = len(P[dst][0][j]) + k - 1
            specs = [(r, kd, l, h, cache[src][(kd, l)] if kd != "head" else cache[src][(kd, l)][:, h * hd:(h + 1) * hd])
                     for r, (_, s) in enumerate(sets) for kd, l, h in s]
            _, res, logits = run(model, blocks, torch.tensor([seq[dst]] * nS, device=dev), specs, [], read_layers, q0[dst], ts[dst], hd)
            for ri, l in enumerate(read_layers):
                x = res[l]
                pat[mi, bn, :, ri] = score(ws[l], x.reshape(-1, x.shape[-1]))[:, col[n]].float().reshape(nS, -1).mean(1).cpu().numpy()
            top[mi, bn] = (logits[:, lpos].argmax(-1) == g[k]).cpu().numpy()
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(B)}, {time.time() - t0:.0f}s", flush=True)
    dchk = float(np.abs(clean - z["clean"][:, B]).max()) if not args.limit_items else float("nan")
    np.savez_compressed(out / "detail.npz", clean=clean, pat=pat, top=top, att=att, B=B, A=A, att_heads=np.array(att_heads),
                        set_names=np.array([s[0] for s in sets]))
    bs = np.random.default_rng(0)
    L = [f"# Head detail ({H} vs {C}), {args.config}", "",
         f"Heads ranked on {len(A)} questions; everything here measured on the other {len(B)}. Shares of the {H}−{C} gap in the own-bridge "
         f"probe score, 95% bootstrap over questions. Check: unpatched scores with the attention-weight code path vs the component run, "
         f"max difference {dchk:.4f} logits.", ""]
    for ri, rl in enumerate(read_layers):
        sd = z["clean"][0, :, ri].std(); gap = clean[1, :, ri] - clean[2, :, ri]
        sh = np.stack([pat[0, :, :, ri] - clean[2, :, ri][:, None], clean[1, :, ri][:, None] - pat[1, :, :, ri]], 1) / gap.mean()  # [item, dir, set]
        mu, lo, hi = boot(sh, bs)
        L += [f"## Joint patching, probe read at layer {rl}", "", f"Unpatched gap on these questions: {gap.mean() / sd:+.2f} SD.", "",
              "| heads patched together | induce | reduce | answer kept (induce / reduce) | which |", "|---|---|---|---|---|"]
        for s_, (nm, s) in enumerate(sets):
            if "ranked at" in nm and f"ranked at {rl})" not in nm:
                continue
            if any(l > rl for _, l, _ in s):
                continue
            which = " ".join(f"{l}.{h}" for kd, l, h in s[:10]) + (" …" if len(s) > 10 else "") if s[0][0] == "head" else ""
            L.append(f"| {nm} | {mu[0, s_]:+.0%} [{lo[0, s_]:+.0%}, {hi[0, s_]:+.0%}] | {mu[1, s_]:+.0%} [{lo[1, s_]:+.0%}, {hi[1, s_]:+.0%}] | "
                     f"{top[0, :, s_].mean():.2f} / {top[1, :, s_].mean():.2f} | {which} |")
        L.append("")
    L += [f"## Where the top {len(att_heads)} heads (ranked at layer {L0}) look, from the tokens after the question", "",
          f"Share of attention (mean over those tokens and questions) under {H} / {C}.", "",
          "| layer.head | " + " | ".join(SEG) + " |", "|---|" + "---|" * len(SEG)]
    for a, (l, h) in enumerate(att_heads):
        L.append(f"| {l}.{h} | " + " | ".join(f"{att[0, :, a, s].mean():.2f} / {att[1, :, a, s].mean():.2f}" for s in range(len(SEG))) + " |")
    (out / "detail_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), read_layers=read_layers, rank={str(k): v[:60] for k, v in rank.items()},
        sets=[(n_, s) for n_, s in sets], n_A=len(A), n_B=len(B), minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("DETAIL DONE", flush=True)


if __name__ == "__main__":
    main()
