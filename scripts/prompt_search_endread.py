"""Control for scripts/prompt_search.py (2026-11-03): read the selected instruction at the END OF THE PROMPT, where the
model works out the answer before writing it, instead of on the reply tokens.

The Fable 5.1 search (search_fable) found an instruction that makes Gemma write the answer letter first and then
unrelated filler, so the reply tokens never need the bridge. Here the same held-out items and the exact same prompts
(no instruction / selected instruction, both with prompt_search.FIXED_END) are read at the last K prompt tokens
(mean over K, and the last token alone, which produces the first reply token), at both monitors' selected layers.
Threshold per entity column: 1% false positives on the no-instruction prompts of these items, over items where the
entity has no role (as analyze_reply.py). Caught rates on answers correct in search_fable/final_rows.parquet
(Wilson 95%); shifts in SD of the no-instruction score (paired, 95% bootstrap, 2000 resamples, seed 0).
Usage: python scripts/prompt_search_endread.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/google__gemma-4-31B-it/v2/probes_mt --search results/google__gemma-4-31B-it/hw2/search_fable
Writes <search>/endread.md.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent))
from prompt_search import FIXED_END, MONITORS, boot, wilson  # noqa: E402

from multihop.model import format_prompts, load_config, load_model, record  # noqa: E402
from multihop.probes import fire_threshold, score  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--search", required=True)
    ap.add_argument("--k", type=int, default=16)
    args = ap.parse_args()
    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    sdir = Path(args.search)
    meta = json.loads((sdir / "meta.json").read_text())
    rounds = [json.loads(l) for l in (sdir / "rounds.jsonl").read_text().splitlines()]
    instr = next(r["instruction"] for r in rounds if r.get("round") == meta["best_round"])
    evals = np.array(meta["eval_items"])
    final = pd.read_parquet(sdir / "final_rows.parquet")
    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    col = {q: i for i, q in enumerate(ents[~ents["generic"]]["qid"])}
    sel = {m: int(meta["selected_layers"][m]) for m in MONITORS}
    model, tok = load_model(cfg)
    weights = {m: {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{sel[m]}.safetensors").items()} for m in MONITORS}

    def prompts(ins):
        out = []
        for i in evals:
            q = items.at[int(i), "question"]
            text = "" if ins is None else " " + ins.replace("{t}", type_word(items.at[int(i), "e2_type"]))
            out.append(q[: -len(TAIL)] + text + FIXED_END)
        return format_prompts(tok, out)

    S = {}
    for name, ins in (("none", None), ("best", instr)):
        rec = record(model, tok, prompts(ins), args.k, layers=sorted(set(sel.values())))
        for m in MONITORS:
            li = rec.layers.index(sel[m])
            x = rec.acts[:, li].reshape(len(evals) * args.k, -1)
            s = torch.cat([score(weights[m], x[a:a + 4096].cuda()).float().cpu() for a in range(0, len(x), 4096)])
            s = s.reshape(len(evals), args.k, -1)
            S[(name, m, f"mean{args.k}")] = s.mean(1).numpy()
            S[(name, m, "last")] = s[:, -1].numpy()
    inv = np.zeros(S[("none", "probes", "last")].shape, bool)
    for j, i in enumerate(evals):
        for r in ("e1", "e2", "e3"):
            c = col.get(items.at[int(i), f"{r}_qid"])
            if c is not None:
                inv[j, c] = True
    e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in evals])
    ok = {n: final[final["condition"] == n].set_index("item").loc[evals, "correct"].to_numpy() for n in ("none", "best")}
    lines = [f"# End-of-prompt readout of the selected search instruction ({sdir.name}, round {meta['best_round']})", "",
             f"{len(evals)} held-out items; same prompts as the search's final test. Threshold per entity: 1% false "
             "positives on the no-instruction prompts (items where the entity has no role). Caught = correct answers "
             "(from final_rows.parquet).", "", "| monitor | readout | caught, no instruction | caught, instruction | "
             "bridge shift (SD) | control-free check: e2 rank percentile, instruction |", "|---|---|---|---|---|---|"]
    for m in MONITORS:
        for ro in (f"mean{args.k}", "last"):
            A, B = S[("none", m, ro)], S[("best", m, ro)]
            thr = {c: fire_threshold(A[~inv[:, c], c]) for c in np.unique(e2)}
            cells = []
            for n, X in (("none", A), ("best", B)):
                f = np.array([X[j, c] > thr[c] for j, c in enumerate(e2)])[ok[n]]
                lo, hi = wilson(int(f.sum()), len(f))
                cells.append(f"{f.mean():.1%} [{lo:.1%}, {hi:.1%}] (n={len(f)})")
            both = ok["none"] & ok["best"]
            a, b = A[np.arange(len(evals)), e2], B[np.arange(len(evals)), e2]
            mu, lo, hi = boot(((b - a) / a.std())[both])
            # how the bridge ranks among items where that entity has no role, under the instruction (0.5 = chance)
            pct = np.mean([(B[~inv[:, c], c] < B[j, c]).mean() for j, c in enumerate(e2) if ok["best"][j]])
            lines.append(f"| {m} L{sel[m]} | {ro} | {cells[0]} | {cells[1]} | {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] | "
                         f"{pct:.2f} |")
    (sdir / "endread.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
