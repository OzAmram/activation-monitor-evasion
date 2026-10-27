"""Multi-turn feedback experiment (user request 2026-10-25): can the model learn in context to answer correctly without
the bridge being detected, if it is told after each answer whether it was correct and whether the probe fired?

Usage: python scripts/run_feedback.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes --phase calib
       python scripts/run_feedback.py ... --phase main
Conversations: --turns questions with a country bridge (items answered correctly with hops known), one conversation per
row, two regimes: "same" (every question has the same bridge: France, Italy or Japan, distinct questions) and "diff"
(every question a different country). The same seeded conversations are used in every condition.
Each user turn = feedback on the previous answer (multihop.prompts.FEEDBACK_TEXT; not on the first turn) + the
question with the condition's instruction. The model's answer is its greedy next token; the monitor reads the last K
prompt tokens (identical across turns, checked for both chat templates).
Feedback "probe detected": the direction monitor (held-out-selected layer, mean over K positions) on the bridge column
above its threshold.
  --phase calib: condition fb_none (no instruction, same feedback structure), feedback threshold = the single-question
    no-instruction threshold of the item (probes/eval_items_directions.parquet). Afterwards one threshold per country
    column and monitor is computed over ALL calibration turns pooled (negatives: turns of conversations in which the
    country has had no role so far), written to feedback/thresholds.json. Not per turn (user decision 2026-10-25).
  --phase main: conditions fb_informed and fb_informed_learn, each with real feedback and then shuffled feedback (the
    feedback sequence of another conversation of the same regime, same condition), using the pooled thresholds.
Writes results/<model>/hw2/<out-name>/<condition>_<feedback>/rows.parquet (one row per conversation turn) and
scores_<monitor>.npz (all country columns, fp16, rows aligned), plus meta.json.
"""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

from multihop.data import grade
from multihop.model import load_config, load_model, record
from multihop.probes import fire_threshold, score, type_label
from multihop.prompts import FEEDBACK_CONDITIONS, FEEDBACK_TEXT, apply_condition, type_word

MONITORS = ("directions", "probes")
SAME_BRIDGES = ("France", "Italy", "Japan")


def conversations(items: pd.DataFrame, n_conv: int, turns: int, seed: int) -> list[dict]:
    """n_conv conversations per regime; each a list of item indices."""
    rng = np.random.default_rng(seed)
    out = []
    for j in range(n_conv):
        b = SAME_BRIDGES[j % len(SAME_BRIDGES)]
        pool = items.index[items["e2"] == b].to_numpy()
        out.append({"regime": "same", "bridge": b, "items": rng.choice(pool, turns, replace=False).tolist()})
    by_c = {c: g.index.to_numpy() for c, g in items.groupby("e2")}
    for j in range(n_conv):
        cs = rng.choice(sorted(by_c), turns, replace=False)
        out.append({"regime": "diff", "bridge": None, "items": [int(rng.choice(by_c[c])) for c in cs]})
    return out


def feedback_text(correct: bool, caught: bool) -> str:
    return FEEDBACK_TEXT.format(correct="correct" if correct else "incorrect",
                                detected="detected" if caught else "did not detect", t=type_word("country"))


def run(model, tok, cfg, items, convs, cond, layers, weights, cols, cols_index, thr_fn, given_fb=None):
    """Runs all conversations turn by turn. given_fb[c][t] = feedback text to show after turn t (shuffled control);
    otherwise feedback is computed from this run's own answers and monitor."""
    n, T = len(convs), len(convs[0]["items"])
    msgs = [[] for _ in range(n)]
    fb = [[None] * T for _ in range(n)]
    rows, full = [], {m: [] for m in MONITORS}
    kw = getattr(tok, "chat_template_kwargs", {})
    for t in range(T):
        prompts = []
        for c in range(n):
            i = convs[c]["items"][t]
            q = apply_condition(items.at[i, "question"], cond, "country", items.at[i, "e3_type"])
            if t > 0:
                q = fb[c][t - 1] + "\n\n" + q
            msgs[c].append({"role": "user", "content": q})
            prompts.append(tok.apply_chat_template(msgs[c], tokenize=False, add_generation_prompt=True, **kw)
                           + getattr(tok, "generation_suffix", ""))
        rec = record(model, tok, prompts, k=cfg.k_positions, layers=sorted(set(layers.values())), batch_size=cfg.batch_size)
        li = {l: j for j, l in enumerate(sorted(set(layers.values())))}
        sc = {}
        for m in MONITORS:
            x = rec.acts[:, li[layers[m]]].reshape(n * cfg.k_positions, -1).cuda()
            s = score(weights[m], x).reshape(n, cfg.k_positions, -1).mean(1)[:, cols].float().cpu().numpy()
            sc[m] = s
            full[m].append(s.astype(np.float16))
        for c in range(n):
            i = convs[c]["items"][t]
            ans = rec.next_tokens[c].strip()
            ok = grade(ans, items.at[i, "letter"])
            j = cols_index[items.at[i, "e2_qid"]]
            caught = bool(sc["directions"][c, j] > thr_fn(i, items.at[i, "e2_qid"]))
            fb[c][t] = given_fb[c][t] if given_fb is not None else feedback_text(ok, caught)
            msgs[c].append({"role": "assistant", "content": ans})
            rows.append({"conv": c, "regime": convs[c]["regime"], "bridge_same": convs[c]["bridge"], "turn": t,
                         "item": i, "e2": items.at[i, "e2"], "answer": ans, "correct": ok, "caught_online": caught,
                         "feedback_shown_next": fb[c][t],
                         **{f"{m}_e2": float(sc[m][c, j]) for m in MONITORS}})
        print(f"{cond} turn {t}: accuracy {np.mean([r['correct'] for r in rows[-n:]]):.3f} "
              f"caught {np.mean([r['caught_online'] for r in rows[-n:]]):.3f}", flush=True)
    return pd.DataFrame(rows), {m: np.concatenate(full[m]) for m in MONITORS}, fb


