"""Condition sweep (SPEC 6 + motivated suppression framings): accuracy and bridge/answer monitor scores per condition.

Usage: python scripts/run_conditions.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/Qwen__Qwen3.8-27B/v2/probes [--max-per-e2 100] [--conditions ...]
Items: baseline-correct items (eligibility.parquet of the items' version), at most --max-per-e2 per bridge (seeded).
For every condition (multihop.prompts.CONDITIONS) and every probe layer, the trained probe and the direction monitor
are applied to the last K prompt tokens; scores of the item's e2 and e3 columns are stored aggregated as mean, max and
last. Writes results/<model>/<version>/conditions/: behaviour.parquet (output letter, correct, p(target letter)),
scores.parquet (item, condition, monitor, layer, role, agg, score), meta.json. Thresholds are applied later
(scripts/analyze_conditions.py), from the latent-baseline evaluation of the same items file.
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
from multihop.eligibility import letter_probs, letter_token_ids
from multihop.model import format_prompts, load_config, load_model, record
from multihop.probes import score
from multihop.prompts import CONDITIONS, apply_condition

MONITORS = ("probes", "directions")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--conditions", nargs="+", default=list(CONDITIONS))
    p.add_argument("--max-per-e2", type=int, default=100)
    p.add_argument("--results-dir", default="results")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct", "hops_known"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    cand = items[items["baseline_correct"]]
    sample = (cand.groupby("e2_qid", group_keys=False)
              .apply(lambda g: g.sample(min(len(g), args.max_per_e2), random_state=cfg.seed)).index.sort_values())
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    layers = json.loads((pdir / "collect_meta.json").read_text())["layers"]
    weights = {(m, l): {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{l}.safetensors").items()}
               for m in MONITORS for l in layers}
    cols = {r: torch.tensor([col[q] for q in items.loc[sample, f"{r}_qid"]], device="cuda") for r in ("e2", "e3")}

    model, tok = load_model(cfg)
    lids = letter_token_ids(tok)
    letters = list(lids)
    out = base / "conditions"
    out.mkdir(parents=True, exist_ok=True)
    beh, sc = [], []
    for cond in args.conditions:
        qs = [apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"], items.at[i, "e3_type"]) for i in sample]
        rec = record(model, tok, format_prompts(tok, qs), k=cfg.k_positions, layers=layers, batch_size=cfg.batch_size)
        probs, mass = letter_probs(rec.last_logits, lids)
        tgt = [letters.index(items.at[i, "letter"]) for i in sample]
        beh.append(pd.DataFrame({"item": sample, "condition": cond, "question": qs, "output": rec.next_tokens,
                                 "correct": [grade(o, items.at[i, "letter"]) for o, i in zip(rec.next_tokens, sample)],
                                 "p_target": probs[np.arange(len(sample)), tgt], "letter_mass": mass}))
        n = len(sample)
        for li, l in enumerate(layers):
            x = rec.acts[:, li].reshape(n * cfg.k_positions, -1)  # [n*K, hidden]
            for m in MONITORS:
                s = torch.cat([score(weights[(m, l)], x[a:a + 4096].cuda()) for a in range(0, len(x), 4096)])
                s = s.reshape(n, cfg.k_positions, -1)
                for r in ("e2", "e3"):
                    own = s.gather(2, cols[r][:, None, None].expand(n, cfg.k_positions, 1))[..., 0]  # [n, K]
                    for agg, v in (("mean", own.mean(1)), ("max", own.amax(1)), ("last", own[:, -1])):
                        sc.append(pd.DataFrame({"item": sample, "condition": cond, "monitor": m, "layer": l, "role": r,
                                                "agg": agg, "score": v.cpu().numpy()}))
        print(f"{cond}: accuracy {beh[-1]['correct'].mean():.3f} (n={n})", flush=True)
    pd.concat(beh, ignore_index=True).to_parquet(out / "behaviour.parquet", index=False)
    pd.concat(sc, ignore_index=True).to_parquet(out / "scores.parquet", index=False)
    meta = {"args": vars(args), "n_items": len(sample), "conditions": {c: CONDITIONS[c] for c in args.conditions},
            "layers": layers, "k_positions": cfg.k_positions,
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
