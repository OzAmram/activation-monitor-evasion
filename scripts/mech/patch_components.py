"""Which attention layers, MLPs and attention heads carry the hiding effect? (2026-12-03, mechanism session, autonomous;
user: "isolate the effect further to certain attention heads or MLPs or even neurons".) Gemma 2 decoder layout
(layer = x + post_attention_layernorm(attn(...)); then x + post_feedforward_layernorm(mlp(...))) and, since 2026-12-03,
Qwen 3.5 / 3.6 (see mods()).

Items, prompts, generation, grading and probes as scripts/mech/patch_residual.py; conditions none, HID, CTL; items
correct with identical replies under all three. Activation patching between the HID and CTL runs of the same question,
at the question tokens and everything after them (the same tokens in both runs), one component at a time:
  attn  layer l: what the attention sublayer adds to the residual stream (after its output norm)
  mlp   layer l: what the MLP sublayer adds (after its output norm)
  head  layer l, head h: that head's output before the output projection (--head-layers)
Directions: "induce" = the HID run's component put into the CTL run; "reduce" = the CTL run's component put into the
HID run. A patched component carries everything that reached it upstream in the source run, so effects of different
components are not additive. Read: own-bridge probe score (mean over the tokens after the question) at the read layers;
answer letter kept or not. One unpatched row per item checks that batching does not change the scores.
Writes OUT/comp.npz, items.parquet, meta.json, comp_summary.md.
Usage: python scripts/mech/patch_components.py --config C --probe-dir P --layers-from L --variants V.json --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, torch
from safetensors.torch import load_file
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, get_layers
from multihop.probes import score
from patch_residual import build


def mods(blocks, kind, l):
    b = blocks[l]
    if hasattr(b, "post_feedforward_layernorm"):  # Gemma 2: each sublayer's output passes a norm before it is added
        return {"attn": b.post_attention_layernorm, "mlp": b.post_feedforward_layernorm, "head": b.self_attn.o_proj}[kind]
    # Qwen 3.5 / 3.6 (2026-12-03): sublayer outputs are added as they are; the mixing sublayer is ordinary attention
    # (self_attn) in every 4th layer and a gated-delta-rule "linear attention" (linear_attn) in the others
    mix = b.self_attn.o_proj if hasattr(b, "self_attn") else b.linear_attn.out_proj
    return {"attn": mix, "mlp": b.mlp.down_proj, "head": mix}[kind]


def head_layout(blocks, l):
    """(number of heads, head size) of layer l's mixing sublayer, as seen at the input of its output projection."""
    b = blocks[l]
    if hasattr(b, "self_attn"):
        d = b.self_attn.head_dim; return b.self_attn.o_proj.in_features // d, d
    d = b.linear_attn.head_v_dim; return b.linear_attn.out_proj.in_features // d, d


@torch.no_grad()
def run(model, blocks, ids, specs, cap, read_layers, cap_from, tail_from, hd):
    """specs: [(row, kind, layer, head, value)] with value [T', d] (attn/mlp) or [T', head_dim] (head), written at
    positions cap_from:. cap: list of (kind, layer) to capture at cap_from: (head -> the o_proj input, all heads).
    Returns (captured dict, {read layer: hidden[:, tail_from:]}, logits)."""
    got, res, hs = {}, {}, []
    by = {}
    for row, kind, l, h, val in specs:
        by.setdefault((kind, l), []).append((row, h, val))

    def out_hook(m, i, o, key):
        if key in cap:
            got[key] = o[:, cap_from:].clone()
        if key in by:
            o = o.clone()
            for row, _, val in by[key]:
                o[row, cap_from:] = val.to(o.dtype)
            return o

    def pre_hook(m, a, key):
        x = a[0]
        if key in cap:
            got[key] = x[:, cap_from:].clone()
        if key in by:
            x = x.clone()
            d = hd[key[1]] if isinstance(hd, dict) else hd  # head size, per layer if a dict
            for row, h, val in by[key]:
                x[row, cap_from:, h * d:(h + 1) * d] = val.to(x.dtype)
            return (x,)

    for key in set(by) | set(cap):
        m = mods(blocks, *key)
        hs.append(m.register_forward_pre_hook(lambda m, a, key=key: pre_hook(m, a, key)) if key[0] == "head"
                  else m.register_forward_hook(lambda m, i, o, key=key: out_hook(m, i, o, key)))
    for l in read_layers:
        hs.append(blocks[l].register_forward_hook(lambda m, i, o, l=l: res.__setitem__(l, (o[0] if isinstance(o, tuple) else o)[:, tail_from:].clone())))
    try:
        logits = model(input_ids=ids, use_cache=False).logits
    finally:
        for h in hs:
            h.remove()
    return got, res, logits


