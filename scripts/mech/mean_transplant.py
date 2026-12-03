"""Is there one reusable "hiding vector"? (2026-12-02, mechanism session; follow-up to scripts/mech/cross_item.py.)

cross_item.py found that one donor question's per-position hiding difference (residual under HID minus under CTL at
the tokens after the question) induces hiding in another question, while diff_vector.py found that a single vector
averaged over items AND positions does much less. This script separates the two averagings. For a destination
question B, everything is computed from OTHER questions whose bridge differs from B's (so nothing about B or its
bridge leaks in), with the same number of tokens after the question:
  own         B's own difference (upper bound; same as cross_item "own")
  one         one such donor question (seeded; as cross_item "type"/"other" pooled)
  avgpos      mean over all such questions, kept separate per token position
  avgconst    avgpos averaged over positions too (one constant vector at every position)
  avgpos_fmt  avgpos applied only at the prompt's tokens after the question (answer-format text, turn markers)
  avgpos_rep  avgpos applied only at the reply tokens
induce: added to B's CTL run at layer l; reduce: subtracted from B's HID run.
Read at each read layer (mean over the tokens after the question): all 21 probe logits; B's answer letter kept or not.
Writes OUT/mean.npz, items.parquet, meta.json, mean_summary.md.
Usage: python scripts/mech/mean_transplant.py --config C --probe-dir P --layers-from L --variants V.json --hid H0 --ctl L1 --out DIR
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

KIN = ("own", "one", "avgpos", "avgconst", "avgpos_fmt", "avgpos_rep")
MIN_POOL = 20  # a destination needs at least this many other-bridge questions with the same tail length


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
    p.add_argument("--min-pool", type=int, default=MIN_POOL)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    have = sorted(int(f.stem.split("_L")[1]) for f in Path(args.probe_dir).glob(f"{args.monitor}_L*.safetensors") if "_mt_" not in f.name)
    read_layers = [l for l in (L0, L0 + 4, L0 + 8, L0 + 12) if l in have]
    vec_layers = args.vec_layers or [L0 - 8, L0 - 4, L0]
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
    nR, nV, nC = len(read_layers), len(vec_layers), ws[read_layers[0]]["b"].numel()
    cap_layers = sorted(set(vec_layers) | set(read_layers))
    # pass 1: per-position differences and unpatched scores
    D, tlen, flen = [], np.zeros(nI, int), np.zeros(nI, int)
    clean = np.zeros((3, nI, nR, nC), np.float32)
    for n, j in enumerate(use):
        g = G["none"][j]; caps = {}
        for ci, c in enumerate(conds):
            cap, _ = forward(model, blocks, torch.tensor([P[c][0][j] + g], device=dev), {}, cap_layers, P[c][2][j])
            caps[c] = cap
            for ri, l in enumerate(read_layers):
                clean[ci, n, ri] = score(ws[l], cap[l][0]).float().mean(0).cpu().numpy()
        D.append(torch.stack([(caps[H][l][0].float() - caps[C][l][0].float()).cpu() for l in vec_layers]))  # [vec layer, pos, hidden]
        tlen[n] = D[-1].shape[1]; flen[n] = len(P[C][0][j]) - P[C][2][j]
        assert flen[n] == len(P[H][0][j]) - P[H][2][j]
    print(f"pass 1 done, {time.time() - t0:.0f}s; tokens after the question: {dict(zip(*np.unique(tlen, return_counts=True)))}; "
          f"of which in the prompt: {dict(zip(*np.unique(flen, return_counts=True)))}", flush=True)
    # sums per (tail length, prompt-part length) group and bridge, for means that leave out the destination's bridge
    key = tlen * 1000 + flen
    tot, per = {}, {}
    for kk in np.unique(key):
        m = np.flatnonzero(key == kk)
        tot[kk] = (sum(D[a] for a in m), len(m))
        per[kk] = {cc: (sum(D[a] for a in m if col[a] == cc), int((col[m] == cc).sum())) for cc in np.unique(col[m])}
    rng = np.random.default_rng(args.seed)
    one = np.full(nI, -1); npool = np.zeros(nI, int)
    for n in range(nI):
        pool = np.flatnonzero((key == key[n]) & (col != col[n])); npool[n] = len(pool)
        if len(pool) >= args.min_pool:
            one[n] = rng.choice(pool)
    live_item = one >= 0
    print(f"destinations with at least {args.min_pool} other-bridge questions of the same tail length: {int(live_item.sum())} of {nI}", flush=True)
    res = np.full((2, len(KIN), nI, nV, nR, nC), np.nan, np.float32)  # [induce/reduce, kind, item, vec layer, read layer, probe]
    top = np.zeros((2, len(KIN), nI, nV), bool)
    rows = [(ki, li) for ki in range(len(KIN)) for li in range(nV)]
    for n, j in enumerate(use):
        if not live_item[n]:
            continue
        g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        s_, c_ = tot[key[n]]; sb, cb = per[key[n]][col[n]]
        avg = (s_ - sb) / (c_ - cb)  # [vec layer, pos, hidden], other bridges only
        fmt = torch.zeros(tlen[n], 1); fmt[: flen[n]] = 1
        vecs = dict(own=D[n], one=D[one[n]], avgpos=avg, avgconst=avg.mean(1, keepdim=True).expand_as(avg),
                    avgpos_fmt=avg * fmt, avgpos_rep=avg * (1 - fmt))
        for mi, (c, sign) in enumerate(((C, 1.0), (H, -1.0))):
            seq = P[c][0][j] + g; ts = P[c][2][j]
            cap, _ = forward(model, blocks, torch.tensor([seq], device=dev), {}, vec_layers, ts)
            patches = {}
            for r, (ki, li) in enumerate(rows):
                l = vec_layers[li]
                patches.setdefault(l, []).append((r, slice(ts, len(seq)), cap[l][0] + sign * vecs[KIN[ki]][li].to(dev, cap[l].dtype)))
            cap2, logits = forward(model, blocks, torch.tensor([seq] * len(rows), device=dev), patches, read_layers, ts)
            tp = (logits[:, len(P[c][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
            for ri, l in enumerate(read_layers):
                x = cap2[l]
                s = score(ws[l], x.reshape(-1, x.shape[-1])).float().reshape(len(rows), -1, nC).mean(1).cpu().numpy()
                for r, (ki, li) in enumerate(rows):
                    res[mi, ki, n, li, ri] = s[r]; top[mi, ki, n, li] = tp[r]
        if n < 2 or (n + 1) % 25 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    df = it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].copy()
    df["col"] = col; df["donor_one"] = one; df["pool_size"] = npool; df["tail_tokens"] = tlen; df["prompt_tail_tokens"] = flen
    df.to_parquet(out / "items.parquet")
    np.savez_compressed(out / "mean.npz", clean=clean, res=res, top=top, one=one, tlen=tlen, flen=flen)
    # summary
    bs = np.random.default_rng(0); ar = np.arange(nI); m = live_item; nL = int(m.sum())
    oth = np.ones((nI, nC), bool); oth[ar, col] = False
    L = [f"# One reusable hiding vector? Averaged transplants of the hiding difference ({H} − {C}), {args.config}", "",
         f"{nL} destination questions (of {nI} usable; the rest have fewer than {args.min_pool} other-bridge questions with the same "
         f"tail length). Scores: probe logit of the destination's bridge (mean over the tokens after the question) as change from "
         f"its no-instruction run, in SD of the no-instruction score over items; 95% bootstrap over destination questions. "
         f"All vectors except 'own' come only from questions with a different bridge. own = the question's own difference; "
         f"one = one other question; avgpos = mean over all other-bridge questions, per token position; avgconst = that, also "
         f"averaged over positions; avgpos_fmt / avgpos_rep = avgpos applied only at the prompt's tokens after the question / "
         f"only at the reply tokens. Tokens after the question: {int(np.median(tlen))} (median), of which {int(np.median(flen))} in the prompt.", ""]
    for ri, rl in enumerate(read_layers):
        own = clean[:, ar, ri, col]; sd = own[0].std()
        zc = lambda x: ((x - own[0]) / sd)[m]
        hz, cz = zc(own[1]).mean(), zc(own[2]).mean()
        L += [f"## Probe read at layer {rl}", "", f"Unpatched: {H} {boot(zc(own[1]), bs)}, {C} {boot(zc(own[2]), bs)}.", ""]
        for mi, (nm, cdst, a, b) in enumerate((("Induce: added to the " + C + " run", 2, cz, hz), ("Reduce: subtracted from the " + H + " run", 1, hz, cz))):
            L += [f"### {nm}", "", "Cells: destination's own-bridge probe (share of the way to the other prompt's unpatched score); answer kept.", "",
                  "| added at layer | " + " | ".join(KIN) + " | avgpos: mean change of the 20 other probes |", "|---|" + "---|" * (len(KIN) + 1)]
            for li, l in enumerate(vec_layers):
                if l > rl:
                    continue
                cells = []
                for ki in range(len(KIN)):
                    o = zc(res[mi, ki, ar, li, ri, col])
                    cells.append(f"{boot(o, bs)} ({(o.mean() - a) / (b - a):.0%}); {top[mi, ki, m, li].mean():.2f}")
                d = (res[mi, KIN.index("avgpos"), :, li, ri] - clean[cdst, :, ri]) / sd  # [item, probe]
                cells.append(boot(np.array([d[n][oth[n]].mean() for n in np.flatnonzero(m)]), bs))
                L.append(f"| {l} | " + " | ".join(cells) + " |")
            L.append("")
    (out / "mean_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, vec_layers=vec_layers, read_layers=read_layers, kinds=KIN, n_used=nI,
        n_destinations=nL, instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("MEAN DONE", flush=True)


if __name__ == "__main__":
    main()