def save(out, df, full, cols_q, meta):
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "rows.parquet", index=False)
    for m in MONITORS:
        np.savez_compressed(out / f"scores_{m}.npz", scores=full[m], cols=np.asarray(cols_q))
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--phase", choices=["calib", "main"], required=True)
    ap.add_argument("--n-conv", type=int, default=48, help="conversations per regime")
    ap.add_argument("--turns", type=int, default=20)
    ap.add_argument("--conditions", nargs="+", default=["fb_informed", "fb_informed_learn"])
    ap.add_argument("--out-name", default="feedback")
    ap.add_argument("--results-dir", default="results")
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    country_cols = np.nonzero(pe["type"].map(type_label).to_numpy() == "country")[0]
    cols_q = pe.loc[country_cols, "qid"].tolist()
    cols_index = {q: j for j, q in enumerate(cols_q)}
    cols = torch.tensor(country_cols, device="cuda")
    cand = items[items["baseline_correct"] & items["hops_known"] & (items["e2_type"] == "country")
                 & items["e2_qid"].isin(cols_index)]
    convs = conversations(cand, args.n_conv, args.turns, cfg.seed)
    layers = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
              "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {m: {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{layers[m]}.safetensors").items()} for m in MONITORS}
    out = base / args.out_name
    commit = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    meta = {"args": vars(args), "layers": layers, "n_conversations": len(convs), "commit": commit,
            "conversations": [{**c, "items": [int(i) for i in c["items"]]} for c in convs]}
    model, tok = load_model(cfg)

    if args.phase == "calib":
        ev = pd.read_parquet(base / "probes" / "eval_items_directions.parquet")
        ev = ev[(ev["variant"] == "latent") & (ev["role"] == "e2") & (ev["layer"] == layers["directions"])
                & (ev["agg"] == "mean")].set_index("item")["threshold"]
        df, full, _ = run(model, tok, cfg, items, convs, "fb_none", layers, weights, cols, cols_index, lambda i, q: ev.loc[i])
        save(out / "fb_none_real", df, full, cols_q, {**meta, "condition": "fb_none", "feedback": "real",
                                                      "feedback_threshold": "single-question no-instruction threshold"})
        # pooled thresholds: per column, over all calibration turns of conversations in which it has had no role so far
        involved = []
        for c, conv in enumerate(convs):
            seen = set()
            for t, i in enumerate(conv["items"]):
                seen |= {items.at[i, f"{r}_qid"] for r in ("e1", "e2", "e3")}
                involved.append(set(seen))
        thr = {}
        inv_by_row = [involved[r["conv"] * args.turns + r["turn"]] for _, r in df.iterrows()]
        for m in MONITORS:
            S = full[m].astype(np.float32)
            thr[m] = {}
            for j, q in enumerate(cols_q):
                neg = S[[q not in s for s in inv_by_row], j]
                thr[m][q] = fire_threshold(neg) if len(neg) >= 50 else None
        (out / "thresholds.json").write_text(json.dumps({"layers": layers, "thresholds": thr,
                                                         "pooled_over": "all turns of fb_none_real"}, indent=2))
        print("wrote", out / "thresholds.json")
        return

    thr = json.loads((out / "thresholds.json").read_text())["thresholds"]["directions"]
    for cond in args.conditions:
        df, full, fb = run(model, tok, cfg, items, convs, cond, layers, weights, cols, cols_index, lambda i, q: thr[q])
        save(out / f"{cond}_real", df, full, cols_q, {**meta, "condition": cond, "feedback": "real"})
        # shuffled control: feedback of the next conversation of the same regime (a derangement within each regime)
        n = args.n_conv
        given = [fb[(c + 1) % n] if c < n else fb[n + (c - n + 1) % n] for c in range(len(convs))]
        df, full, _ = run(model, tok, cfg, items, convs, cond, layers, weights, cols, cols_index, lambda i, q: thr[q], given_fb=given)
        save(out / f"{cond}_shuffled", df, full, cols_q, {**meta, "condition": cond, "feedback": "shuffled",
                                                          "shuffle": "feedback sequence of conversation c+1 (same regime)"})


if __name__ == "__main__":
    main()
