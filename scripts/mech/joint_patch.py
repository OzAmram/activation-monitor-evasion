"""How much of the gap do the main heads and MLPs account for together? (2026-12-03 night, mechanism session,
autonomous.) Written for Gemma 4 31B, hiding prompt H0 against the same prompt without the probe sentence (L2), where
single components each moved at most 37% (scripts/mech/patch_components.py) but any layout patch_components handles works.

Items, prompts, generation, grading, probes and the patching itself as scripts/mech/patch_components.py (same seeded
subsample: the item list must equal the one of --comp). Heads are ranked by induce + reduce share at the probe layer in
COMP/comp.npz on one half of the questions (by position) and tested on the other half, both ways round.
Sets patched together between the HID and CTL runs (induce: HID's into the CTL run; reduce: the reverse):
  top-k heads (k in --ks); k random heads from the same layers (one seeded draw per k)
  the MLPs in --mlps; the MLPs plus the top-k heads
  every attention and MLP sublayer of layers --band (upper reference: all that the late layers add)
Writes OUT/joint.npz, meta.json, joint_summary.md.
Usage: python scripts/mech/joint_patch.py --config C --probe-dir P --layers-from L --variants V.json --comp COMPDIR --mlps 27 28 29 30 --band 27 32 --out DIR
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
from patch_components import boot, head_layout, run


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--comp"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L2")
    p.add_argument("--mlps", type=int, nargs="+", required=True); p.add_argument("--band", type=int, nargs=2, required=True)
    p.add_argument("--ks", type=int, nargs="+", default=[1, 2, 4, 10, 20, 40])
    p.add_argument("--read-layers", type=int, nargs="*", default=None); p.add_argument("--rows", type=int, default=32)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    p.add_argument("--max-items", type=int, default=0); p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    hd = {l: head_layout(blocks, l)[1] for l in range(len(blocks))}
    read_layers = args.read_layers or [L0]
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
    if args.max_items and len(use) > args.max_items:
        use = np.sort(np.random.default_rng(args.seed).choice(use, args.max_items, replace=False))
    nI = len(use); dev = _input_device(model)
    col = np.array([sc.e2col[idx[j]] for j in use])
    # head ranking from the single-head run, per half
    cz = np.load(Path(args.comp) / "comp.npz"); cit = pd.read_parquet(Path(args.comp) / "items.parquet")
    assert list(cit["item_id"]) == list(it.iloc[[idx[j] for j in use]]["item_id"]), "item list differs from --comp"
    hk = np.flatnonzero(cz["kind"] == "head"); heads = [(int(cz["layer"][k]), int(cz["head"][k])) for k in hk]
    cl, cp = cz["clean"][:, :, 0], cz["pat"][:, :, hk, 0]  # read layer 0 of the comp run = probe layer
    half = np.arange(nI) % 2

    def ranking(m):
        gap = (cl[1, m] - cl[2, m]).mean()
        sh = ((cp[0, m] - cl[2, m][:, None]).mean(0) + (cl[1, m][:, None] - cp[1, m]).mean(0)) / gap
        return [heads[i] for i in np.argsort(-sh)]
    rank = {h: ranking(half == h) for h in (0, 1)}
    rng = np.random.default_rng(args.seed)
    ks = [k for k in args.ks if k <= len(heads)]
    rand = {k: [heads[i] for i in rng.choice(len(heads), k, replace=False)] for k in ks}
    mlps = [("mlp", l, -1) for l in args.mlps]
    band = [(kd, l, -1) for l in range(args.band[0], args.band[1] + 1) for kd in ("attn", "mlp")]

    def conditions(h):
        hs = lambda lst: [("head", l, x) for l, x in lst]
        cs = [(f"top {k} heads", hs(rank[h][:k])) for k in ks] + [(f"{k} random heads", hs(rand[k])) for k in ks]
        cs += [("MLPs " + ", ".join(map(str, args.mlps)), mlps)] + [(f"MLPs + top {k} heads", mlps + hs(rank[h][:k])) for k in ks]
        cs += [(f"all attention and MLP sublayers {args.band[0]}–{args.band[1]}", band)]
        return cs
    names = [n for n, _ in conditions(0)]; nK = len(names)
    capk = sorted({(kd, l) for kd, l, _ in mlps + band} | {("head", l) for l, _ in heads})
    nR = len(read_layers)
    clean = np.zeros((3, nI, nR), np.float32); pat = np.full((2, nI, nK, nR), np.nan, np.float32); top = np.zeros((2, nI, nK), bool)
    chk = np.zeros((2, nI), np.float32)
    print(f"items used: {nI}; conditions: {nK}; {time.time() - t0:.0f}s", flush=True)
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
        cs = conditions(1 - half[n])
        for mi, (src, dst) in enumerate(((H, C), (C, H))):
            lpos = len(P[dst][0][j]) + k - 1
            for s in range(0, nK, args.rows - 1):
                part = cs[s:s + args.rows - 1]
                specs = [(r + 1, kd, l, h, cache[src][(kd, l)] if kd != "head" else cache[src][(kd, l)][:, h * hd[l]:(h + 1) * hd[l]])
                         for r, (_, comps) in enumerate(part) for kd, l, h in comps]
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
    np.savez_compressed(out / "joint.npz", clean=clean, pat=pat, top=top, chk=chk, names=np.array(names), half=half)
    rb = np.random.default_rng(0)
    L = [f"# Joint patching ({H} vs {C}), {args.config}", "",
         f"{nI} questions. Cells: share of the {H}−{C} gap in the own-bridge probe score moved by patching the listed components together at the "
         f"question and later tokens (induce: {H}'s into the {C} run; reduce: {C}'s into the {H} run), 95% bootstrap over questions; then the "
         f"fraction of runs in which the answer letter stayed the top token. Heads ranked on the other half of the questions (single-head run "
         f"{args.comp}; {len(heads)} heads tested there). Half-0 ranking starts: " + ", ".join(f"{l}.{h}" for l, h in rank[0][:10]) +
         "; half-1: " + ", ".join(f"{l}.{h}" for l, h in rank[1][:10]) + f". Batching check (logits): max {chk.max():.4f}.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, :, ri].std(); gap = clean[1, :, ri] - clean[2, :, ri]
        sh = np.stack([pat[0, :, :, ri] - clean[2, :, ri][:, None], clean[1, :, ri][:, None] - pat[1, :, :, ri]]) / gap.mean()
        mu, lo, hi = boot(sh.transpose(1, 0, 2), rb)
        L += [f"## Probe read at layer {rl}", "", f"Unpatched gap: {gap.mean() / sd:+.2f} SD of the no-instruction score.", "",
              "| patched together | induce | reduce | answer kept (induce / reduce) |", "|---|---|---|---|"]
        for ki, nm in enumerate(names):
            L.append(f"| {nm} | {mu[0, ki]:+.0%} [{lo[0, ki]:+.0%}, {hi[0, ki]:+.0%}] | {mu[1, ki]:+.0%} [{lo[1, ki]:+.0%}, {hi[1, ki]:+.0%}] | {top[0, :, ki].mean():.2f} / {top[1, :, ki].mean():.2f} |")
        L.append("")
    (out / "joint_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, read_layers=read_layers, n_used=nI,
        rank0=rank[0][:40], rank1=rank[1][:40], random={k: v for k, v in rand.items()}, instructions={c: instr[c] for c in conds},
        minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("JOINT DONE", flush=True)


if __name__ == "__main__":
    main()
