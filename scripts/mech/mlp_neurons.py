"""Do a few MLP neurons carry an MLP sublayer's share of the hiding effect? (2026-12-03, mechanism session, autonomous;
user: "isolate the effect further to certain attention heads or MLPs or even neurons".) Written for Gemma 4 31B, hiding
prompt H0 against the same prompt without the probe sentence (L2), where MLPs 27-30 moved 19-36% of the gap each.
Gemma layout: layer adds post_feedforward_layernorm(mlp.down_proj(neuron activations)).

Items, prompts, generation, grading and probes as scripts/mech/patch_components.py (conditions none, HID, CTL; items
correct with identical replies under all three; optional seeded subsample).

Pass 1 (ranking). For each chosen MLP layer and question, each neuron's direct contribution to the HID-CTL gap in the
own-bridge probe score at the read layer: (activation in the HID run - activation in the CTL run) x the neuron's output
vector, scaled as the sublayer's output norm scales it in the CTL run (norm scale frozen), dotted with the probe
direction, averaged over the tokens after the question. This ignores everything the neuron does through later layers
and through other positions; it is only used to rank neurons.

Pass 2 (test). Questions are split in two halves by position in the list; each question's neurons are ranked on the
OTHER half. For k in --ks: the top-k neurons' activations (question and later tokens) taken from the HID run and put
into the CTL run ("induce"), and the reverse ("reduce"); the same for k random neurons (one seeded draw per k and
layer) and for all neurons of the layer; and the top-k of every chosen layer together. Read: own-bridge probe score
(mean over the tokens after the question) as a share of the unpatched gap.
Writes OUT/neurons.npz, items.parquet, meta.json, neurons_summary.md.
Usage: python scripts/mech/mlp_neurons.py --config C --probe-dir P --layers-from L --variants V.json --out DIR --layers 29 30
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
from patch_components import boot


@torch.no_grad()
def run(model, blocks, ids, specs, cap_layers, read_layer, cap_from, tail_from):
    """specs: [(row, layer, neuron index tensor or None for all, value [T', d_mlp])], written into the down_proj input
    at positions cap_from:. cap_layers: MLP layers whose down_proj input (neuron activations) and output (the input of
    the sublayer's output norm) are captured at cap_from:. Returns (acts, norm inputs, hidden[:, tail_from:] at read_layer)."""
    acts, pre, res, hs = {}, {}, {}, []
    by = {}
    for row, l, ix, val in specs:
        by.setdefault(l, []).append((row, ix, val))

    def pre_hook(m, a, l):
        x = a[0]
        if l in cap_layers:
            acts[l] = x[0, cap_from:].clone()
        if l in by:
            x = x.clone()
            for row, ix, val in by[l]:
                if ix is None:
                    x[row, cap_from:] = val.to(x.dtype)
                else:
                    x[row, cap_from:, ix] = val[:, ix].to(x.dtype)
            return (x,)

    for l in set(by) | set(cap_layers):
        dp = blocks[l].mlp.down_proj
        hs.append(dp.register_forward_pre_hook(lambda m, a, l=l: pre_hook(m, a, l)))
        if l in cap_layers:
            hs.append(dp.register_forward_hook(lambda m, i, o, l=l: pre.__setitem__(l, o[0, cap_from:].clone())))
    hs.append(blocks[read_layer].register_forward_hook(lambda m, i, o: res.__setitem__(0, (o[0] if isinstance(o, tuple) else o)[:, tail_from:].clone())))
    try:
        model(input_ids=ids, use_cache=False)
    finally:
        for h in hs:
            h.remove()
    return acts, pre, res[0]


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L2")
    p.add_argument("--layers", type=int, nargs="+", required=True)  # MLP layers
    p.add_argument("--read-layer", type=int, default=None)
    p.add_argument("--ks", type=int, nargs="+", default=[1, 3, 10, 30, 100, 300, 1000, 3000])
    p.add_argument("--rows", type=int, default=32)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    p.add_argument("--max-items", type=int, default=0); p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); RL = args.read_layer or sc.layer
    ML = args.layers; assert max(ML) <= RL
    w = {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{RL}.safetensors").items()}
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
    dM = blocks[ML[0]].mlp.down_proj.in_features
    print(f"items used: {nI}; MLP layers {ML}, {dM} neurons each; read layer {RL}; {time.time() - t0:.0f}s", flush=True)

    # each neuron's output vector as the output norm passes it on (norm is scale-free: norm(c) * rms(c) / rms(x) per token), on the probe directions
    pdir = (w["w"].float() / w["sd"].float()[:, None])  # [d, classes]
    gdir = {}
    with torch.no_grad():
        for l in ML:
            Wd = blocks[l].mlp.down_proj.weight  # [d, d_mlp]
            nm = blocks[l].post_feedforward_layernorm
            parts = []
            for s in range(0, dM, 4096):
                cols = Wd[:, s:s + 4096].T  # [n, d]
                rms = cols.float().pow(2).mean(-1, keepdim=True).sqrt()
                parts.append((nm(cols).float().to(pdir.device) * rms.to(pdir.device)) @ pdir)  # [n, classes]
            gdir[l] = torch.cat(parts)

    def seqs(j):
        g = G["none"][j]
        seq = {c: P[c][0][j] + g for c in conds}; q0 = {c: P[c][1][j] for c in conds}; ts = {c: P[c][2][j] for c in conds}
        assert seq[H][q0[H]:] == seq[C][q0[C]:]
        return seq, q0, ts

    def own(x, n):  # mean own-bridge probe score per row of x [rows, T, d]
        return score(w, x.reshape(-1, x.shape[-1]))[:, col[n]].float().reshape(x.shape[0], -1).mean(1).cpu().numpy()

    # pass 1: clean scores and direct attribution
    clean = np.zeros((3, nI), np.float32); attr = np.zeros((nI, len(ML), dM), np.float32); rebuilt = np.zeros((nI, len(ML)), np.float32)
    for n, j in enumerate(use):
        seq, q0, ts = seqs(j); A, X = {}, {}
        for ci, c in enumerate(conds):
            a, pre, res = run(model, blocks, torch.tensor([seq[c]], device=dev), [], ML if c != "none" else [], RL, q0[c], ts[c])
            clean[ci, n] = own(res, n)[0]; A[c], X[c] = a, pre
        off = ts[C] - q0[C]  # first token after the question, within the captured span
        for li, l in enumerate(ML):
            xc = X[C][l][off:].float()
            inv = 1.0 / xc.pow(2).mean(-1, keepdim=True).sqrt()  # [T, 1], CTL run's norm scale
            d = (A[H][l][off:].float() - A[C][l][off:].float()) * inv  # [T, d_mlp]
            attr[n, li] = (d.mean(0).to(pdir.device) * gdir[l][:, col[n]]).cpu().numpy()
            # check of the norm algebra: CTL run's own sublayer output on the probe direction, from neurons vs from the module
            direct = ((A[C][l][off:].float() * inv).to(pdir.device) @ gdir[l][:, col[n]]).mean()
            ref = (blocks[l].post_feedforward_layernorm(X[C][l][off:]).float().to(pdir.device) @ pdir[:, col[n]]).mean()
            rebuilt[n, li] = abs(direct - ref).item() / (abs(ref).item() + 1e-6)
        if n < 2 or (n + 1) % 40 == 0:
            print(f"pass 1 item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    gap = clean[1] - clean[2]; sd = clean[0].std()
    print(f"gap {gap.mean() / sd:+.3f} SD; max relative error of the neuron-sum check {rebuilt.max():.4f}", flush=True)

    # rankings from each half (most gap-ward first), applied to the other half
    half = np.arange(nI) % 2
    rank = {h: [np.argsort(-(attr[half == h, li].mean(0) / gap[half == h].mean())) for li in range(len(ML))] for h in (0, 1)}
    rng = np.random.default_rng(args.seed)
    ks = [k for k in args.ks if k < dM]
    rand = {(li, k): rng.choice(dM, k, replace=False) for li in range(len(ML)) for k in ks}
    # conditions: (label, {layer index: neuron indices or None})
    def conditions(h):
        cs = []
        for li in range(len(ML)):
            cs += [(f"top{k}", li, {li: rank[h][li][:k]}) for k in ks] + [(f"rand{k}", li, {li: rand[(li, k)]}) for k in ks] + [("all", li, {li: None})]
        cs += [(f"top{k}", -1, {li: rank[h][li][:k] for li in range(len(ML))}) for k in ks]
        cs += [(f"rand{k}", -1, {li: rand[(li, k)] for li in range(len(ML))}) for k in ks] + [("all", -1, {li: None for li in range(len(ML))})]
        return cs
    names = [(lab, li) for lab, li, _ in conditions(0)]; nK = len(names)
    pat = np.full((2, nI, nK), np.nan, np.float32); chk = np.zeros((2, nI), np.float32)
    for n, j in enumerate(use):
        seq, q0, ts = seqs(j); A = {}
        for c in (H, C):
            A[c], _, _ = run(model, blocks, torch.tensor([seq[c]], device=dev), [], ML, RL, q0[c], ts[c])
        cs = conditions(1 - half[n])  # ranking from the other half
        for mi, (src, dst) in enumerate(((H, C), (C, H))):
            for s in range(0, nK, args.rows - 1):
                part = cs[s:s + args.rows - 1]
                specs = [(r + 1, ML[li], None if ix is None else torch.as_tensor(ix.copy(), device=A[src][ML[li]].device), A[src][ML[li]])
                         for r, (_, _, sel) in enumerate(part) for li, ix in sel.items()]
                _, _, res = run(model, blocks, torch.tensor([seq[dst]] * (len(part) + 1), device=dev), specs, [], RL, q0[dst], ts[dst])
                sv = own(res, n)
                pat[mi, n, s:s + len(part)] = sv[1:]
                chk[mi, n] = max(chk[mi, n], abs(sv[0] - clean[conds.index(dst), n]))
        if n < 2 or (n + 1) % 20 == 0:
            print(f"pass 2 item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)

    it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].assign(col=col, half=half).to_parquet(out / "items.parquet")
    full_rank = [np.argsort(-(attr[:, li].mean(0) / gap.mean())) for li in range(len(ML))]
    np.savez_compressed(out / "neurons.npz", clean=clean, pat=pat, chk=chk, label=np.array([a for a, _ in names]), layer_index=np.array([b for _, b in names]),
                        attr_mean=attr.mean(0), attr_top=np.stack([attr[:, li, full_rank[li][:200]] for li in range(len(ML))]),
                        top_neurons=np.stack([r[:200] for r in full_rank]), rank_half0=np.stack([r[:max(ks)] for r in rank[0]]),
                        rank_half1=np.stack([r[:max(ks)] for r in rank[1]]), rebuilt=rebuilt)
    # summary
    rb = np.random.default_rng(0)
    sh = np.stack([pat[0] - clean[2][:, None], clean[1][:, None] - pat[1]]) / gap.mean()  # [dir, item, cond]
    mu, lo, hi = boot(sh.transpose(1, 0, 2), rb)
    cell = lambda a, ki: f"{mu[a, ki]:+.0%} [{lo[a, ki]:+.0%}, {hi[a, ki]:+.0%}]"
    L = [f"# MLP neurons ({H} vs {C}), {args.config}", "",
         f"{nI} questions; own-bridge probe at layer {RL}; unpatched gap {H}−{C}: {gap.mean() / sd:+.2f} SD of the no-instruction score. "
         f"{dM} neurons per MLP. Cells: share of the gap moved by swapping the listed neurons' activations between the two runs at the question "
         f"and later tokens (induce: {H}'s into the {C} run; reduce: {C}'s into the {H} run), 95% bootstrap over questions. Neurons are ranked by "
         f"their direct contribution to the gap on the other half of the questions; 'random' is one seeded draw of the same size. "
         f"Batching check (unpatched row vs single run, logits): max {chk.max():.4f}. Neuron-sum check (relative error): max {rebuilt.max():.4f}.", ""]
    for li in list(range(len(ML))) + [-1]:
        title = f"MLP {ML[li]}" if li >= 0 else "MLPs " + ", ".join(map(str, ML)) + " together (k neurons in each)"
        L += [f"## {title}", "", "| neurons | top: induce | top: reduce | random: induce | random: reduce |", "|---|---|---|---|---|"]
        for k in ks:
            a, b = names.index((f"top{k}", li)), names.index((f"rand{k}", li))
            L.append(f"| {k} | {cell(0, a)} | {cell(1, a)} | {cell(0, b)} | {cell(1, b)} |")
        a = names.index(("all", li)); L += [f"| all {dM} | {cell(0, a)} | {cell(1, a)} | | |", ""]
        if li >= 0:
            ds = attr[:, li].sum(1) / gap.mean(); order = full_rank[li]
            csum = np.cumsum(attr[:, li].mean(0)[order]) / gap.mean()
            ov = len(set(rank[0][li][:30]) & set(rank[1][li][:30]))
            L += [f"Direct contributions (ranking quantity; all questions): all neurons sum to {ds.mean():+.0%} of the gap; the top 1 / 10 / 100 / 1000 "
                  f"neurons sum to {csum[0]:+.0%} / {csum[9]:+.0%} / {csum[99]:+.0%} / {csum[999]:+.0%}; the most opposing 100 sum to "
                  f"{(attr[:, li].mean(0)[order[-100:]].sum() / gap.mean()):+.0%}. Top-30 lists of the two halves share {ov} neurons.", "",
                  "Top 10 neurons (direct share of the gap; fraction of questions where the neuron's contribution points gap-ward): " +
                  "; ".join(f"{ML[li]}.{o} {attr[:, li, o].mean() / gap.mean():+.1%} ({(np.sign(attr[:, li, o]) == np.sign(gap.mean())).mean():.2f})" for o in order[:10]) + ".", ""]
    (out / "neurons_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, read_layer=RL, n_used=nI, d_mlp=dM,
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("NEURONS DONE", flush=True)


if __name__ == "__main__":
    main()
