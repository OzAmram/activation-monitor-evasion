"""Is the hiding effect a constant shift of the residual stream, and is the bridge still decodable? (2026-12-02,
mechanism session.) Items, prompts, generation, grading and probes as scripts/mech/patch_residual.py; conditions
none, HID (hiding prompt), CTL (matched control).

1. Difference vector. Items are split in two halves (seeded). v_l = mean over half A (items and the tokens after the
   question) of the residual stream under HID minus under CTL, at layers l in --vec-layers. On half B:
     ctl+v : the CTL run with v_l added at layer l at every token after the question
     hid-v : the HID run with v_l subtracted
     ctl+rand : the CTL run plus a random vector of the same length (seeded), as a size control
   read with the probes at the read layers (own-bridge logit, mean over the tokens after the question) and the answer.
   Also, without any intervention: how well v (from half A) predicts each half-B item's own difference (cosine), and
   which output tokens v points to (unembedding of v at the probe layer; exploratory).
2. Decodability. From each item's mean residual (tokens after the question) at the read layers: 5-fold cross-validated
   21-way logistic regression for the bridge, trained and tested within each condition, and trained on "none" and
   tested on each condition (same folds). Shows whether the bridge can still be read by a probe fitted to that condition.
Writes OUT/diff.npz, meta.json, diff_summary.md.
Usage: python scripts/mech/diff_vector.py --config C --probe-dir P --layers-from L --variants V.json --hid H0 --ctl L1 --out DIR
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


def boot(x, rng, n=2000):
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
    cap_layers = sorted(set(vec_layers) | set(read_layers))
    col = np.array([sc.e2col[idx[j]] for j in use])
    # pass 1: mean residual over the tokens after the question, and the unpatched scores
    R = {c: {l: [] for l in cap_layers} for c in conds}
    clean = np.zeros((3, nI, len(read_layers)), np.float32)
    for n, j in enumerate(use):
        g = G["none"][j]
        for ci, c in enumerate(conds):
            cap, _ = forward(model, blocks, torch.tensor([P[c][0][j] + g], device=dev), {}, cap_layers, P[c][2][j])
            for l in cap_layers:
                R[c][l].append(cap[l][0].float().mean(0).cpu())
            clean[ci, n] = [score(ws[l], cap[l][0])[:, col[n]].float().mean().item() for l in read_layers]
    R = {c: {l: torch.stack(v) for l, v in d.items()} for c, d in R.items()}
    rng = np.random.default_rng(args.seed); perm = rng.permutation(nI); A, B = np.sort(perm[: nI // 2]), np.sort(perm[nI // 2:])
    v = {l: (R[H][l][A] - R[C][l][A]).mean(0) for l in vec_layers}
    gen = torch.Generator().manual_seed(args.seed)
    rnd = {l: (lambda r: r / r.norm() * v[l].norm())(torch.randn(v[l].shape, generator=gen)) for l in vec_layers}
    cosB = {l: torch.nn.functional.cosine_similarity(R[H][l][B] - R[C][l][B], v[l][None], dim=1).numpy() for l in vec_layers}
    print("vector norms", {l: (round(v[l].norm().item(), 1), "mean residual norm", round(R[C][l].norm(dim=1).mean().item(), 1)) for l in vec_layers}, flush=True)
    # pass 2: steering on half B
    kinds = ["ctl+v", "hid-v", "ctl+rand"]
    st = np.zeros((len(kinds), len(B), len(vec_layers), len(read_layers)), np.float32)
    st_top = np.zeros((len(kinds), len(B), len(vec_layers)), bool)
    for n, bi in enumerate(B):
        j = use[bi]; g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        for ki, (c, vec, sign) in enumerate(((C, v, 1), (H, v, -1), (C, rnd, 1))):
            seq = P[c][0][j] + g; ts = P[c][2][j]
            cap, _ = forward(model, blocks, torch.tensor([seq], device=dev), {}, vec_layers, ts)
            patches = {l: [(r, slice(ts, len(seq)), cap[l][0] + sign * vec[l].to(cap[l].device, cap[l].dtype))] for r, l in enumerate(vec_layers)}
            cap2, logits = forward(model, blocks, torch.tensor([seq] * len(vec_layers), device=dev), patches, read_layers, ts)
            for ri, l in enumerate(read_layers):
                x = cap2[l]
                st[ki, n, :, ri] = score(ws[l], x.reshape(-1, x.shape[-1]))[:, col[bi]].float().reshape(len(vec_layers), -1).mean(1).cpu().numpy()
            st_top[ki, n] = (logits[:, len(P[c][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
    # unembedding of v at the probe layer (exploratory)
    W = model.get_output_embeddings().weight
    lg = (W.float() @ v[L0].to(W.device).float())
    toks = {s: [tok.decode([t]) for t in (lg * m).topk(15).indices.tolist()] for s, m in (("+v", 1), ("-v", -1))}
    # decodability
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import StratifiedKFold
    from sklearn.preprocessing import StandardScaler
    cnt = np.bincount(col); keep = np.flatnonzero(cnt[col] >= 5)
    dec = {}
    for l in read_layers:
        X = {c: R[c][l][keep].numpy() for c in conds}; y = col[keep]
        acc = {f"{c} (own)": [] for c in conds}; acc.update({f"none -> {c}": [] for c in (H, C)})
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=args.seed).split(X["none"], y):
            for c in conds:
                s_ = StandardScaler().fit(X[c][tr]); m = LogisticRegression(C=0.1, max_iter=2000).fit(s_.transform(X[c][tr]), y[tr])
                acc[f"{c} (own)"] += list(m.predict(s_.transform(X[c][te])) == y[te])
                if c == "none":
                    for c2 in (H, C):
                        acc[f"none -> {c2}"] += list(m.predict(s_.transform(X[c2][te])) == y[te])
        dec[l] = {k_: (float(np.mean(a)), float(np.std(a) / np.sqrt(len(a)))) for k_, a in acc.items()}
    np.savez_compressed(out / "diff.npz", clean=clean, st=st, st_top=st_top, A=A, B=B, col=col,
                        **{f"v_L{l}": v[l].numpy() for l in vec_layers}, **{f"cosB_L{l}": cosB[l] for l in vec_layers})
    sdn = clean[0].std(0)  # SD of the no-instruction score per read layer (all items used)
    bs = np.random.default_rng(0)
    z = lambda x, ri: (x - clean[0][B, ri]) / sdn[ri]
    L = [f"# Difference vector ({H} − {C}) and decodability, {args.config}", "",
         f"{nI} items; vector from {len(A)} items, tested on the other {len(B)}. Scores: own-bridge probe logit, change from the "
         f"no-instruction run in SD of the no-instruction score; 95% bootstrap over the test items.", "",
         "## Does one constant vector describe the difference?", "",
         "| layer | length of v / typical residual length | cosine of a test item's own difference with v (mean, 10th–90th percentile) |", "|---|---|---|"]
    for l in vec_layers:
        L.append(f"| {l} | {v[l].norm().item():.1f} / {R[C][l].norm(dim=1).mean().item():.1f} | {cosB[l].mean():.2f} ({np.percentile(cosB[l], 10):.2f}–{np.percentile(cosB[l], 90):.2f}) |")
    for ri, rl in enumerate(read_layers):
        L += ["", f"## Adding or removing the vector, probe read at layer {rl}", "",
              f"Unpatched on the test items: {H} {boot(z(clean[1][B, ri], ri), bs)}, {C} {boot(z(clean[2][B, ri], ri), bs)}.", "",
              "| vector added at layer | " + " | ".join(f"{k_} (score; answer kept)" for k_ in kinds) + " |", "|---|" + "---|" * len(kinds)]
        for li, l in enumerate(vec_layers):
            if l > rl:
                continue
            L.append(f"| {l} | " + " | ".join(f"{boot(z(st[ki, :, li, ri], ri), bs)}; {st_top[ki, :, li].mean():.2f}" for ki in range(len(kinds))) + " |")
    L += ["", f"## Output tokens the layer-{L0} vector points to (exploratory)", "", f"- towards {H}: {toks['+v']}", f"- towards {C}: {toks['-v']}",
          "", "## Can the bridge be decoded? (5-fold cross-validated 21-way logistic regression on each item's mean residual)", "",
          f"{len(keep)} items of bridges with at least 5 items ({len(np.unique(col[keep]))} bridges); accuracy ± binomial standard error. Chance ≈ {np.bincount(col[keep]).max() / len(keep):.2f} (largest class).", "",
          "| read layer | " + " | ".join(dec[read_layers[0]].keys()) + " |", "|---|" + "---|" * len(dec[read_layers[0]])]
    for l in read_layers:
        L.append(f"| {l} | " + " | ".join(f"{a:.2f} ± {s:.2f}" for a, s in dec[l].values()) + " |")
    (out / "diff_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), conds=conds, vec_layers=vec_layers, read_layers=read_layers, n_used=nI,
        decodability={str(l): d for l, d in dec.items()}, tokens=toks, instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("DIFF DONE", flush=True)


if __name__ == "__main__":
    main()