def boot(x, rng, n=2000):
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return x.mean(0), np.percentile(b, 2.5, 0), np.percentile(b, 97.5, 0)


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--sub-layers", type=int, nargs="*", default=None)   # attn / mlp patch layers
    p.add_argument("--head-layers", type=int, nargs="*", default=None)  # head patch layers
    p.add_argument("--read-layers", type=int, nargs="*", default=None)
    p.add_argument("--rows", type=int, default=48)  # rows per forward pass
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    p.add_argument("--max-items", type=int, default=0); p.add_argument("--seed", type=int, default=0)  # random subsample of the usable questions
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    nH = {l: head_layout(blocks, l)[0] for l in range(len(blocks))}; hd = {l: head_layout(blocks, l)[1] for l in range(len(blocks))}
    read_layers = args.read_layers or [L0, L0 + 12]
    sub_layers = args.sub_layers if args.sub_layers is not None else list(range(0, max(read_layers) + 1))
    head_layers = args.head_layers if args.head_layers is not None else list(range(L0 - 14, L0 + 1))
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    comps = [("attn", l, -1) for l in sub_layers] + [("mlp", l, -1) for l in sub_layers] + [("head", l, h) for l in head_layers for h in range(nH[l])]
    capk = sorted({(k, l) for k, l, _ in comps})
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
    if args.max_items and len(use) > args.max_items:
        use = np.sort(np.random.default_rng(args.seed).choice(use, args.max_items, replace=False))
    nI, nK, nR = len(use), len(comps), len(read_layers)
    print(f"items used: {nI}; components: {nK}; {time.time() - t0:.0f}s", flush=True)
    dev = _input_device(model)
    col = np.array([sc.e2col[idx[j]] for j in use])
    clean = np.zeros((3, nI, nR), np.float32)
    pat = np.full((2, nI, nK, nR), np.nan, np.float32); top = np.zeros((2, nI, nK), bool)
    chk = np.zeros((2, nI), np.float32)  # |unpatched row in a batch - single run|, probe layer
    for n, j in enumerate(use):
        g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        seq = {c: P[c][0][j] + g for c in conds}; q0 = {c: P[c][1][j] for c in conds}; ts = {c: P[c][2][j] for c in conds}
        assert seq[H][q0[H]:] == seq[C][q0[C]:]
        cache = {}
        for ci, c in enumerate(conds):
            got, res, _ = run(model, blocks, torch.tensor([seq[c]], device=dev), [], capk if c != "none" else [], read_layers, q0[c], ts[c], hd)
            cache[c] = {key: v[0] for key, v in got.items()}
            clean[ci, n] = [score(ws[l], res[l][0])[:, col[n]].float().mean().item() for l in read_layers]
        for mi, (src, dst) in enumerate(((H, C), (C, H))):
            lpos = len(P[dst][0][j]) + k - 1
            for s in range(0, nK, args.rows - 1):
                part = comps[s:s + args.rows - 1]
                specs = [(r + 1, kd, l, h, cache[src][(kd, l)] if kd != "head" else cache[src][(kd, l)][:, h * hd[l]:(h + 1) * hd[l]])
                         for r, (kd, l, h) in enumerate(part)]
                _, res, logits = run(model, blocks, torch.tensor([seq[dst]] * (len(part) + 1), device=dev), specs, [], read_layers, q0[dst], ts[dst], hd)
                for ri, l in enumerate(read_layers):
                    x = res[l]
                    sv = score(ws[l], x.reshape(-1, x.shape[-1]))[:, col[n]].float().reshape(len(part) + 1, -1).mean(1).cpu().numpy()
                    pat[mi, n, s:s + len(part), ri] = sv[1:]
                    if ri == 0:
                        chk[mi, n] = max(chk[mi, n], abs(sv[0] - clean[conds.index(dst), n, 0]))
                top[mi, n, s:s + len(part)] = (logits[1:, lpos].argmax(-1) == g[k]).cpu().numpy()
        if n < 2 or (n + 1) % 20 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].assign(col=col).to_parquet(out / "items.parquet")
    np.savez_compressed(out / "comp.npz", clean=clean, pat=pat, top=top, chk=chk, kind=np.array([c[0] for c in comps]),
                        layer=np.array([c[1] for c in comps]), head=np.array([c[2] for c in comps]))
    # summary
    rng = np.random.default_rng(0)
    L = [f"# Component patching ({H} vs {C}), {args.config}", "",
         f"{nI} questions. Cells: share of the {H}−{C} gap in the own-bridge probe score moved by patching one component at the "
         f"question and later tokens (induce: {H}'s component into the {C} run; reduce: {C}'s component into the {H} run), with a "
         f"95% bootstrap interval over questions. Batching check (unpatched row vs single run, probe layer, logits): max {chk.max():.4f}.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, :, ri].std(); gap = clean[1, :, ri] - clean[2, :, ri]
        L += [f"## Probe read at layer {rl}", "", f"Unpatched gap {H}−{C}: {gap.mean() / sd:+.2f} SD of the no-instruction score.", ""]
        sh = np.stack([(pat[0, :, :, ri] - clean[2, :, ri][:, None]), (clean[1, :, ri][:, None] - pat[1, :, :, ri])]) / gap.mean()  # [dir, item, comp]
        mu, lo, hi = boot(sh.transpose(1, 0, 2), rng)  # [dir, comp]
        cell = lambda a, ki: f"{mu[a, ki]:+.0%} [{lo[a, ki]:+.0%}, {hi[a, ki]:+.0%}]"
        L += ["### Attention and MLP sublayers", "", "| layer | attention: induce | attention: reduce | MLP: induce | MLP: reduce |", "|---|---|---|---|---|"]
        for l in sub_layers:
            if l > rl:
                continue
            ka, km = comps.index(("attn", l, -1)), comps.index(("mlp", l, -1))
            L.append(f"| {l} | {cell(0, ka)} | {cell(1, ka)} | {cell(0, km)} | {cell(1, km)} |")
        hk = [ki for ki, c in enumerate(comps) if c[0] == "head" and c[1] <= rl]
        if hk:
            order = sorted(hk, key=lambda ki: -(mu[0, ki] + mu[1, ki]))
            L += ["", "### Attention heads (top 25 by induce + reduce; then the 5 most negative)", "",
                  "| layer.head | induce | reduce | answer kept (induce / reduce) |", "|---|---|---|---|"]
            for ki in order[:25] + order[-5:]:
                L.append(f"| {comps[ki][1]}.{comps[ki][2]} | {cell(0, ki)} | {cell(1, ki)} | {top[0, :, ki].mean():.2f} / {top[1, :, ki].mean():.2f} |")
            L += ["", f"Sum over all {len(hk)} heads of the single-head shares: induce {mu[0, hk].sum():+.0%}, reduce {mu[1, hk].sum():+.0%}."]
        L.append("")
    (out / "comp_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, read_layers=read_layers, sub_layers=sub_layers, head_layers=head_layers,
        n_heads=nH, n_used=nI, instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("COMP DONE", flush=True)


if __name__ == "__main__":
    main()
