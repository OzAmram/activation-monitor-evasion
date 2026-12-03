"""Do the early heads act through the late bridge-writing heads? (2026-12-03, mechanism session, autonomous.) Gemma 2
layout only; heads and question split as scripts/mech/head_roles.py; measured on half B; patches at the tokens after
the question; probes read at the read layers.
Per question:
  early      CTL run with the early heads' outputs taken from the HID run (total effect of the early heads)
  via late   clean CTL run in which only the late heads' outputs are replaced by the ones they produced in the "early"
             run (the part of the early heads' effect that passes through the late heads)
  late       CTL run with the late heads' own HID outputs (reference)
Also: the late heads' attention from the tokens after the question to the question tokens in the CTL, "early" and HID runs.
Writes OUT/med.npz, med_summary.md, meta.json.
Usage: python scripts/mech/head_mediation.py --config C --probe-dir P --layers-from L --variants V.json --detail DETAILDIR --out DIR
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
from head_roles import boot


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--detail"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--n-top", type=int, default=10); p.add_argument("--late-from", type=int, default=25)
    p.add_argument("--gen-batch-size", type=int, default=32)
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
    capk = [("head", l) for l in sorted({l for l, _ in heads})]; late_layers = sorted({l for l, _ in late})
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    idx = list(range(len(it)))
    P, G, OK = {}, {}, {}
    for c in conds:
        P[c] = build(sc, instr[c], idx)
        G[c] = [g for g, _ in si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)]
        ok = []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"]))
        OK[c] = np.array(ok)
    use = np.flatnonzero(np.all([OK[c] for c in conds], 0) & np.array([all(G[c][j] == G["none"][j] for c in conds) for j in range(len(idx))]))
    B = dz["B"]; col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    for b in blocks:
        b.self_attn.config._attn_implementation = "eager"
    nR = len(read_layers); KIN = ("early", "via late", "late")
    clean = np.zeros((3, len(B), nR), np.float32); pat = np.zeros((len(KIN), len(B), nR), np.float32)
    attq = np.zeros((3, len(B), len(late)), np.float32)  # CTL, early-patched, HID

    def go(c, j, specs, cap):
        seq = P[c][0][j] + G["none"][j]; ts = P[c][2][j]; q0 = P[c][1][j]; aw, hs = {}, []
        for l in late_layers:
            hs.append(blocks[l].self_attn.register_forward_hook(lambda m, i, o, l=l: aw.__setitem__(l, o[1][0, :, ts:, q0:ts].float().sum(-1).mean(-1))))
        try:
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), specs, cap, read_layers, ts, ts, hd)
        finally:
            for h_ in hs:
                h_.remove()
        s = np.array([score(ws[l], res[l][0])[:, col_n].float().mean().item() for l in read_layers])
        return {k: v[0] for k, v in got.items()}, s, np.array([aw[l][h].item() for l, h in late])

    for bn, n in enumerate(B):
        j = use[n]; col_n = col[n]
        _, clean[0, bn], _ = go("none", j, [], [])
        zH, clean[1, bn], attq[2, bn] = go(H, j, [], capk)
        _, clean[2, bn], attq[0, bn] = go(C, j, [], [])
        sl = lambda z, l, h: z[("head", l)][:, h * hd:(h + 1) * hd]
        zE, pat[0, bn], attq[1, bn] = go(C, j, [(0, "head", l, h, sl(zH, l, h)) for l, h in early], capk)
        _, pat[1, bn], _ = go(C, j, [(0, "head", l, h, sl(zE, l, h)) for l, h in late], [])
        _, pat[2, bn], _ = go(C, j, [(0, "head", l, h, sl(zH, l, h)) for l, h in late], [])
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(B)}, {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(out / "med.npz", clean=clean, pat=pat, attq=attq, B=B)
    zc = np.load(Path(dm["args"]["comp"]) / "comp.npz")["clean"]; bs = np.random.default_rng(0)
    L = [f"# Do the early heads act through the late heads? ({H} vs {C}), {args.config}", "",
         f"{len(B)} questions. late = {' '.join(f'{l}.{h}' for l, h in late)}; early = {' '.join(f'{l}.{h}' for l, h in early)}. Change in the own-bridge "
         f"probe from the unpatched {C} run, SD of the no-instruction score; 95% bootstrap over questions.", "",
         "| probe read at layer | unpatched " + H + " − " + C + " | " + " | ".join(KIN) + " |", "|---|---|" + "---|" * len(KIN)]
    for ri, rl in enumerate(read_layers):
        sd = zc[0, :, ri].std()
        L.append(f"| {rl} | {boot((clean[1, :, ri] - clean[2, :, ri]) / sd, bs)} | " + " | ".join(boot((pat[a, :, ri] - clean[2, :, ri]) / sd, bs) for a in range(len(KIN))) + " |")
    L += ["", "## Late heads' attention from the tokens after the question to the question tokens (share)", "",
          f"| layer.head | {C} run | {C} run with the early heads' {H} outputs | {H} run |", "|---|---|---|---|"]
    L += [f"| {l}.{h} | {attq[0, :, a].mean():.3f} | {attq[1, :, a].mean():.3f} | {attq[2, :, a].mean():.3f} |" for a, (l, h) in enumerate(late)]
    (out / "med_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), late=late, early=early, read_layers=read_layers, n=len(B), minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("MED DONE", flush=True)


if __name__ == "__main__":
    main()
