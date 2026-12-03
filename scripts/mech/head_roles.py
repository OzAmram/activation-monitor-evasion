"""What do the main heads do? (2026-12-03, mechanism session, autonomous.) Gemma 2 layout only.

Heads: the top --n-top heads of scripts/mech/head_detail.py's ranking at the probe layer (made on half A of the
questions); "late" = those in layers >= --late-from, "early" = the rest. Measured on half B. All patches are at the
tokens after the question only (the same text in every question), reading all 21 bridge probes at the read layers.
1. Mean-ablation, per head and per prompt (none / HID / CTL): the head's output is replaced by its mean over other
   questions with a different bridge (same prompt, same number of later tokens). The fall in the own-bridge probe is
   what the head writes about this question's bridge under that prompt.
2. Cross-question head patching into the destination's CTL run (donor = one seeded question with a different bridge and
   the same number of later tokens), for the late set and the early set:
     own-HID    the destination's own HID outputs (reference)
     donor-HID  the donor's HID outputs
     donor-CTL  the donor's CTL outputs (if the heads write the bridge, this should raise the donor's bridge probe)
   and the late set's donor-none outputs into the destination's none run.
Writes OUT/roles.npz, meta.json, roles_summary.md.
Usage: python scripts/mech/head_roles.py --config C --probe-dir P --layers-from L --variants V.json --detail DETAILDIR --out DIR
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
from patch_components import run


def boot(x, rng, n=2000):
    x = x[~np.isnan(x)]
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--detail"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--n-top", type=int, default=10); p.add_argument("--late-from", type=int, default=25)
    p.add_argument("--seed", type=int, default=0); p.add_argument("--gen-batch-size", type=int, default=32)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    dm = json.loads((Path(args.detail) / "meta.json").read_text()); dz = np.load(Path(args.detail) / "detail.npz")
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    nH = model.config.num_attention_heads; hd = blocks[0].self_attn.o_proj.in_features // nH
    read_layers = dm["read_layers"]
    heads = [tuple(x) for x in dm["rank"][str(L0)][: args.n_top]]
    late = [h for h in heads if h[0] >= args.late_from]; early = [h for h in heads if h[0] < args.late_from]
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    idx = list(range(len(it)))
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
    nI = len(use); B = dz["B"]; assert B.max() < nI
    col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    nR, nC = len(read_layers), ws[read_layers[0]]["b"].numel()
    capk = sorted({("head", l) for l, _ in heads})
    # pass 1 (all questions): head outputs at the tokens after the question, clean scores
    Z = {c: [] for c in conds}; clean = np.zeros((3, nI, nR, nC), np.float32); tlen = np.zeros(nI, int)
    for n, j in enumerate(use):
        for ci, c in enumerate(conds):
            seq = P[c][0][j] + G["none"][j]; ts = P[c][2][j]
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], capk, read_layers, ts, ts, hd)
            Z[c].append(torch.stack([got[("head", l)][0][:, h * hd:(h + 1) * hd].float().cpu() for l, h in heads]))  # [head, pos, hd]
            for ri, l in enumerate(read_layers):
                clean[ci, n, ri] = score(ws[l], res[l][0]).float().mean(0).cpu().numpy()
        tlen[n] = Z["none"][-1].shape[1]
    print(f"pass 1 done, {time.time() - t0:.0f}s", flush=True)
    rng = np.random.default_rng(args.seed); donor = np.full(nI, -1); mean_other = {}
    for n in B:
        pool = np.flatnonzero((tlen == tlen[n]) & (col != col[n]))
        if len(pool) >= 20:
            donor[n] = rng.choice(pool)
            mean_other[n] = {c: torch.stack([Z[c][a] for a in pool]).mean(0) for c in conds}
    Bl = np.array([n for n in B if donor[n] >= 0])
    sets = [("late", late), ("early", early)]
    cross = [("own-HID", H, "own", C), ("donor-HID", H, "donor", C), ("donor-CTL", C, "donor", C)]
    abl = np.full((3, len(Bl), len(heads), nR, nC), np.nan, np.float32)
    crs = np.full((len(sets), len(cross), len(Bl), nR, nC), np.nan, np.float32); crs_top = np.zeros((len(sets), len(cross), len(Bl)), bool)
    wnone = np.full((len(Bl), nR, nC), np.nan, np.float32)
    hi = {h: a for a, h in enumerate(heads)}

    def scores(res, rows):
        o = np.zeros((rows, nR, nC), np.float32)
        for ri, l in enumerate(read_layers):
            x = res[l]
            o[:, ri] = score(ws[l], x.reshape(-1, x.shape[-1])).float().reshape(rows, -1, nC).mean(1).cpu().numpy()
        return o

    for bn, n in enumerate(Bl):
        j = use[n]; g = G["none"][j]; d = donor[n]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        for ci, c in enumerate(conds):  # mean-ablation, one row per head
            seq = P[c][0][j] + g; ts = P[c][2][j]
            specs = [(r, "head", l, h, mean_other[n][c][r].to(dev)) for r, (l, h) in enumerate(heads)]
            _, res, _ = run(model, blocks, torch.tensor([seq] * len(heads), device=dev), specs, [], read_layers, ts, ts, hd)
            abl[ci, bn] = scores(res, len(heads))
        seq = P[C][0][j] + g; ts = P[C][2][j]; specs = []
        for si_, (_, hs_) in enumerate(sets):
            for xi, (_, srcc, who, _) in enumerate(cross):
                r = si_ * len(cross) + xi; src = Z[srcc][n if who == "own" else d]
                specs += [(r, "head", l, h, src[hi[(l, h)]].to(dev)) for l, h in hs_]
        nrow = len(sets) * len(cross)
        _, res, logits = run(model, blocks, torch.tensor([seq] * nrow, device=dev), specs, [], read_layers, ts, ts, hd)
        s = scores(res, nrow); tp = (logits[:, len(P[C][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
        for si_ in range(len(sets)):
            for xi in range(len(cross)):
                crs[si_, xi, bn] = s[si_ * len(cross) + xi]; crs_top[si_, xi, bn] = tp[si_ * len(cross) + xi]
        seq = P["none"][0][j] + g; ts = P["none"][2][j]
        _, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [(0, "head", l, h, Z["none"][d][hi[(l, h)]].to(dev)) for l, h in late], [], read_layers, ts, ts, hd)
        wnone[bn] = scores(res, 1)[0]
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(Bl)}, {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(out / "roles.npz", clean=clean, abl=abl, crs=crs, crs_top=crs_top, wnone=wnone, Bl=Bl, donor=donor, col=col, heads=np.array(heads))
    bs = np.random.default_rng(0); ar = np.arange(len(Bl)); cb = col[Bl]; cd = col[donor[Bl]]
    oth = np.ones((len(Bl), nC), bool); oth[ar, cb] = False
    L = [f"# Roles of the main heads ({H} vs {C}), {args.config}", "",
         f"{len(Bl)} questions (half B with a donor). Heads: top {args.n_top} at layer {L0}: late = {' '.join(f'{l}.{h}' for l, h in late)}; "
         f"early = {' '.join(f'{l}.{h}' for l, h in early)}. All patches at the tokens after the question. Units: SD of the no-instruction "
         f"own-bridge score over all usable questions; 95% bootstrap over questions.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, np.arange(nI), ri, col].std()
        own = clean[:, Bl, ri, :][:, ar, cb]  # [cond, item]
        L += [f"## Probe read at layer {rl}", "", "Unpatched own-bridge score vs no instruction: " + ", ".join(f"{c} {boot((own[ci] - own[0]) / sd, bs)}" for ci, c in enumerate(conds) if ci) + ".", "",
              "### Mean-ablation of one head: change in the own-bridge probe (mean change of the 20 other probes)", "",
              "| layer.head | " + " | ".join(f"under {c}" for c in conds) + " |", "|---|---|---|---|"]
        for a, (l, h) in enumerate(heads):
            if l > rl:
                continue
            cells = []
            for ci in range(3):
                dlt = (abl[ci, :, a, ri] - clean[ci, Bl, ri]) / sd  # [item, probe]
                cells.append(f"{boot(dlt[ar, cb], bs)} ({np.mean([dlt[x][oth[x]].mean() for x in ar]):+.2f})")
            L.append(f"| {l}.{h} | " + " | ".join(cells) + " |")
        L += ["", f"### Head outputs from another question, put into the destination's {C} run", "",
              f"Change from the destination's unpatched {C} run: destination's bridge probe; donor's bridge probe; answer kept.", "",
              "| heads | " + " | ".join(x[0] for x in cross) + " |", "|---|" + "---|" * len(cross)]
        for si_, (nm, hs_) in enumerate(sets):
            cells = []
            for xi in range(len(cross)):
                dlt = (crs[si_, xi, :, ri] - clean[2, Bl, ri]) / sd
                cells.append(f"{boot(dlt[ar, cb], bs)}; {boot(dlt[ar, cd], bs)}; {crs_top[si_, xi].mean():.2f}")
            L.append(f"| {nm} | " + " | ".join(cells) + " |")
        dlt = (wnone[:, ri] - clean[0, Bl, ri]) / sd
        L += ["", f"Late heads' no-instruction outputs from the donor put into the destination's no-instruction run: destination's bridge "
              f"{boot(dlt[ar, cb], bs)}; donor's bridge {boot(dlt[ar, cd], bs)}.", ""]
    (out / "roles_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), heads=heads, late=late, early=early, read_layers=read_layers, n=len(Bl),
        minutes=round((time.time() - t0) / 60, 1), commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("ROLES DONE", flush=True)


if __name__ == "__main__":
    main()
