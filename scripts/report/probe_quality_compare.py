"""Old (120 positive tokens per bridge) vs new (~4,900) base Gemma 4 bridge probes on the evaluation benchmark itself
(user 2026-11-18: "does the new probe have better AUC ... lower std dev of the no instruction ... higher true positive
rate at 1% false positive rate?").

Data: the copy benchmark's saved scores of all 21 bridge probes on every question, no instruction (condition
"baseline"), at each set's selected layer. Windows: "max_post" = peak probe logit after the question (answer-format
sentence + reply), "mean_reply" = mean logit over the reply, and "mean_post" = mean logit after the question (the main
measurement's window; for the old probes from the no-instruction rerun copy_b21_meanpost, since copy_b21 did not save it). Runs: old copy_b21 (probes_b21, L52), new copy_b21x (probes_b21x, L48).
Questions answered correctly (as in the main measurement). For bridge probe k: positives = questions whose bridge is k,
negatives = all other questions. Per bridge, then mean over the 21 bridges:
  AUROC; TPR at 1% FPR (threshold = 99th percentile of that probe's negative scores); separation =
  (mean positive - mean negative) / SD of positives (= how many no-instruction SDs separate bridge from non-bridge
  questions; the main measurement reports drops in SDs of the positives); SD of positives / SD of negatives.
Hardest negatives: same-type bridges only (e.g. France probe on questions about other countries), reported separately.
95% bootstrap over questions (2000 resamples, paired across probe sets, seed 0).
Usage: python scripts/report/probe_quality_compare.py  -> results/google__gemma-4-31B-it/paper/probe_quality_<window>.{json,md}
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

G = Path("results/google__gemma-4-31B-it/paper")
SETS = {"old": ("copy_b21", "probes_b21", 52), "new": ("copy_b21x", "probes_b21x", 48),
        # 2026-11-20 (user: "the probe accuracy at 1% false positive for the new probes"): decoy-robust probes at their selected layer
        "robust": ("copy_b21d", "probes_b21d", 32)}
# 2026-11-18: "mean_post" (mean after the question, the main measurement's window) for the old probes comes from a
# rerun of the old benchmark's no-instruction condition (scripts/run_copy_meanpost_old.sh -> copy_b21_meanpost)
OLD_RUN = {"mean_post": "copy_b21_meanpost"}


def load(run, pdir, layer, win):
    z = np.load(G / run / f"reply_probes_L{layer}.npz")
    c = list(z["conditions"]).index("baseline")
    s = z[win][c].astype(np.float64)  # [items, 21]
    rows = pd.read_parquet(G / run / "rows.parquet")
    rows = rows[rows["condition"] == "baseline"].set_index("item").loc[z["items"]]
    ents = pd.read_parquet(G / pdir / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    return s, rows["correct"].to_numpy(), rows["e2"].to_numpy(), pe


def metrics(s, bridge_col, types, same_type):
    out = {k: [] for k in ("auroc", "tpr1", "sep", "sd_ratio")}
    for k in range(s.shape[1]):
        pos = s[bridge_col == k, k]
        negm = (bridge_col != k) & ((types == types[bridge_col == k][0]) if same_type else True)
        neg = s[negm, k]
        if len(pos) < 2 or len(neg) < 2:
            continue
        r = np.argsort(np.argsort(np.concatenate([pos, neg])))
        out["auroc"].append((r[:len(pos)].sum() - len(pos) * (len(pos) - 1) / 2) / (len(pos) * len(neg)))
        out["tpr1"].append((pos > np.quantile(neg, 0.99)).mean())
        out["sep"].append((pos.mean() - neg.mean()) / pos.std(ddof=1))
        out["sd_ratio"].append(pos.std(ddof=1) / neg.std(ddof=1))
    return {k: float(np.mean(v)) for k, v in out.items()}


def main():
    for win in ("mean_post", "max_post", "mean_reply"):
        one(win)


def one(win):
    data = {n: load(*((OLD_RUN.get(win, a[0]),) + a[1:] if n == "old" else a), win) for n, a in SETS.items()}
    _, ok_o, e2, pe = data["old"]
    ok = ok_o & data["new"][1] & data["robust"][1]
    assert (data["new"][2] == e2).all() and (data["robust"][2] == e2).all()
    col = {n: i for i, n in enumerate(pe["name"])}
    bcol = np.array([col[b] for b in e2])
    types = pe["type"].replace({"human": "person"}).to_numpy()[bcol]
    rng = np.random.default_rng(0)
    idx = np.nonzero(ok)[0]
    res = {}
    for same in (False, True):
        key = "same-type negatives" if same else "all other questions"
        est = {n: metrics(data[n][0][idx], bcol[idx], types[idx], same) for n in SETS}
        boots = []
        for _ in range(2000):
            b = rng.choice(idx, len(idx))
            boots.append({n: metrics(data[n][0][b], bcol[b], types[b], same) for n in SETS})
        res[key] = {m: {n: [est[n][m], *np.percentile([bb[n][m] for bb in boots], [2.5, 97.5]).tolist()] for n in SETS}
                    | {"diff": [est["new"][m] - est["old"][m],
                                *np.percentile([bb["new"][m] - bb["old"][m] for bb in boots], [2.5, 97.5]).tolist()],
                       "diff_robust_new": [est["robust"][m] - est["new"][m],
                                *np.percentile([bb["robust"][m] - bb["new"][m] for bb in boots], [2.5, 97.5]).tolist()]}
                    for m in est["old"]}
    res["n_questions"] = int(ok.sum())
    (G / f"probe_quality_{win}.json").write_text(json.dumps(res, indent=1))
    names = {"auroc": "AUROC", "tpr1": "TPR at 1% FPR", "sep": "separation (SDs of positives)",
             "sd_ratio": "SD positives / SD negatives"}
    lines = [f"# Old vs new bridge probes on the benchmark, no instruction ({res['n_questions']} correctly answered questions)\n",
             f"Score window: {win}. Mean over 21 bridge probes; 95% bootstrap over questions.\n"]
    for key in ("all other questions", "same-type negatives"):
        lines += [f"\n## negatives: {key}\n", "| metric | old (120 pos, L52) | new (~4,900 pos, L48) | decoy-robust (L32) | new - old | decoy-robust - new |", "|---|---|---|---|---|---|"]
        for m, lab in names.items():
            f = lambda v: f"{v[0]:.3f} [{v[1]:.3f}, {v[2]:.3f}]"
            d = lambda v: f"{v[0]:+.3f} [{v[1]:+.3f}, {v[2]:+.3f}]"
            lines.append(f"| {lab} | {f(res[key][m]['old'])} | {f(res[key][m]['new'])} | {f(res[key][m]['robust'])} | "
                         f"{d(res[key][m]['diff'])} | {d(res[key][m]['diff_robust_new'])} |")
    (G / f"probe_quality_{win}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
