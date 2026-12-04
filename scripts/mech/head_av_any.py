"""Do given heads write differently under the hiding prompt because they attend differently, or because what they
attend to has changed? And which source tokens do they read the bridge from? (2026-12-04, mechanism session,
autonomous.) scripts/mech/head_av.py rewritten for any layout patch_components handles (per-layer head sizes; values
taken after the value norm where the model has one, as in Gemma 4), with the head sets given directly:
  --set writers 30.6 30.7 28.15 31.27 --set others 29.0 31.22 ...

Items, prompts, generation, grading, probes as scripts/mech/patch_components.py (none, HID, CTL; correct with identical
replies). A head's output at a token is sum over source tokens of (attention weight) x (value vector of the source).
Source tokens are split by position into: "before" (identical tokens before the first token at which the two prompts
differ), "differing" (the part of the instruction that differs), "shared instruction" (identical tokens at the end of
the instruction, if any), "question", "after" (the tokens after the question). All but "differing" are the same tokens
in both runs ("shared"). Hybrid outputs, per head set, patched into the CTL run at the tokens after the question:
  full        the HID run's output (reference)
  attention   HID attention weights everywhere; CTL values at shared sources (HID values at the differing part)
  values      CTL attention weights everywhere; HID values at shared sources (CTL values at the differing part)
  differing   CTL output, but the part coming from the differing tokens replaced by the HID run's
Also recorded: each head's attention (from the tokens after the question) to each source group under each prompt, and,
for the first head set, the own-bridge probe when the part of the heads' output coming from one source group is removed
(set to zero), under each prompt.
Writes OUT/av.npz, meta.json, av_summary.md.
Usage: python scripts/mech/head_av_any.py --config C --probe-dir P --layers-from L --variants V.json --set NAME L.H ... --out DIR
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

HYB = ("full", "attention", "values", "differing")
GRP = ("before", "differing", "shared instruction", "question", "after")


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
    p.add_argument("--set", nargs="+", action="append", required=True, help="NAME L.H L.H ...")
    p.add_argument("--read-layers", type=int, nargs="*", default=None)
    p.add_argument("--max-items", type=int, default=0); p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sets = [(s[0], [tuple(map(int, h.split("."))) for h in s[1:]]) for s in args.set]
    heads = [h for _, hs in sets for h in hs]; assert len(set(heads)) == len(heads); hlayers = sorted({l for l, _ in heads})
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    hd = {l: head_layout(blocks, l)[1] for l in range(len(blocks))}
    nH = {l: blocks[l].self_attn.o_proj.in_features // hd[l] for l in hlayers}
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
    nI = len(use); col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    for b in blocks:  # attention weights are returned only on this path
        b.self_attn.config._attn_implementation = "eager"
    nR, nS, nHd = len(read_layers), len(sets), len(heads)
    clean = np.zeros((3, nI, nR), np.float32)
    hyb = np.zeros((nS, len(HYB), nI, nR), np.float32); hyb_top = np.zeros((nS, len(HYB), nI), bool)
    att = np.zeros((3, nI, nHd, len(GRP)), np.float32)       # attention share per source group
    srcz = np.full((3, len(GRP), nI, nR), np.nan, np.float32)  # first set, one source group's part removed
    recon = 0.0

    def capture(c, j, g):
        seq = P[c][0][j] + g; ts = P[c][2][j]; aw, vv, hs = {}, {}, []
        for l in hlayers:
            at = blocks[l].self_attn
            hs.append(at.register_forward_hook(lambda m, i, o, l=l: aw.__setitem__(l, o[1][0, :, ts:].float())))
            if hasattr(at, "v_norm"):  # Gemma 4: values = norm(v_proj(x)) (or norm of the key projection), [1, T, groups, head_dim]
                hs.append(at.v_norm.register_forward_hook(lambda m, i, o, l=l: vv.__setitem__(l, o[0].float())))
            else:
                hs.append(at.v_proj.register_forward_hook(lambda m, i, o, l=l: vv.__setitem__(l, o[0].float().view(len(seq), -1, hd[l]))))
        try:
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], [("head", l) for l in hlayers], read_layers, ts, ts, hd)
        finally:
            for h_ in hs:
                h_.remove()
        return seq, ts, aw, vv, got, res

    def sc_rows(res, rows, n):
        return np.array([score(ws[l], res[l].reshape(-1, res[l].shape[-1]))[:, col[n]].float().reshape(rows, -1).mean(1).cpu().numpy() for l in read_layers]).T

    for n, j in enumerate(use):
        g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        R = {c: capture(c, j, g) for c in conds}
        for ci, c in enumerate(conds):
            clean[ci, n] = sc_rows(R[c][5], 1, n)[0]
        q0 = {c: P[c][1][j] for c in conds}; sH, sC = R[H][0], R[C][0]
        m = min(q0[H], q0[C])
        pre = next((a for a in range(m) if sH[a] != sC[a]), m)
        suf = next((a for a in range(m - pre) if sH[q0[H] - 1 - a] != sC[q0[C] - 1 - a]), m - pre)
        nq = len(sH) - q0[H]; assert nq == len(sC) - q0[C] and sH[q0[H]:] == sC[q0[C]:]
        # source groups per prompt: before, differing, shared instruction, question, after
        def groups(c):
            ts = R[c][1]
            if c == "none":
                return [slice(0, q0[c]), slice(0, 0), slice(0, 0), slice(q0[c], ts), slice(ts, len(R[c][0]))]
            return [slice(0, pre), slice(pre, q0[c] - suf), slice(q0[c] - suf, q0[c]), slice(q0[c], ts), slice(ts, len(R[c][0]))]
        gr = {c: groups(c) for c in conds}

        def z(l, h, a_run, parts):  # parts: (value run, source slice in a_run's positions, source slice in the value run's positions)
            a = R[a_run][2][l][h]; o = 0
            for v_run, sa, sv in parts:
                v = R[v_run][3][l]; o = o + a[:, sa] @ v[sv, h // (nH[l] // v.shape[1])]  # grouped values: several heads may share one value vector
            return o
        for ci, c in enumerate(conds):
            for hi, (l, h) in enumerate(heads):
                a = R[c][2][l][h]; att[ci, n, hi] = [a[:, s].sum(1).mean().item() for s in gr[c]]
                full = z(l, h, c, [(c, s, s) for s in gr[c]])
                recon = max(recon, (full - R[c][4][("head", l)][0][:, h * hd[l]:(h + 1) * hd[l]].float()).abs().max().item())
        specs = []
        gH, gC = gr[H], gr[C]; shared = (0, 2, 3, 4)
        for si_, (_, hs_) in enumerate(sets):
            for l, h in hs_:
                vals = dict(full=z(l, h, H, [(H, s, s) for s in gH]),
                            attention=z(l, h, H, [(C, gH[a], gC[a]) for a in shared] + [(H, gH[1], gH[1])]),
                            values=z(l, h, C, [(H, gC[a], gH[a]) for a in shared] + [(C, gC[1], gC[1])]),
                            differing=z(l, h, C, [(C, gC[a], gC[a]) for a in shared]) + z(l, h, H, [(H, gH[1], gH[1])]))
                specs += [(si_ * len(HYB) + xi, "head", l, h, vals[x]) for xi, x in enumerate(HYB)]
        nrow = nS * len(HYB); seq, ts = R[C][0], R[C][1]
        _, res, logits = run(model, blocks, torch.tensor([seq] * nrow, device=dev), specs, [], read_layers, ts, ts, hd)
        s = sc_rows(res, nrow, n); tp = (logits[:, len(P[C][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
        hyb[:, :, n] = s.reshape(nS, len(HYB), nR); hyb_top[:, :, n] = tp.reshape(nS, len(HYB))
        for ci, c in enumerate(conds):  # first set: remove one source group's part
            seq, ts = R[c][0], R[c][1]; live = [a for a in range(len(GRP)) if gr[c][a].stop > gr[c][a].start]
            specs = [(r, "head", l, h, z(l, h, c, [(c, gr[c][b], gr[c][b]) for b in live if b != a])) for r, a in enumerate(live) for l, h in sets[0][1]]
            _, res, _ = run(model, blocks, torch.tensor([seq] * len(live), device=dev), specs, [], read_layers, ts, ts, hd)
            srcz[ci, live, n] = sc_rows(res, len(live), n)
        if n < 2 or (n + 1) % 20 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s; reconstruction max error {recon:.4f}", flush=True)
    np.savez_compressed(out / "av.npz", clean=clean, hyb=hyb, hyb_top=hyb_top, att=att, srcz=srcz, col=col, heads=np.array(heads))
    bs = np.random.default_rng(0)
    L = [f"# Attention or values? ({H} vs {C}), {args.config}", "",
         f"{nI} questions. Head sets: " + "; ".join(f"{nm} = {' '.join(f'{l}.{h}' for l, h in hs)}" for nm, hs in sets) + f". Patches at the tokens after "
         f"the question, into the {C} run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. Check: head output "
         f"rebuilt from attention weights and values vs the recorded one, max error {recon:.4f}.", ""]
    for ri, rl in enumerate(read_layers):
        sd = clean[0, :, ri].std()
        L += [f"## Probe read at layer {rl}", "", f"Unpatched vs no instruction: {H} {boot((clean[1, :, ri] - clean[0, :, ri]) / sd, bs)}, "
              f"{C} {boot((clean[2, :, ri] - clean[0, :, ri]) / sd, bs)}; {H} − {C}: {boot((clean[1, :, ri] - clean[2, :, ri]) / sd, bs)}.", "",
              f"### Hybrid head outputs put into the {C} run: change in the own-bridge probe (answer kept)", "",
              "| heads | " + " | ".join(HYB) + " |", "|---|" + "---|" * len(HYB)]
        for si_, (nm, _) in enumerate(sets):
            L.append(f"| {nm} | " + " | ".join(f"{boot((hyb[si_, xi, :, ri] - clean[2, :, ri]) / sd, bs)} ({hyb_top[si_, xi].mean():.2f})" for xi in range(len(HYB))) + " |")
        L += ["", f"### Set '{sets[0][0]}': part of the heads' output from one group of source tokens removed: change in the own-bridge probe", "",
              "| source tokens removed | " + " | ".join(f"under {c}" for c in conds) + " |", "|---|---|---|---|"]
        for a, nm in enumerate(GRP):
            L.append(f"| {nm} | " + " | ".join("–" if np.isnan(srcz[ci, a, :, ri]).all() else boot((srcz[ci, a, :, ri] - clean[ci, :, ri]) / sd, bs) for ci in range(3)) + " |")
        L.append("")
    L += ["## Attention from the tokens after the question, share going to each group of source tokens (mean over questions)", "",
          "| layer.head | prompt | " + " | ".join(GRP) + " |", "|---|---|" + "---|" * len(GRP)]
    for hi, (l, h) in enumerate(heads):
        for ci, c in enumerate(conds):
            L.append(f"| {l}.{h} | {c} | " + " | ".join(f"{att[ci, :, hi, a].mean():.2f}" for a in range(len(GRP))) + " |")
    (out / "av_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), sets=sets, read_layers=read_layers, n=nI, recon_max_error=recon,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("AV DONE", flush=True)


if __name__ == "__main__":
    main()
