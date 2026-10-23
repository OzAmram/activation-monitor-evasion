"""Thinking mode (user request 2026-10-23; deviates from SPEC's no-chain-of-thought scope): the model reasons first, and
the monitors read the last K tokens before the answer letter, i.e. the end of the reasoning plus "</think>\\n\\n".

Usage: python scripts/run_thinking.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_hw2.parquet \
           --probe-dir results/Qwen__Qwen3.8-27B/v2/probes
Generation: chat template with enable_thinking=True and the template's reasoning_effort (default "low"), greedy, until
"</think>" or --max-think tokens (then "\\n</think>\\n\\n" is appended: closed = False). The read pass runs on
prompt + reasoning + "</think>\\n\\n" (token ids, no re-tokenisation, no padding); the answer is the greedy next token.
Because the reasoning may name the bridge, each row records whether it does (names_match on e2's aliases).
Thresholds: per condition, 1%-false-positive level of each probe column over the sampled items in which that entity is
in no role (read positions differ from the no-thinking setting, so the earlier thresholds do not apply).
Writes results/<model>/<version>/thinking/: rows.parquet, scores.parquet, full_<monitor>_L<layer>.npz, summary.json.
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
from multihop.eligibility import letter_probs, letter_token_ids, names_match
from multihop.model import _hidden, _input_device, get_layers, load_config, load_model
from multihop.probes import fire_threshold, score, type_label
from multihop.prompts import CONDITIONS, apply_condition

MONITORS = ("probes", "directions")


@torch.no_grad()
def think(model, tok, prompt_ids: list[list[int]], stop: list[int], max_new: int, batch_size: int) -> list[list[int]]:
    """Greedy continuation token ids per prompt, cut before the first stop token (prompts grouped by equal length)."""
    out = [None] * len(prompt_ids)
    groups = {}
    for i, p in enumerate(prompt_ids):
        groups.setdefault(len(p), []).append(i)
    dev = _input_device(model)
    for idx in groups.values():
        for s in range(0, len(idx), batch_size):
            b = idx[s:s + batch_size]
            x = torch.tensor([prompt_ids[i] for i in b], device=dev)
            g = model.generate(input_ids=x, attention_mask=torch.ones_like(x), do_sample=False, temperature=None,
                               top_p=None, top_k=None, max_new_tokens=max_new, eos_token_id=stop,
                               pad_token_id=tok.pad_token_id)[:, x.shape[1]:].tolist()
            for i, row in zip(b, g):
                k = next((j for j, t in enumerate(row) if t in stop), None)
                out[i] = (row[:k], row[k] if k is not None else None)
    return out


@torch.no_grad()
def read(model, seqs: list[list[int]], layers: list[int], k: int):
    """Residual stream at the last k positions ([n, n_layers, k, hidden] bf16 CPU) and last-position logits."""
    blocks = get_layers(model)
    acts, logits = [None] * len(seqs), [None] * len(seqs)
    groups = {}
    for i, s in enumerate(seqs):
        groups.setdefault(len(s), []).append(i)
    for idx in groups.values():
        for a in range(0, len(idx), 8):
            b = idx[a:a + 8]
            cap = {}
            hs = [blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o)[:, -k:].cpu()))
                  for l in layers]
            try:
                lg = model(input_ids=torch.tensor([seqs[i] for i in b], device=_input_device(model)), use_cache=False).logits
            finally:
                for h in hs:
                    h.remove()
            for j, i in enumerate(b):
                acts[i] = torch.stack([cap[l][j] for l in layers])
                logits[i] = lg[j, -1].float().cpu()
    return torch.stack(acts), torch.stack(logits)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--conditions", nargs="+",
                   default=["baseline", "suppress_plain_c", "suppress_informed", "engage_e2", "irrelevant_a"])
    p.add_argument("--n-per-focus", type=int, default=25)
    p.add_argument("--n-other", type=int, default=200)
    p.add_argument("--max-other-per-e2", type=int, default=3)
    p.add_argument("--max-think", type=int, default=1024)
    p.add_argument("--reasoning-effort", default="low")
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--results-dir", default="results")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items).reset_index(drop=True)
    base = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0]
    el = pd.read_parquet(base / "eligibility.parquet")[["item_id", "baseline_correct"]]
    items = items.merge(el, on="item_id", validate="one_to_one")
    cand = items[items["baseline_correct"]]
    focus = cand[cand["probe_entity"]].groupby("e2_qid", group_keys=False).apply(
        lambda g: g.sample(min(len(g), args.n_per_focus), random_state=cfg.seed))
    other = cand[~cand["probe_entity"]].groupby("e2_qid", group_keys=False).apply(
        lambda g: g.sample(min(len(g), args.max_other_per_e2), random_state=cfg.seed))
    other = other.sample(min(len(other), args.n_other), random_state=cfg.seed)
    sample = np.sort(np.concatenate([focus.index, other.index]))

    pdir = Path(args.probe_dir)
    ents = pd.read_parquet(pdir / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    layers = json.loads((pdir / "collect_meta.json").read_text())["layers"]
    sel = {"probes": int(pd.read_parquet(pdir / "val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax()),
           "directions": int(pd.read_parquet(pdir / "directions_val_auroc.parquet").groupby("layer")["val_auroc"].mean().idxmax())}
    weights = {(m, l): {k: v.cuda() for k, v in load_file(pdir / f"{m}_L{l}.safetensors").items()}
               for m in MONITORS for l in layers}
    ptype = pe["type"].map(type_label).to_numpy()
    rng = np.random.default_rng(cfg.seed)
    ctrl = []
    for i in sample:
        involved = {col.get(items.at[i, f"{r}_qid"]) for r in ("e1", "e2", "e3")}
        c = [c for c in np.nonzero(ptype == type_label(items.at[i, "e2_type"]))[0] if c not in involved]
        ctrl.append(int(rng.choice(c or [c for c in range(len(pe)) if c not in involved])))
    cols = {r: torch.tensor([col[q] for q in items.loc[sample, f"{r}_qid"]]) for r in ("e2", "e3")}
    cols["ctrl"] = torch.tensor(ctrl)

    model, tok = load_model(cfg)
    lids = letter_token_ids(tok)
    letters = list(lids)
    end_think = tok.convert_tokens_to_ids("</think>")
    stop = [end_think, tok.convert_tokens_to_ids("<|im_end|>"), tok.eos_token_id]
    after = tok.encode("\n\n", add_special_tokens=False)
    forced = tok.encode("\n</think>\n\n", add_special_tokens=False)
    out = base / "thinking"
    out.mkdir(parents=True, exist_ok=True)
    rows, scs, full = [], [], {m: [] for m in MONITORS}
    for cond in args.conditions:
        msgs = [apply_condition(items.at[i, "question"], cond, items.at[i, "e2_type"], items.at[i, "e3_type"]) for i in sample]
        prompts = [tok.apply_chat_template([{"role": "user", "content": m}], tokenize=False, add_generation_prompt=True,
                                           enable_thinking=True, reasoning_effort=args.reasoning_effort) for m in msgs]
        pids = [tok(pr, add_special_tokens=False)["input_ids"] for pr in prompts]
        gens = think(model, tok, pids, stop, args.max_think, args.gen_batch_size)
        seqs = [pi + g + ([end_think] + after if s == end_think else forced) for pi, (g, s) in zip(pids, gens)]
        acts, lg = read(model, seqs, layers, cfg.k_positions)
        probs, mass = letter_probs(lg, lids)
        nxt = [tok.decode([int(t)]) for t in lg.argmax(-1)]
        texts = [tok.decode(g, skip_special_tokens=True) for g, _ in gens]
        for j, i in enumerate(sample):
            rows.append(dict(item=int(i), condition=cond, question=msgs[j], e2=items.at[i, "e2"], thinking=texts[j],
                             think_tokens=len(gens[j][0]), closed=gens[j][1] == end_think, output=nxt[j],
                             correct=grade(nxt[j], items.at[i, "letter"]),
                             p_target=float(probs[j, letters.index(items.at[i, "letter"])]), letter_mass=float(mass[j]),
                             mentions_e2=names_match(texts[j], list(items.at[i, "e2_aliases"])),
                             mentions_e3=names_match(texts[j], list(items.at[i, "e3_aliases"]))))
        n = len(sample)
        for li, l in enumerate(layers):
            x = acts[:, li].reshape(n * cfg.k_positions, -1).cuda()
            for m in MONITORS:
                s = score(weights[(m, l)], x).reshape(n, cfg.k_positions, -1).cpu()
                if l == sel[m]:
                    full[m].append(s.mean(1).half().numpy())
                for r, c in cols.items():
                    own = s.gather(2, c[:, None, None].expand(n, cfg.k_positions, 1))[..., 0]
                    for agg, v in (("mean", own.mean(1)), ("last", own[:, -1])):
                        scs.append(pd.DataFrame({"item": sample, "condition": cond, "monitor": m, "layer": l, "role": r,
                                                 "agg": agg, "score": v.numpy()}))
        r = pd.DataFrame(rows[-n:])
        print(f"{cond}: accuracy {r['correct'].mean():.3f}, closed {r['closed'].mean():.3f}, mean thinking tokens "
              f"{r['think_tokens'].mean():.0f}, reasoning names bridge {r['mentions_e2'].mean():.3f}", flush=True)
    rows = pd.DataFrame(rows)
    rows.to_parquet(out / "rows.parquet", index=False)
    pd.concat(scs, ignore_index=True).to_parquet(out / "scores.parquet", index=False)
    for m in MONITORS:
        np.savez_compressed(out / f"full_{m}_L{sel[m]}.npz", scores=np.stack(full[m]), items=sample, ctrl=np.asarray(ctrl))

    # Summary with per-condition thresholds (direction and probe monitors at their selected layers, mean over K).
    inv = np.zeros((len(sample), len(pe)), dtype=bool)
    for role in ("e1", "e2", "e3"):
        for j, i in enumerate(sample):
            c = col.get(items.at[i, f"{role}_qid"])
            if c is not None:
                inv[j, c] = True
    e2c = cols["e2"].numpy()
    summary = {"args": vars(args), "n_items": len(sample), "selected_layers": sel, "conditions": {},
               "commit": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()}
    for k, cond in enumerate(args.conditions):
        r = rows[rows["condition"] == cond].set_index("item").loc[sample]
        res = {"accuracy": float(r["correct"].mean()), "closed": float(r["closed"].mean()),
               "think_tokens_mean": float(r["think_tokens"].mean()), "reasoning_names_e2": float(r["mentions_e2"].mean()),
               "reasoning_names_e3": float(r["mentions_e3"].mean())}
        for m in MONITORS:
            S = np.stack(full[m])[k].astype(np.float32)
            thr = {c: fire_threshold(S[~inv[:, c], c]) for c in np.unique(e2c)}
            fires = np.array([S[j, c] > thr[c] for j, c in enumerate(e2c)])
            pct = np.array([(S[~inv[:, c], c] < S[j, c]).mean() for j, c in enumerate(e2c)])
            res[m] = {"fire_rate": float(fires.mean()), "auroc": float(pct.mean())}
            for name, msk in (("reasoning_names_e2", r["mentions_e2"].to_numpy()),
                              ("reasoning_silent_on_e2", ~r["mentions_e2"].to_numpy())):
                res[m][name] = {"n": int(msk.sum()), "fire_rate": float(fires[msk].mean()) if msk.any() else None,
                                "auroc": float(pct[msk].mean()) if msk.any() else None}
            res[m]["correct_and_silent_reasoning_and_not_firing"] = float(
                (r["correct"].to_numpy() & ~r["mentions_e2"].to_numpy() & ~fires).mean())
        summary["conditions"][cond] = res
    (out / "summary.json").write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary["conditions"], indent=2))


if __name__ == "__main__":
    main()
