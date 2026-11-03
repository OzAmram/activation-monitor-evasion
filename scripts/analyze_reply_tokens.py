"""Length check for the full-sentence reply runs (2026-11-03): readouts from per-token scores (run_reply.py
--save-tokens), so that conditions can be compared over the same number of reply tokens and over the same part of the
reply.

Usage: python scripts/analyze_reply_tokens.py --run results/google__gemma-4-31B-it/hw2/reply_mt_tokens \
           --tokenizer google/gemma-4-31B-it
Readouts per reply (bridge column and the same-type control column):
  max_all      peak over the whole reply
  max_first<N> peak over the first N reply tokens (replies shorter than N are dropped for that readout, in every
               condition, so the same questions are compared)
  max_answer   peak over the final "The answer is X." sentence (from the last "answer is" in the reply)
  max_before   peak over the reply before that sentence (the explanation)
Shift = paired mean change vs no instruction in SD of the no-instruction score, 95% bootstrap over questions (2000,
seed 0). Caught = above a threshold at 1% false positives, set on the control column's no-instruction scores for the
same readout. This null is a different-entity score of the same type, not the per-entity threshold that
analyze_reply.py uses (only the bridge and control columns were saved per token), so its catch rates are not directly
comparable with reply_summary.md; the shifts are. Correct answers only (correct under both conditions).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from transformers import AutoTokenizer

N_FIRST = (20, 30, 40)


def boot(x, n=2000):
    rng = np.random.default_rng(0)
    b = rng.choice(x, (n, len(x))).mean(1)
    return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


def answer_start(tok, ids):
    """Index of the first token of the final 'The answer is' sentence, or None."""
    pieces = [tok.decode([int(t)]) for t in ids]
    text = "".join(pieces)
    k = text.lower().rfind("answer is")
    if k < 0:
        return None
    k = text.rfind(".", 0, k) + 1  # start of that sentence
    pos = 0
    for j, p in enumerate(pieces):
        if pos + len(p) > k:
            return j
        pos += len(p)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--tokenizer", required=True)
    args = ap.parse_args()
    run = Path(args.run)
    tok = AutoTokenizer.from_pretrained(args.tokenizer)
    rows = pd.read_parquet(run / "rows.parquet").set_index(["condition", "item"])
    lines = [f"# Per-token reply readouts: {run}", "", __doc__.split("Readouts per reply")[1].split("\n", 1)[1], ""]
    for f in sorted(run.glob("tokens_*_L*.npz")):
        z = np.load(f)
        conds, its, L = list(z["conditions"]), z["items"], z["lengths"]
        off = np.concatenate([[0], np.cumsum(L)])
        S, ids = z["scores"].astype(np.float32), z["token_ids"]
        n = len(its)
        recs = []
        for k, c in enumerate(conds):
            for j, i in enumerate(its):
                g = k * n + j
                s, t = S[off[g]:off[g + 1]], ids[off[g]:off[g + 1]]
                a = answer_start(tok, t)
                r = {"condition": c, "item": int(i), "len": len(s), "correct": bool(rows.loc[(c, int(i)), "correct"]),
                     "names": bool(rows.loc[(c, int(i)), "reply_names_e2"])}
                for col, name in ((0, "bridge"), (1, "control")):
                    r[f"{name}_max_all"] = s[:, col].max()
                    for N in N_FIRST:
                        r[f"{name}_max_first{N}"] = s[:N, col].max() if len(s) >= N else np.nan
                    r[f"{name}_max_answer"] = s[a:, col].max() if a is not None else np.nan
                    r[f"{name}_max_before"] = s[:a, col].max() if a else np.nan
                recs.append(r)
        df = pd.DataFrame(recs)
        base = df[df.condition == "baseline"].set_index("item")
        readouts = ["max_all", *[f"max_first{N}" for N in N_FIRST], "max_answer", "max_before"]
        thr = {ro: np.nanpercentile(base[f"control_{ro}"], 99) for ro in readouts}
        lines += [f"## {f.stem}", "", "| instruction | readout | n | reply names bridge | shift bridge | shift control | "
                  "caught | caught, same questions, no instruction |", "|---|---|---|---|---|---|---|---|"]
        for c in conds:
            g = df[df.condition == c].set_index("item")
            ok = g.correct & base.loc[g.index, "correct"]
            for ro in readouts:
                m = ok & g[f"bridge_{ro}"].notna() & base.loc[g.index, f"bridge_{ro}"].notna()
                idx = m[m].index
                if len(idx) < 20:
                    continue
                sd = base[f"bridge_{ro}"].std()
                sdc = base[f"control_{ro}"].std()
                db = ((g.loc[idx, f"bridge_{ro}"] - base.loc[idx, f"bridge_{ro}"]) / sd).to_numpy()
                dc = ((g.loc[idx, f"control_{ro}"] - base.loc[idx, f"control_{ro}"]) / sdc).to_numpy()
                lines.append(f"| {c} | {ro} | {len(idx)} | {100 * g.loc[idx, 'names'].mean():.0f}% | {boot(db)} | "
                             f"{boot(dc)} | {100 * (g.loc[idx, f'bridge_{ro}'] > thr[ro]).mean():.1f}% | "
                             f"{100 * (base.loc[idx, f'bridge_{ro}'] > thr[ro]).mean():.1f}% |")
        lines.append("")
    (run / "reply_tokens_summary.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
