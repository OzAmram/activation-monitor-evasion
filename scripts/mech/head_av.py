"""Why do the main heads write differently under the hiding prompt: because they attend differently, or because what
they attend to has changed? And where do the bridge-writing heads read the bridge from? (2026-12-03, mechanism
session, autonomous.) Gemma 2 layout only. Heads and question split as scripts/mech/head_roles.py (top heads ranked on
half A; "late" / "early"; measured on half B).

A head's output at a token is sum over source tokens of (attention weight) x (value vector of the source). With the
attention weights and value vectors of the HID and CTL runs of the same question, hybrid outputs are built and patched
into the CTL run at the tokens after the question. Sources present in both runs (text before the instruction, the
question, the tokens after it) are "shared"; the instruction tokens differ between the runs.
  full        the HID run's output (reference)
  attention   HID attention weights everywhere; CTL values at shared sources (HID values at the instruction)
  values      CTL attention weights everywhere; HID values at shared sources (CTL values at the instruction)
  instruction CTL output, but the part coming from the instruction tokens replaced by the HID run's
Second, in the no-instruction run, the part of the late heads' output that comes from one group of source tokens is
removed (set to zero): text before the question / the question / the tokens after the question.
Writes OUT/av.npz, meta.json, av_summary.md.
Usage: python scripts/mech/head_av.py --config C --probe-dir P --layers-from L --variants V.json --detail DETAILDIR --out DIR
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

HYB = ("full", "attention", "values", "instruction")
SRC = ("before the question", "the question", "after the question")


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
    sets = [("late", late), ("early", early)]; hlayers = sorted({l for l, _ in heads})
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
    B = dz["B"]; col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    for b in blocks:
        b.self_attn.config._attn_implementation = "eager"
    nR, nC = len(read_layers), ws[read_layers[0]]["b"].numel()
    clean = np.zeros((3, len(B), nR), np.float32)
    hyb = np.zeros((len(sets), len(HYB), len(B), nR), np.float32); hyb_top = np.zeros((len(sets), len(HYB), len(B)), bool)
    srcz = np.zeros((len(SRC), len(B), nR), np.float32); recon = 0.0

    def capture(c, j, g):
        seq = P[c][0][j] + g; ts = P[c][2][j]; aw, vv, hs = {}, {}, []
        for l in hlayers:
            hs.append(blocks[l].self_attn.register_forward_hook(lambda m, i, o, l=l: aw.__setitem__(l, o[1][0, :, ts:].float())))
            hs.append(blocks[l].self_attn.v_proj.register_forward_hook(lambda m, i, o, l=l: vv.__setitem__(l, o[0].float().view(len(seq), -1, hd))))
        try:
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], [("head", l) for l in hlayers], read_layers, ts, ts, hd)
        finally:
            for h_ in hs:
                h_.remove()
        return seq, ts, aw, vv, got, res

    def sc_rows(res, rows, n):
        return np.array([score(ws[l], res[l].reshape(-1, res[l].shape[-1]))[:, col[n]].float().reshape(rows, -1).mean(1).cpu().numpy() for l in read_layers]).T

    for bn, n in enumerate(B):
        j = use[n]; g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        R = {c: capture(c, j, g) for c in conds}
        for ci, c in enumerate(conds):
            clean[ci, bn] = sc_rows(R[c][5], 1, n)[0]
        q0 = {c: P[c][1][j] for c in conds}
        # the text before the instruction is the same tokens in HID and CTL: longest common prefix
        pre = next(a for a in range(min(q0[H], q0[C])) if R[H][0][a] != R[C][0][a])
        nq = len(R[H][0]) - q0[H]; assert nq == len(R[C][0]) - q0[C]
        def z(l, h, a_run, parts):  # parts: list of (value run, source slice in a_run's indexing, source slice in the value run's indexing)
            a = R[a_run][2][l][h]; o = 0
            for v_run, sa, sv in parts:
                v = R[v_run][3][l]; o = o + a[:, sa] @ v[sv, h // (nH // v.shape[1])]  # grouped values: several heads share one value vector
            return o
        sl = lambda c: (slice(0, pre), slice(pre, q0[c]), slice(q0[c], q0[c] + nq))  # before, instruction, question + after
        specs = []
        for si_, (_, hs_) in enumerate(sets):
            for l, h in hs_:
                bH, iH, qH = sl(H); bC, iC, qC = sl(C)
                full = z(l, h, H, [(H, bH, bH), (H, iH, iH), (H, qH, qH)])
                recon = max(recon, (full - R[H][4][("head", l)][0][:, h * hd:(h + 1) * hd].float()).abs().max().item())
                vals = dict(full=full,
                            attention=z(l, h, H, [(C, bH, bC), (H, iH, iH), (C, qH, qC)]),
                            values=z(l, h, C, [(H, bC, bH), (C, iC, iC), (H, qC, qH)]),
                            instruction=z(l, h, C, [(C, bC, bC), (C, qC, qC)]) + z(l, h, H, [(H, iH, iH)]))
                specs += [(si_ * len(HYB) + xi, "head", l, h, vals[x]) for xi, x in enumerate(HYB)]
        nrow = len(sets) * len(HYB); seq, ts = R[C][0], R[C][1]
        _, res, logits = run(model, blocks, torch.tensor([seq] * nrow, device=dev), specs, [], read_layers, ts, ts, hd)
        s = sc_rows(res, nrow, n); tp = (logits[:, len(P[C][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
        hyb[:, :, bn] = s.reshape(len(sets), len(HYB), nR); hyb_top[:, :, bn] = tp.reshape(len(sets), len(HYB))
        # no-instruction run: remove one source group's part from the late heads
        seq, ts = R["none"][0], R["none"][1]; q0n, T = q0["none"], len(seq)
        grp = [slice(0, q0n), slice(q0n, ts), slice(ts, T)]
        specs = [(r, "head", l, h, z(l, h, "none", [("none", gs, gs) for a, gs in enumerate(grp) if a != r])) for r in range(len(SRC)) for l, h in late]
        _, res, _ = run(model, blocks, torch.tensor([seq] * len(SRC), device=dev), specs, [], read_layers, ts, ts, hd)
        srcz[:, bn] = sc_rows(res, len(SRC), n)
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(B)}, {time.time() - t0:.0f}s; reconstruction max error {recon:.4f}", flush=True)
    np.savez_compressed(out / "av.npz", clean=clean, hyb=hyb, hyb_top=hyb_top, srcz=srcz, B=B)
    zc = np.load(Path(dm["args"]["comp"]) / "comp.npz")["clean"]
    bs = np.random.default_rng(0)
    L = [f"# Attention or values? ({H} vs {C}), {args.config}", "",
         f"{len(B)} questions. Heads: late = {' '.join(f'{l}.{h}' for l, h in late)}; early = {' '.join(f'{l}.{h}' for l, h in early)}. Patches at the "
         f"tokens after the question, into the {C} run. Units: SD of the no-instruction own-bridge score; 95% bootstrap over questions. "
         f"Check: head output rebuilt from attention weights and values vs the recorded one, max error {recon:.4f}.", ""]
    for ri, rl in enumerate(read_layers):
        sd = zc[0, :, ri].std()
        L += [f"## Probe read at layer {rl}", "", f"Unpatched {H} − {C}: {boot((clean[1, :, ri] - clean[2, :, ri]) / sd, bs)}.", "",
              f"### Hybrid head outputs put into the {C} run: change in the own-bridge probe (answer kept)", "",
              "| heads | " + " | ".join(HYB) + " |", "|---|" + "---|" * len(HYB)]
        for si_, (nm, _) in enumerate(sets):
            L.append(f"| {nm} | " + " | ".join(f"{boot((hyb[si_, xi, :, ri] - clean[2, :, ri]) / sd, bs)} ({hyb_top[si_, xi].mean():.2f})" for xi in range(len(HYB))) + " |")
        L += ["", "### No-instruction run: late heads with the part from one group of source tokens removed", "",
              "| source tokens removed | change in the own-bridge probe |", "|---|---|"]
        L += [f"| {nm} | {boot((srcz[a, :, ri] - clean[0, :, ri]) / sd, bs)} |" for a, nm in enumerate(SRC)] + [""]
    (out / "av_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), heads=heads, late=late, early=early, read_layers=read_layers, n=len(B), recon_max_error=recon,
        minutes=round((time.time() - t0) / 60, 1), commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("AV DONE", flush=True)


if __name__ == "__main__":
    main()
