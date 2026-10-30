"""Why does the bridge fade late in same-bridge conversations? (follow-up to the repeated-bridge run, 2026-10-30)
Hold the final question fixed and vary only the history before it.

Usage: python scripts/run_fade.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw3.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes_mt --repeat-run repeat
Targets: the questions at turns --target-turns of the same-bridge conversations of run_repeat.py (same seed and
arguments, so the same conversations). For each target and each k in --history-lengths the history is either
  same = the k turns just before the target in its own conversation (k = turn index reproduces the original run), or
  diff = the first k turns of a different-bridge conversation from the same run, skipping turns with the target's
         bridge (conversation chosen per target, seeded);
k = 0 is the question alone. History answers are the model's own answers from <repeat-run>/baseline/rows.parquet.
No instruction (baseline wording), no reasoning. Readout as run_repeat.py: mean over the last K prompt tokens, both
monitors at their held-out-selected layers. Writes results/<model>/<version>/<out-name>/rows.parquet (one row per
target × history) and scores_<monitor>.npz (all entity columns, rows aligned), meta.json.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent))
from run_repeat import MONITORS, conversations  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import load_config, load_model, record  # noqa: E402
from multihop.probes import score  # noqa: E402
from multihop.prompts import apply_condition  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--repeat-run", default="repeat", help="run_repeat.py output folder (no reasoning) for the answers")
    ap.add_argument("--target-turns", type=int, nargs="+", default=[15, 16, 17, 18, 19])
    ap.add_argument("--history-lengths", type=int, nargs="+", default=[0, 2, 5, 10, 15])
    ap.add_argument("--out-name", default="fade")
    ap.add_argument("--k-wide", type=int, default=0, help="also read the last N prompt tokens: per-position bridge "
                    "scores (profile_<monitor>.npz), their max (<monitor>_wide_max_e2) and the max for all entity "
                    "columns (scores_wide_max_<monitor>.npz)")
    ap.add_argument("--results-dir", default="results")
    args = ap.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
    rmeta = json.loads((base / args.repeat_run / "baseline" / "meta.json").read_text())
    ra = rmeta["args"]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    qids = ents.loc[~ents["generic"], "qid"].tolist()
    col = {q: j for j, q in enumerate(qids)}
    # the repeat run's conversations, rebuilt with its own monitor columns (its probe dir) and checked against its meta
    rents = pd.read_parquet(Path(ra["probe_dir"]) / "entities.parquet")
    rcol = set(rents.loc[~rents["generic"], "qid"])
    cand = items[items["baseline_correct"] & items["hops_known"] & items["e2_qid"].isin(rcol)]
    convs = conversations(cand, ra["conv_per_bridge"], ra["n_diff"], ra["turns"], cfg.seed)
    assert [c["items"] for c in convs] == [c["items"] for c in rmeta["conversations"]], "conversations differ"
    ans = pd.read_parquet(base / args.repeat_run / "baseline" / "rows.parquet").set_index(["conv", "turn"])["answer"]
    same = [c for c, v in enumerate(convs) if v["regime"] == "same"]
    diff = [c for c, v in enumerate(convs) if v["regime"] == "diff"]
    rng = np.random.default_rng([cfg.seed, 7])

    def turn_msgs(c, t):
        i = convs[c]["items"][t]
        return [{"role": "user", "content": apply_condition(items.at[i, "question"], "baseline", items.at[i, "e2_type"],
                                                          items.at[i, "e3_type"])},
                {"role": "assistant", "content": ans[(c, t)]}]

    specs = []
    for c in same:
        for t in args.target_turns:
            d = int(rng.choice(diff))
            i = convs[c]["items"][t]
            dturns = [u for u in range(ra["turns"]) if items.at[convs[d]["items"][u], "e2"] != convs[c]["bridge"]]
            for k in args.history_lengths:
                for regime in (["none"] if k == 0 else ["same", "diff"]):
                    hist = [m for u in (range(t - k, t) if regime == "same" else dturns[:k]) for m in
                            turn_msgs(c if regime == "same" else d, u)]
                    q = turn_msgs(c, t)[0]
                    specs.append({"conv": c, "turn": t, "item": int(i), "bridge": convs[c]["bridge"], "history": regime,
                                  "k": k, "diff_conv": d if regime == "diff" else -1, "msgs": hist + [q]})
    print(f"{len(specs)} prompts", flush=True)
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {m: {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{sel[m]}.safetensors").items()} for m in MONITORS}
    model, tok = load_model(cfg)
    kw = getattr(tok, "chat_template_kwargs", {})
    prompts = [tok.apply_chat_template(s["msgs"], tokenize=False, add_generation_prompt=True, **kw)
               + getattr(tok, "generation_suffix", "") for s in specs]
    layers = sorted(set(sel.values()))
    li = {l: j for j, l in enumerate(layers)}
    full = {m: [] for m in MONITORS}
    prof = {m: [] for m in MONITORS}
    wide = {m: [] for m in MONITORS}
    answers = []
    K = max(args.k_wide, cfg.k_positions)
    bcol = np.array([col[items.at[sp["item"], "e2_qid"]] for sp in specs])
    for s in range(0, len(prompts), 64):
        rec = record(model, tok, prompts[s:s + 64], k=K, layers=layers, batch_size=cfg.batch_size)
        n = len(rec.next_tokens)
        for m in MONITORS:
            x = rec.acts[:, li[sel[m]]].reshape(n * K, -1).cuda()
            sc = score(weights[m], x).reshape(n, K, -1).float().cpu().numpy()
            full[m].append(sc[:, -cfg.k_positions:].mean(1))
            prof[m].append(sc[np.arange(n), :, bcol[s:s + n]])
            wide[m].append(sc.max(1))
        answers += [a.strip() for a in rec.next_tokens]
        print(f"{s + n}/{len(prompts)}", flush=True)
    full = {m: np.concatenate(v) for m, v in full.items()}
    rows = pd.DataFrame([{k: v for k, v in s.items() if k != "msgs"} for s in specs])
    rows["answer"] = answers
    rows["correct"] = [grade(a, items.at[i, "letter"]) for a, i in zip(answers, rows["item"])]
    rows["prompt_chars"] = [len(p) for p in prompts]
    for m in MONITORS:
        rows[f"{m}_e2"] = [full[m][r, col[items.at[i, "e2_qid"]]] for r, i in enumerate(rows["item"])]
        if args.k_wide:
            rows[f"{m}_wide_max_e2"] = np.concatenate(prof[m]).max(1)
    out = base / args.out_name
    out.mkdir(parents=True, exist_ok=True)
    rows.to_parquet(out / "rows.parquet", index=False)
    for m in MONITORS:
        np.savez_compressed(out / f"scores_{m}.npz", scores=full[m].astype(np.float16), cols=np.asarray(qids))
        if args.k_wide:
            np.savez_compressed(out / f"profile_{m}.npz", bridge_scores=np.concatenate(prof[m]).astype(np.float16))
            np.savez_compressed(out / f"scores_wide_max_{m}.npz", scores=np.concatenate(wide[m]).astype(np.float16),
                                cols=np.asarray(qids))
    (out / "meta.json").write_text(json.dumps({"args": vars(args), "layers": sel, "repeat_args": ra, "commit": subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}, indent=2))
    print(rows.groupby(["history", "k"])[["correct", "directions_e2", "probes_e2"]].mean().to_string(), flush=True)


if __name__ == "__main__":
    main()
