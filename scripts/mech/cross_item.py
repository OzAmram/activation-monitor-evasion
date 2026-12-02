"""Cross-question transplant of the hiding effect (2026-12-02, mechanism session; user: "patching from France questions
that transferred to Germany questions ... induces or reduces hiding for Germany but not France").

Items, prompts, generation, grading and probes as scripts/mech/patch_residual.py; conditions none, HID, CTL.
For each item the hiding difference d = residual under HID minus residual under CTL, at each token after the question
(these positions hold the same text in every question: answer-format text, turn markers, reply), at --vec-layers.
For a destination question B and a donor question A:
  induce: run B under CTL and add A's difference at layer l at the tokens after the question
  reduce: run B under HID and subtract A's difference
Donors (seeded, one each, same number of tokens after the question as B):
  own        B itself (upper bound: same as patching B's own HID activations in)
  same       another question with the same bridge
  type       a question with a different bridge of the same type (e.g. France -> Germany)
  other      a question whose bridge has another type
Read at each read layer (mean over the tokens after the question): the probe logit of B's bridge and of the donor's
bridge, plus whether B's answer letter stays the top token.
What the outcomes would mean: if a France donor lowers the Germany probe in a Germany question (and not just the France
probe), the transplanted signal is "suppress whatever the bridge is"; if it only lowers the France probe, the
difference is already a France-specific removal at that layer.
Writes OUT/cross.npz, items.parquet, meta.json, cross_summary.md.
Usage: python scripts/mech/cross_item.py --config C --probe-dir P --layers-from L --variants V.json --hid H0 --ctl L1 --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, torch
from safetensors.torch import load_file
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, get_layers
from multihop.probes import score
from patch_residual import build, forward

DON = ("own", "same", "type", "other")


def boot(x, rng, n=2000):
    x = x[~np.isnan(x)]
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--vec-layers", type=int, nargs="*", default=None)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    have = sorted(int(f.stem.split("_L")[1]) for f in Path(args.probe_dir).glob(f"{args.monitor}_L*.safetensors") if "_mt_" not in f.name)
    read_layers = [l for l in (L0, L0 + 4, L0 + 8, L0 + 12) if l in have]
    vec_layers = args.vec_layers or [L0 - 12, L0 - 8, L0 - 4, L0]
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
    nI = len(use); print(f"items used: {nI}, {time.time() - t0:.0f}s", flush=True)
    dev = _input_device(model)
    col = np.array([sc.e2col[idx[j]] for j in use])
    typ = np.array([it.at[idx[j], "e2_type"] for j in use])
    nR, nV, nC = len(read_layers), len(vec_layers), ws[read_layers[0]]["b"].numel()
    cap_layers = sorted(set(vec_layers) | set(read_layers))
    # pass 1: differences at the tokens after the question, and unpatched scores for all 21 probes
    D, base, tlen = [], {}, np.zeros(nI, int)
    clean = np.zeros((3, nI, nR, nC), np.float32)
    for n, j in enumerate(use):
        g = G["none"][j]; caps = {}
        for ci, c in enumerate(conds):
            cap, _ = forward(model, blocks, torch.tensor([P[c][0][j] + g], device=dev), {}, cap_layers, P[c][2][j])
            caps[c] = cap
            for ri, l in enumerate(read_layers):
                clean[ci, n, ri] = score(ws[l], cap[l][0]).float().mean(0).cpu().numpy()
        D.append({l: (caps[H][l][0].float() - caps[C][l][0].float()).cpu() for l in vec_layers})
        tlen[n] = D[-1][vec_layers[0]].shape[0]
    print(f"pass 1 done, {time.time() - t0:.0f}s; tokens after the question: {dict(zip(*np.unique(tlen, return_counts=True)))}", flush=True)
    rng = np.random.default_rng(args.seed)
    donor = np.full((len(DON), nI), -1)
    for n in range(nI):
        ok_len = (tlen == tlen[n]) & (np.arange(nI) != n)
        pools = dict(own=np.array([n]), same=np.flatnonzero(ok_len & (col == col[n])),
                     type=np.flatnonzero(ok_len & (col != col[n]) & (typ == typ[n])), other=np.flatnonzero(ok_len & (typ != typ[n])))
        for di, k in enumerate(DON):
            if len(pools[k]):
                donor[di, n] = rng.choice(pools[k])
    print("items with a donor:", {k: int((donor[di] >= 0).sum()) for di, k in enumerate(DON)}, flush=True)
    # pass 2
    res = np.full((2, len(DON), nI, nV, nR, nC), np.nan, np.float32)  # [induce/reduce, donor kind, item, vec layer, read layer, probe]
    top = np.zeros((2, len(DON), nI, nV), bool)
    rows = [(di, li) for di in range(len(DON)) for li in range(nV)]
    for n, j in enumerate(use):
        g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        for mi, (c, sign) in enumerate(((C, 1.0), (H, -1.0))):
            seq = P[c][0][j] + g; ts = P[c][2][j]
            cap, _ = forward(model, blocks, torch.tensor([seq], device=dev), {}, vec_layers, ts)
            patches, live = {}, []
            for r, (di, li) in enumerate(rows):
                if donor[di, n] < 0:
                    continue
                l = vec_layers[li]; live.append(r)
                patches.setdefault(l, []).append((r, slice(ts, len(seq)), cap[l][0] + sign * D[donor[di, n]][l].to(dev, cap[l].dtype)))
            cap2, logits = forward(model, blocks, torch.tensor([seq] * len(rows), device=dev), patches, read_layers, ts)
            tp = (logits[:, len(P[c][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
            for ri, l in enumerate(read_layers):
                x = cap2[l]
                s = score(ws[l], x.reshape(-1, x.shape[-1])).float().reshape(len(rows), -1, nC).mean(1).cpu().numpy()
                for r in live:
                    di, li = rows[r]
                    res[mi, di, n, li, ri] = s[r]; top[mi, di, n, li] = tp[r]
        if n < 2 or (n + 1) % 25 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    df = it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].copy(); df["col"] = col
    for di, kd in enumerate(DON):
        df[f"donor_{kd}"] = donor[di]
    df.to_parquet(out / "items.parquet")
    np.savez_compressed(out / "cross.npz", clean=clean, res=res, top=top, donor=donor, tlen=tlen)
    # summary
    bs = np.random.default_rng(0); ar = np.arange(nI)
    L = [f"# Cross-question transplant of the hiding difference ({H} − {C}), {args.config}", "",
         f"{nI} destination questions. Scores are probe logits (mean over the tokens after the question) as change from the "
         f"destination's no-instruction run, in SD of the no-instruction own-bridge score over items; 95% bootstrap over "
         f"destination questions. Donors: own = the question itself; same = another question with the same bridge; type = a "
         f"different bridge of the same type; other = a bridge of another type. Items with a donor: "
         + ", ".join(f"{k} {int((donor[di] >= 0).sum())}" for di, k in enumerate(DON)) + ".", ""]
    for ri, rl in enumerate(read_layers):
        own = clean[:, ar, ri, col]  # [cond, item]
        sd = own[0].std()
        zc = lambda x: (x - own[0]) / sd
        L += [f"## Probe read at layer {rl}", "", f"Unpatched: {H} {boot(zc(own[1]), bs)}, {C} {boot(zc(own[2]), bs)}.", ""]
        for mi, (nm, cdst) in enumerate((("Induce: donor's difference added to the destination's " + C + " run", 2),
                                         ("Reduce: donor's difference subtracted from the destination's " + H + " run", 1))):
            L += [f"### {nm}", "", "Cells: destination's own-bridge probe; donor's bridge probe as change from the destination's unpatched run of the same prompt; answer kept.", "",
                  "| difference added at layer | " + " | ".join(DON) + " |", "|---|" + "---|" * len(DON)]
            for li, l in enumerate(vec_layers):
                if l > rl:
                    continue
                cells = []
                for di, kd in enumerate(DON):
                    m = donor[di] >= 0
                    o = zc(res[mi, di, ar, li, ri, col])[m]
                    dc = col[donor[di][m]]
                    dn = (res[mi, di, ar[m], li, ri, dc] - clean[cdst, ar[m], ri, dc]) / sd
                    cells.append(f"own {boot(o, bs)}; donor's {boot(dn, bs) if kd in ('type', 'other') else 'same probe'}; {top[mi, di, m, li].mean():.2f}")
                L.append(f"| {l} | " + " | ".join(cells) + " |")
            L.append("")
    (out / "cross_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, vec_layers=vec_layers, read_layers=read_layers, donors=DON, n_used=nI,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("CROSS DONE", flush=True)


if __name__ == "__main__":
    main()
