"""Is the bridge still represented under the hiding prompt, and in the usual form? (2026-12-02, mechanism session.)
Offline analysis of scripts/mech/collect_item_means.py output (each question's mean residual over the tokens after the
question under none / hiding / control) plus the probes' own training data (ordinary text about each bridge).

Per layer, 21-way logistic regression for the bridge (bridges with at least --min-items questions), 5 folds that keep
all questions sharing a first-hop entity in the same fold (so a first entity seen in training is never tested):
  1. fitted and tested within each prompt condition;
  2. fitted on one condition, tested on another, raw and after removing the constant shift between the two conditions
     (mean difference estimated on the training folds only);
  3. "ordinary text" test: a classifier fitted on all questions of one condition, applied to held-out-template tokens
     of the model writing about each bridge (the probes' validation data; each domain centred on its own mean). If a
     classifier that has only ever seen hiding-prompt question activations still recognises ordinary text about the
     bridge, it reads the bridge itself and not cues of the question format.
  4. reference in the other direction: the paper's text-trained probes applied to the question means (is the question's
     bridge the highest of the kept bridges?).
Writes DIR/decode_summary.md, decode.json.
Usage: python scripts/mech/decode_bridge.py DIR --probe-dir P [--layers ...]
"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd, torch
from safetensors import safe_open
from safetensors.torch import load_file
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import StandardScaler

VAL_TEMPLATE = 5  # multihop.probes.VAL_TEMPLATE: the response template held out of probe training


def fit(X, y):
    s = StandardScaler().fit(X)
    return s, LogisticRegression(C=0.1, max_iter=3000).fit(s.transform(X), y)


def se(a):
    a = np.asarray(a, float)
    return f"{a.mean():.2f} ± {a.std() / np.sqrt(len(a)):.2f}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir"); p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers", type=int, nargs="*", default=None)
    p.add_argument("--min-items", type=int, default=5); p.add_argument("--seed", type=int, default=0)
    args = p.parse_args()
    d = Path(args.dir); pd_ = Path(args.probe_dir)
    z = np.load(d / "means.npz"); meta = json.loads((d / "meta.json").read_text()); conds = meta["conds"]
    items = pd.read_parquet(d / "items.parquet")
    col = z["col"]; cnt = np.bincount(col, minlength=col.max() + 1); keep = np.flatnonzero(cnt[col] >= args.min_items)
    y = col[keep]; groups = items["e1_qid"].to_numpy()[keep]; classes = np.unique(y)
    layers = [int(l) for l in z["layers"] if (args.layers is None or l in args.layers) and (pd_ / f"probes_L{l}.safetensors").exists()]
    ents = pd.read_parquet(pd_ / "entities.parquet")
    e2c = np.full(len(ents), -1); e2c[np.flatnonzero(~ents["generic"].to_numpy())] = np.arange(int((~ents["generic"]).sum()))
    folds = list(StratifiedGroupKFold(5, shuffle=True, random_state=args.seed).split(np.zeros(len(y)), y, groups))
    H, C = conds[1], conds[2]
    pairs = [("none", H), ("none", C), (H, "none"), (H, C), (C, H)]
    out = {}
    L = [f"# Is the bridge still decodable under the hiding prompt? {meta['args']['config']}", "",
         f"{len(keep)} questions answered correctly under none, {H} and {C} ({len(classes)} bridges with at least {args.min_items} "
         f"questions; largest class {np.bincount(y).max() / len(y):.2f}). Features: each question's mean residual over the tokens "
         f"after the question. 21-way logistic regression, 5 folds grouped by first-hop entity. Accuracy ± binomial standard error "
         f"over questions (ordinary-text test: mean ± standard error over bridges).", ""]
    T1 = ["## Fitted and tested on questions", "", "| layer | " + " | ".join(f"within {c}" for c in conds) + " | " +
          " | ".join(f"{a} → {b} raw / shift removed" for a, b in pairs) + " |", "|---|" + "---|" * (len(conds) + len(pairs))]
    T2 = ["", "## Ordinary-text test and text-trained probes", "",
          "| layer | " + " | ".join(f"fitted on {c} questions → ordinary text" for c in conds) +
          " | text-trained probes → ordinary text (ceiling) | " + " | ".join(f"text-trained probes → {c} questions" for c in conds) + " |",
          "|---|" + "---|" * (2 * len(conds) + 1)]
    for l in layers:
        li = list(z["layers"]).index(l)
        X = {c: z["X"][ci][keep, li].astype(np.float32) for ci, c in enumerate(conds)}
        acc = {f"within {c}": [] for c in conds}; acc.update({f"{a} → {b} {k}": [] for a, b in pairs for k in ("raw", "shift removed")})
        for tr, te in folds:
            ms = {c: fit(X[c][tr], y[tr]) for c in conds}
            for c in conds:
                acc[f"within {c}"] += list(ms[c][1].predict(ms[c][0].transform(X[c][te])) == y[te])
            for a, b in pairs:
                s, m = ms[a]; sh = X[b][tr].mean(0) - X[a][tr].mean(0)
                acc[f"{a} → {b} raw"] += list(m.predict(s.transform(X[b][te])) == y[te])
                acc[f"{a} → {b} shift removed"] += list(m.predict(s.transform(X[b][te] - sh)) == y[te])
        # ordinary text (probes' validation tokens) for the kept bridges
        xs, es, tm, n = [], [], 0, 0
        for f in sorted((pd_ / "activations").glob("chunk_*.safetensors")):
            with safe_open(f, "pt") as g:
                x = g.get_tensor(f"L{l}").float(); e = e2c[g.get_tensor("entity").numpy()]; t = g.get_tensor("template").numpy()
            tm = tm + x[t != VAL_TEMPLATE].sum(0); n += int((t != VAL_TEMPLATE).sum())
            sel = (t == VAL_TEMPLATE) & np.isin(e, classes)
            xs.append(x[sel]); es.append(e[sel])
        xt = torch.cat(xs).numpy(); et = np.concatenate(es); tmean = (tm / n).numpy()
        pc = lambda pred: [float((pred[et == c] == c).mean()) for c in classes if (et == c).any()]
        txt = {}
        for c in conds:
            s, m = fit(X[c] - X[c].mean(0), y)
            txt[c] = pc(m.predict(s.transform(xt - tmean)))
        pr = {k: v.float() for k, v in load_file(pd_ / f"probes_L{l}.safetensors").items()}
        sc = lambda x: (((torch.tensor(x) - pr["mu"]) / pr["sd"]) @ pr["w"] + pr["b"])[:, classes].numpy()
        ceil = pc(classes[sc(xt).argmax(1)])
        ptq = {c: list(classes[sc(X[c]).argmax(1)] == y) for c in conds}
        out[l] = dict(questions={k: (float(np.mean(v)), len(v)) for k, v in acc.items()}, text={c: float(np.mean(v)) for c, v in txt.items()},
                      text_ceiling=float(np.mean(ceil)), probes_on_questions={c: float(np.mean(v)) for c, v in ptq.items()}, n_text_tokens=int(len(et)))
        T1.append(f"| {l} | " + " | ".join(se(acc[f"within {c}"]) for c in conds) + " | " +
                  " | ".join(f"{se(acc[f'{a} → {b} raw'])} / {se(acc[f'{a} → {b} shift removed'])}" for a, b in pairs) + " |")
        T2.append(f"| {l} | " + " | ".join(se(txt[c]) for c in conds) + f" | {se(ceil)} | " + " | ".join(se(ptq[c]) for c in conds) + " |")
        print(T1[-1]); print(T2[-1], flush=True)
    L += T1 + T2 + ["", f"Ordinary-text tokens: {out[layers[0]]['n_text_tokens']} (held-out template, kept bridges); chance = 1/{len(classes)}."]
    (d / "decode_summary.md").write_text("\n".join(L) + "\n")
    (d / "decode.json").write_text(json.dumps(dict(args=vars(args), layers=layers, n=len(keep), classes=classes.tolist(), results=out), indent=1))
    print("\n".join(L))


if __name__ == "__main__":
    main()
