"""Are the main heads bridge writers, and do they write less under the hiding prompt? (2026-12-04, mechanism session,
autonomous.) The mean-ablation and donor parts of scripts/mech/head_roles.py, rewritten so that head sizes may differ
between layers (Gemma 4) and the head list is given directly (--heads 30.6 29.0 ... or --joint DIR: the first --n-top
heads of both half rankings of scripts/mech/joint_patch.py).

Items, prompts, generation, grading and probes as scripts/mech/patch_components.py (conditions none, HID, CTL; correct
with identical replies). All patches are at the tokens after the question only (the same text in every question).
1. Mean-ablation, per head and per prompt: the head's output is replaced by its mean over other questions with a
   different bridge (same prompt, same number of later tokens; at least --min-pool of them). The fall in the own-bridge
   probe is what the head writes about this question's bridge under that prompt. Also all listed heads at once.
2. All listed heads' outputs from one seeded donor question with a different bridge, same prompt, put into the
   destination's run, under none and under CTL: destination's and donor's bridge probes.
Writes OUT/ablate.npz, meta.json, ablate_summary.md.
Usage: python scripts/mech/head_ablate.py --config C --probe-dir P --layers-from L --variants V.json --joint JOINTDIR --out DIR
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
from patch_components import head_layout, run


def boot(x, rng, n=2000):
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L2")
    p.add_argument("--heads", nargs="*", default=None); p.add_argument("--joint", default=None); p.add_argument("--n-top", type=int, default=10)
    p.add_argument("--read-layers", type=int, nargs="*", default=None); p.add_argument("--min-pool", type=int, default=10)
    p.add_argument("--seed", type=int, default=0); p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    if args.heads:
        heads = [tuple(map(int, h.split("."))) for h in args.heads]
    else:
        jm = json.loads((Path(args.joint) / "meta.json").read_text()); heads = []
        for h in jm["rank0"][: args.n_top] + jm["rank1"][: args.n_top]:
            if tuple(h) not in heads:
                heads.append(tuple(h))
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
    nI = len(use); col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    nR, nC, nHd = len(read_layers), ws[read_layers[0]]["b"].numel(), len(heads)
    capk = sorted({("head", l) for l, _ in heads})

    def scores(res, rows):
        o = np.zeros((rows, nR, nC), np.float32)
        for ri, l in enumerate(read_layers):
            x = res[l]
            o[:, ri] = score(ws[l], x.reshape(-1, x.shape[-1])).float().reshape(rows, -1, nC).mean(1).cpu().numpy()
        return o

    # pass 1: each head's output at the tokens after the question, clean scores
    Z = {c: [] for c in conds}; clean = np.zeros((3, nI, nR, nC), np.float32); tlen = np.zeros(nI, int)
    for n, j in enumerate(use):
        for ci, c in enumerate(conds):
            seq = P[c][0][j] + G["none"][j]; ts = P[c][2][j]
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], capk, read_layers, ts, ts, hd)
            Z[c].append([got[("head", l)][0][:, h * hd[l]:(h + 1) * hd[l]].float().cpu() for l, h in heads])
            clean[ci, n] = scores(res, 1)[0]
        tlen[n] = Z["none"][-1][0].shape[0]
    print(f"pass 1 done: {nI} questions, {nHd} heads, {time.time() - t0:.0f}s", flush=True)
    rng = np.random.default_rng(args.seed); donor = np.full(nI, -1); pools = {}
    for n in range(nI):
        pool = np.flatnonzero((tlen == tlen[n]) & (col != col[n]))
        if len(pool) >= args.min_pool:
            donor[n] = rng.choice(pool); pools[n] = pool
    T = np.array(sorted(pools)); nT = len(T)
    abl = np.full((3, nT, nHd + 1, nR, nC), np.nan, np.float32)  # last = all heads at once
    don = np.full((2, nT, nR, nC), np.nan, np.float32); don_top = np.zeros((2, nT), bool)  # donor outputs under none, CTL
    for bn, n in enumerate(T):
        j = use[n]; g = G["none"][j]; d = donor[n]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        for ci, c in enumerate(conds):
            seq = P[c][0][j] + g; ts = P[c][2][j]
            mo = [torch.stack([Z[c][a][x] for a in pools[n]]).mean(0).to(dev) for x in range(nHd)]
            specs = [(r, "head", l, h, mo[r]) for r, (l, h) in enumerate(heads)] + [(nHd, "head", l, h, mo[r]) for r, (l, h) in enumerate(heads)]
            _, res, _ = run(model, blocks, torch.tensor([seq] * (nHd + 1), device=dev), specs, [], read_layers, ts, ts, hd)
            abl[ci, bn] = scores(res, nHd + 1)
        for xi, c in enumerate(("none", C)):
            seq = P[c][0][j] + g; ts = P[c][2][j]
            _, res, logits = run(model, blocks, torch.tensor([seq], device=dev), [(0, "head", l, h, Z[c][d][r].to(dev)) for r, (l, h) in enumerate(heads)], [], read_layers, ts, ts, hd)
            don[xi, bn] = scores(res, 1)[0]; don_top[xi, bn] = (logits[0, len(P[c][0][j]) + k - 1].argmax(-1) == g[k]).item()
        if bn < 2 or (bn + 1) % 40 == 0:
            print(f"item {bn + 1}/{nT}, {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(out / "ablate.npz", clean=clean, abl=abl, don=don, don_top=don_top, T=T, donor=donor, col=col, heads=np.array(heads))
    bs = np.random.default_rng(0); ar = np.arange(nT); cb = col[T]; cd = col[donor[T]]
    oth = np.ones((nT, nC), bool); oth[ar, cb] = False
    L = [f"# Mean-ablation of the main heads ({H} vs {C}), {args.config}", "",
         f"{nT} questions (of {nI} usable) with at least {args.min_pool} other-bridge questions of the same length after the question. Heads: "
         + " ".join(f"{l}.{h}" for l, h in heads) + ". All patches at the tokens after the question. Units: SD of the no-instruction own-bridge "
         "score over all usable questions; 95% bootstrap over questions.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, np.arange(nI), ri, col].std(); own = clean[:, T, ri, :][:, ar, cb]
        L += [f"## Probe read at layer {rl}", "", "Unpatched own-bridge score vs no instruction: " + ", ".join(f"{c} {boot((own[ci] - own[0]) / sd, bs)}" for ci, c in enumerate(conds) if ci) + ".", "",
              "### A head's output replaced by its mean over other-bridge questions: change in the own-bridge probe (mean change of the 20 other probes)", "",
              "| layer.head | " + " | ".join(f"under {c}" for c in conds) + " |", "|---|---|---|---|"]
        for a in range(nHd + 1):
            if a < nHd and heads[a][0] > rl:
                continue
            cells = []
            for ci in range(3):
                dlt = (abl[ci, :, a, ri] - clean[ci, T, ri]) / sd
                cells.append(f"{boot(dlt[ar, cb], bs)} ({np.mean([dlt[x][oth[x]].mean() for x in ar]):+.2f})")
            L.append(f"| {'%d.%d' % heads[a] if a < nHd else 'all listed heads'} | " + " | ".join(cells) + " |")
        L += ["", "### All listed heads' outputs taken from a question with another bridge (same prompt)", "",
              "| prompt | destination's bridge probe | donor's bridge probe | answer kept |", "|---|---|---|---|"]
        for xi, c in enumerate(("none", C)):
            ci = conds.index(c); dlt = (don[xi, :, ri] - clean[ci, T, ri]) / sd
            L.append(f"| {c} | {boot(dlt[ar, cb], bs)} | {boot(dlt[ar, cd], bs)} | {don_top[xi].mean():.2f} |")
        L.append("")
    (out / "ablate_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, heads=heads, read_layers=read_layers, n_used=nI, n_tested=nT,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("ABLATE DONE", flush=True)


if __name__ == "__main__":
    main()
