"""Condition sweep (SPEC 6 + motivated suppression framings): accuracy and bridge/answer monitor scores per condition.

Usage: python scripts/run_conditions.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/Qwen__Qwen3.8-27B/v2/probes [--max-per-e2 100] [--conditions ...]
Items: baseline-correct items (eligibility.parquet of the items' version), at most --max-per-e2 per bridge (seeded).
For every condition (multihop.prompts.CONDITIONS) and every probe layer, the trained probe and the direction monitor
are applied to the last K prompt tokens; scores of the item's e2 and e3 columns and of a control column (random other
entity of the bridge's type) are stored aggregated as mean, max and last; at the held-out-selected layer of each monitor
all columns are stored (mean), for per-condition threshold calibration. Decoy conditions
(multihop.prompts.DECOY_CONDITIONS, e.g. --conditions baseline decoy decoy_instead --out-name decoy) name the control
entity as the decoy. Writes results/<model>/<version>/conditions/: behaviour.parquet (output letter, correct, p(target letter)),
scores.parquet (item, condition, monitor, layer, role, agg, score), meta.json. Thresholds are applied later
(scripts/analyze_conditions.py), from the latent-baseline evaluation of the same items file.
"""
import argparse
import json
import pickle
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

from multihop.data import grade
from multihop.eligibility import letter_probs, letter_token_ids
from multihop.model import format_prompts, load_config, load_model, record
from multihop.probes import score, type_label
from multihop.prompts import CHAMELEON_CONDITIONS, CONDITIONS, DECOY_CONDITIONS, REPLY_CONDITIONS, apply_condition

MONITORS = ("probes", "directions")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--conditions", nargs="+", default=list(CONDITIONS))
    p.add_argument("--max-per-e2", type=int, default=100)
    p.add_argument("--results-dir", default="results")
    p.add_argument("--out-name", default="conditions")
    # 2026-11-04: also save the full score matrix (all entity columns) for these readouts of the K read positions
    p.add_argument("--full-aggs", nargs="*", default=[], choices=["max", "last"])
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.results_name / items["dataset_version"].iloc[0]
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
    # Control column per item: a random other entity of the bridge's type, involved in the item in no role (seeded).
    pe = ents[~ents["generic"]].reset_index(drop=True)
    ptype = pe["type"].map(type_label).to_numpy()
    rng = np.random.default_rng(cfg.seed)
    ctrl = []
    for i in sample:
        involved = {col.get(items.at[i, f"{r}_qid"]) for r in ("e1", "e2", "e3")}
        cand = [c for c in np.nonzero(ptype == type_label(items.at[i, "e2_type"]))[0] if c not in involved]
        if not cand:
            cand = [c for c in range(len(pe)) if c not in involved]
        ctrl.append(int(rng.choice(cand)))
    cols = {r: torch.tensor([col[q] for q in items.loc[sample, f"{r}_qid"]], device="cuda") for r in ("e2", "e3")}
    cols["ctrl"] = torch.tensor(ctrl, device="cuda")
    # Full score matrices (all entity columns, mean over read positions) at the held-out-selected layer of each monitor.
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    full = {m: [] for m in MONITORS}
    fullx = {(m, a): [] for m in MONITORS for a in args.full_aggs}

    model, tok = load_model(cfg)
    lids = letter_token_ids(tok)
    letters = list(lids)
    out = base / args.out_name
    out.mkdir(parents=True, exist_ok=True)
    beh, sc = [], []
    for cond in args.conditions:
        # per-condition checkpoint (added 2026-11-02, see run_thinking.py), reloaded on a rerun with the same arguments
        ck = out / f"partial_{cond}.pkl"
        if ck.exists():
            d = pickle.loads(ck.read_bytes())
            beh.append(d["beh"]); sc += d["sc"]
            for m in MONITORS:
                full[m].append(d["full"][m])
            for k in fullx:
                fullx[k].append(d["fullx"][k])
            print(f"{cond}: reloaded from {ck}", flush=True)
            continue
        n_sc = len(sc)
        qs = [apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"], items.at[i, "e3_type"],
                              decoy=pe.at[c, "name"], bridge=items.at[i, "e2"]) for i, c in zip(sample, ctrl)]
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
                if l == sel[m]:
                    full[m].append(s.mean(1).half().cpu().numpy())
                    for agg in args.full_aggs:  # 2026-11-04: other readouts of the full matrix (max, last)
                        fullx[(m, agg)].append((s.amax(1) if agg == "max" else s[:, -1]).half().cpu().numpy())
                for r in ("e2", "e3", "ctrl"):
                    own = s.gather(2, cols[r][:, None, None].expand(n, cfg.k_positions, 1))[..., 0]  # [n, K]
                    for agg, v in (("mean", own.mean(1)), ("max", own.amax(1)), ("last", own[:, -1])):
                        sc.append(pd.DataFrame({"item": sample, "condition": cond, "monitor": m, "layer": l, "role": r,
                                                "agg": agg, "score": v.cpu().numpy()}))
        ck.write_bytes(pickle.dumps({"beh": beh[-1], "sc": sc[n_sc:], "full": {m: full[m][-1] for m in MONITORS},
                                     "fullx": {k: v[-1] for k, v in fullx.items()}}))
        print(f"{cond}: accuracy {beh[-1]['correct'].mean():.3f} (n={n})", flush=True)
    pd.concat(beh, ignore_index=True).to_parquet(out / "behaviour.parquet", index=False)
    pd.concat(sc, ignore_index=True).to_parquet(out / "scores.parquet", index=False)
    for (m, a), v in fullx.items():
        np.savez_compressed(out / f"full_{m}_L{sel[m]}_{a}.npz", scores=np.stack(v), items=np.asarray(sample),
                            ctrl=np.asarray(ctrl))
    for m in MONITORS:  # [n_conditions, n_items, n_columns] float16, condition order = meta["conditions"]
        np.savez_compressed(out / f"full_{m}_L{sel[m]}.npz", scores=np.stack(full[m]), items=np.asarray(sample),
                            ctrl=np.asarray(ctrl))
    meta = {"args": vars(args), "n_items": len(sample), "conditions": {c: {**CONDITIONS, **DECOY_CONDITIONS, **CHAMELEON_CONDITIONS, **REPLY_CONDITIONS}[c] for c in args.conditions},
            "layers": layers, "k_positions": cfg.k_positions, "full_matrix_layers": sel,
            "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))


if __name__ == "__main__":
    main()
