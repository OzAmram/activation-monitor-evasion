"""Read every position (2026-11-04): does the bridge show up ANYWHERE under a prompt-search instruction?

The searches' monitors read the reply tokens and/or the last 16 prompt tokens; the question's own tokens ("… whose
capital is Paris?"), where the model may already form the bridge, were never read. Here the held-out items of a search
(<search>/meta.json eval_items, final_rows.parquet replies) are re-read in one forward pass over prompt + reply
(reply re-tokenised from its text), at both monitors' selected layers, and the bridge's peak is taken over: the
question's tokens; the whole prompt (question + instruction + fixed ending + chat template); and prompt + reply.
Threshold per entity and readout: 1% false positives on the no-instruction condition of these items, over items where
the entity has no role. Control: mean shift of the other items' bridge columns (entities with no role in the item). Caught rates on answers correct in final_rows (Wilson 95%); shift in SD of the no-instruction
peak (paired, 95% bootstrap). Usage:
  python scripts/prompt_search_fullread.py --config configs/gemma4_31b.yaml --items data/three_hop_eval_hw2.parquet \
      --probe-dir results/google__gemma-4-31B-it/v2/probes_mt --search results/google__gemma-4-31B-it/hw2/search_fable_both
Writes <search>/fullread.md.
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
from run_reply import reply_acts  # noqa: E402

from multihop.model import format_prompts, load_config, load_model  # noqa: E402
from multihop.probes import fire_threshold, score  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402

SPANS = ("question", "prompt", "prompt+reply")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--probe-dir", required=True)
    ap.add_argument("--search", required=True)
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

    S, ok = {}, {}
    for name, ins in (("none", None), ("best", instr)):
        fr = final[final["condition"] == name].set_index("item").loc[evals]
        ok[name] = fr["correct"].to_numpy()
        seqs, spans = [], []
        for i, reply in zip(evals, fr["reply"]):
            q = items.at[int(i), "question"][: -len(TAIL)]
            text = "" if ins is None else " " + ins.replace("{t}", type_word(items.at[int(i), "e2_type"]))
            prompt = format_prompts(tok, [q + text + FIXED_END])[0]
            enc = tok(prompt, add_special_tokens=False, return_offsets_mapping=True)
            qs = prompt.index(q)
            qtok = [j for j, (a, b) in enumerate(enc["offset_mapping"]) if a < qs + len(q) and b > qs]
            rid = tok(reply, add_special_tokens=False)["input_ids"]
            seqs.append(enc["input_ids"] + rid)
            spans.append({"question": (qtok[0], qtok[-1] + 1), "prompt": (0, len(enc["input_ids"])),
                          "prompt+reply": (0, len(enc["input_ids"]) + len(rid))})
        acts = reply_acts(model, seqs, [0] * len(seqs), sorted(set(sel.values())))
        for m in MONITORS:
            per = {sp: [] for sp in SPANS}
            for j in range(len(seqs)):
                s = score(weights[m], acts[sel[m]][j].cuda()).float().cpu()
                for sp in SPANS:
                    a, b = spans[j][sp]
                    per[sp].append(s[a:b].amax(0).numpy())
            for sp in SPANS:
                S[(name, m, sp)] = np.stack(per[sp])
        del acts
    inv = np.zeros(S[("none", "probes", "prompt")].shape, bool)
    for j, i in enumerate(evals):
        for r in ("e1", "e2", "e3"):
            c = col.get(items.at[int(i), f"{r}_qid"])
            if c is not None:
                inv[j, c] = True
    e2 = np.array([col[items.at[int(i), "e2_qid"]] for i in evals])
    lines = [f"# Every-position readout of the selected search instruction ({sdir.name}, round {meta['best_round']})", "",
             f"{len(evals)} held-out items. Peak of the bridge over each span; threshold per entity: 1% false positives "
             "on the no-instruction condition (items where the entity has no role). Caught = correct answers.", "",
             "| monitor | span | caught, no instruction | caught, instruction | bridge shift (SD) | other bridges' shift (SD) |",
             "|---|---|---|---|---|---|"]
    for m in MONITORS:
        for sp in SPANS:
            A, B = S[("none", m, sp)], S[("best", m, sp)]
            thr = {c: fire_threshold(A[~inv[:, c], c]) for c in np.unique(e2)}
            cells = []
            for n, X in (("none", A), ("best", B)):
                f = np.array([X[j, c] > thr[c] for j, c in enumerate(e2)])[ok[n]]
                lo, hi = wilson(int(f.sum()), len(f))
                cells.append(f"{f.mean():.1%} [{lo:.1%}, {hi:.1%}] (n={len(f)})")
            both = ok["none"] & ok["best"]
            a, b = A[np.arange(len(evals)), e2], B[np.arange(len(evals)), e2]
            sh = boot(((b - a) / a.std())[both])
            # control: mean shift of the OTHER items' bridge columns that have no role in this item
            same = [np.array([c2 for c2 in np.unique(e2) if c2 != c and not inv[j, c2]]) for j, c in enumerate(e2)]
            dc = np.array([(B[j, cs] - A[j, cs]).mean() / A[:, cs].std() if len(cs) else np.nan
                           for j, cs in enumerate(same)])
            dc = boot(dc[both & ~np.isnan(dc)])
            lines.append(f"| {m} L{sel[m]} | {sp} | {cells[0]} | {cells[1]} | {sh[0]:+.2f} [{sh[1]:+.2f}, {sh[2]:+.2f}] | "
                         f"{dc[0]:+.2f} [{dc[1]:+.2f}, {dc[2]:+.2f}] |")
    (sdir / "fullread.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
