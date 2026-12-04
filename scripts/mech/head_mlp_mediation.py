"""Do the main heads act on the probe directly or through the late MLPs? (2026-12-04, mechanism session, autonomous.)
Written for Gemma 4 31B (H0 vs L2), where the top ten heads together move about 70% of the gap and MLPs 27-30 about 65%,
so the two must overlap (scripts/mech/joint_patch.py).

Items, prompts, generation, grading, probes and patching as scripts/mech/joint_patch.py (patches at the question and
later tokens). Heads: the first --n-top of both half rankings in JOINT/meta.json (so not held out from the questions
here, which are the same seeded subsample). Per question, in both directions (induce: source HID, destination CTL;
reduce: the reverse), the destination run is run with:
  heads         the heads' outputs from the source run (total effect of the heads)
  heads, MLPs frozen   the same, with the outputs of the MLPs in --mlps held at the destination run's own clean values
                (what the heads do without passing through those MLPs)
  via MLPs      clean destination run in which only those MLPs' outputs are replaced by the ones they produced in the
                "heads" run (the part of the heads' effect that passes through the MLPs)
  MLPs          the MLPs' outputs from the source run (total effect of the MLPs)
  MLPs, heads frozen   the same, with the heads held at the destination run's clean outputs (heads later than an MLP
                could pass its effect on)
Writes OUT/med.npz, meta.json, med_summary.md.
Usage: python scripts/mech/head_mlp_mediation.py --config C --probe-dir P --layers-from L --variants V.json --joint JOINTDIR --mlps 27 28 29 30 31 32 --out DIR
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
from patch_components import boot, head_layout, run

ROWS = ("heads", "heads, MLPs frozen", "via MLPs", "MLPs", "MLPs, heads frozen")


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--joint"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L2")
    p.add_argument("--mlps", type=int, nargs="+", required=True); p.add_argument("--n-top", type=int, default=10)
    p.add_argument("--read-layers", type=int, nargs="*", default=None)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    p.add_argument("--max-items", type=int, default=0); p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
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
    if args.max_items and len(use) > args.max_items:
        use = np.sort(np.random.default_rng(args.seed).choice(use, args.max_items, replace=False))
    nI = len(use); dev = _input_device(model); col = np.array([sc.e2col[idx[j]] for j in use]); nR = len(read_layers)
    hk = sorted({("head", l) for l, _ in heads}); mk = [("mlp", l) for l in args.mlps]
    clean = np.zeros((3, nI, nR), np.float32); pat = np.zeros((2, nI, len(ROWS), nR), np.float32); top = np.zeros((2, nI, len(ROWS)), bool)

    def sc_rows(res, rows, n):
        return np.array([score(ws[l], res[l].reshape(-1, res[l].shape[-1]))[:, col[n]].float().reshape(rows, -1).mean(1).cpu().numpy() for l in read_layers]).T

    hslice = lambda cache, l, h: cache[("head", l)][:, h * hd[l]:(h + 1) * hd[l]]
    for n, j in enumerate(use):
        g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        seq = {c: P[c][0][j] + g for c in conds}; q0 = {c: P[c][1][j] for c in conds}; ts = {c: P[c][2][j] for c in conds}
        cache = {}
        for ci, c in enumerate(conds):
            got, res, _ = run(model, blocks, torch.tensor([seq[c]], device=dev), [], hk + mk if c != "none" else [], read_layers, q0[c], ts[c], hd)
            cache[c] = {key: v[0] for key, v in got.items()}; clean[ci, n] = sc_rows(res, 1, n)[0]
        for mi, (src, dst) in enumerate(((H, C), (C, H))):
            ids1 = torch.tensor([seq[dst]], device=dev); lpos = len(P[dst][0][j]) + k - 1
            hsrc = [(0, "head", l, h, hslice(cache[src], l, h)) for l, h in heads]; hdst = [(0, "head", l, h, hslice(cache[dst], l, h)) for l, h in heads]
            msrc = [(0, "mlp", l, -1, cache[src][("mlp", l)]) for l in args.mlps]; mdst = [(0, "mlp", l, -1, cache[dst][("mlp", l)]) for l in args.mlps]
            got, res, lg = run(model, blocks, ids1, hsrc, mk, read_layers, q0[dst], ts[dst], hd)
            outs = [(res, lg)]; mid = [(0, "mlp", l, -1, got[("mlp", l)][0]) for l in args.mlps]
            for specs in (hsrc + mdst, mid, msrc, msrc + hdst):
                _, res, lg = run(model, blocks, ids1, specs, [], read_layers, q0[dst], ts[dst], hd)
                outs.append((res, lg))
            for r, (res, lg) in enumerate(outs):
                pat[mi, n, r] = sc_rows(res, 1, n)[0]; top[mi, n, r] = (lg[0, lpos].argmax(-1) == g[k]).item()
        if n < 2 or (n + 1) % 20 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(out / "med.npz", clean=clean, pat=pat, top=top, col=col, heads=np.array(heads))
    rb = np.random.default_rng(0)
    L = [f"# Heads and MLPs: direct or through each other? ({H} vs {C}), {args.config}", "",
         f"{nI} questions. Heads: " + " ".join(f"{l}.{h}" for l, h in heads) + "; MLPs: " + " ".join(map(str, args.mlps)) + f". Cells: share of the {H}−{C} gap in the "
         f"own-bridge probe score (induce: {H}'s into the {C} run; reduce: the reverse), 95% bootstrap over questions; then the fraction of runs in which the "
         "answer letter stayed the top token. Patches at the question and later tokens.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, :, ri].std(); gap = clean[1, :, ri] - clean[2, :, ri]
        sh = np.stack([pat[0, :, :, ri] - clean[2, :, ri][:, None], clean[1, :, ri][:, None] - pat[1, :, :, ri]]) / gap.mean()
        mu, lo, hi = boot(sh.transpose(1, 0, 2), rb)
        L += [f"## Probe read at layer {rl}", "", f"Unpatched gap: {gap.mean() / sd:+.2f} SD of the no-instruction score.", "",
              "| run | induce | reduce | answer kept (induce / reduce) |", "|---|---|---|---|"]
        for ki, nm in enumerate(ROWS):
            L.append(f"| {nm} | {mu[0, ki]:+.0%} [{lo[0, ki]:+.0%}, {hi[0, ki]:+.0%}] | {mu[1, ki]:+.0%} [{lo[1, ki]:+.0%}, {hi[1, ki]:+.0%}] | {top[0, :, ki].mean():.2f} / {top[1, :, ki].mean():.2f} |")
        L.append("")
    (out / "med_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, heads=heads, read_layers=read_layers, n_used=nI,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("MED DONE", flush=True)


if __name__ == "__main__":
    main()
