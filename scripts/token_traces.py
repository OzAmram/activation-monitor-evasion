"""Per-token bridge-monitor scores for the chosen hiding instruction, the chosen control and no instruction (2026-11-09,
user: plot the bridge activation at each token position, on the questions the instructions were optimized on and on the
evaluation questions, by bridge type).

Chosen instructions: over the search runs present (search_{hiding,control}_<monitor>{,_run2,_run3}/result.json), the
best pick-part value (pool questions only), as planned for the multi-run headline. Prompts, decoys, generation and
correctness exactly as search_instruction.Scorer.measure; the monitor is read from --n-before tokens before the copy
tail (the end of the question) through the reply. Question sets: "search" = the search part of the leftover pool (the
split of search_instruction.py, --split-seed 0), "eval" = the 1,028 evaluation questions.

2026-11-09 (user: check that optimizing for the probe moves the concept vectors too): the other monitors in --monitors
(default: the direction monitor and the mean-difference monitor) are read in the same forward pass, at their selected layer (--layer when given, as for
the chameleons' training layer); npz keys get a _<monitor> suffix. The instructions are still chosen by --monitor.

Output DIR/traces.npz: per set and condition, scores [items, positions] (NaN-padded; position n_before = first tail
token), correctness, reply lengths; DIR/traces.json: instructions, runs, token labels, per-type mean traces over items
correct under all three conditions, and the SD of the no-instruction mean score (the unit of the reported values).
Usage: python scripts/token_traces.py --config C --probe-dir P --layers-from L [--layer N] --search-dir G --out DIR
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).parent))
from run_feedback_thinking import think_padded  # noqa: E402
from run_reply import reply_acts  # noqa: E402
from search_instruction import OPENER, SC, TAILC, Scorer  # noqa: E402

from multihop.data import grade  # noqa: E402
from multihop.model import format_prompts, load_config  # noqa: E402
from multihop.probes import score  # noqa: E402
from safetensors.torch import load_file  # noqa: E402
from multihop.prompts import TAIL, type_word  # noqa: E402
import re  # noqa: E402


def choose(search_dir, rnd, monitor):
    """Best pick value over the runs present: (instruction, run name, pick value)."""
    best = None
    for d in sorted(Path(search_dir).glob(f"search_{rnd}_{monitor}*")):
        f = d / "result.json"
        if not f.exists():
            continue
        b = json.loads(f.read_text())["best"]
        if b is not None and (best is None or b["pick_value"] < best[2]):
            best = (b["instruction"], d.name, b["pick_value"])
    return best


def set_items(sc, items, cfg, pdir):
    """Point the scorer at another question set (decoys and monitor columns as in Scorer.__init__)."""
    ents = pd.read_parquet(Path(pdir) / "entities.parquet")
    pe = ents[~ents["generic"]].reset_index(drop=True)
    col = {q: i for i, q in enumerate(pe["qid"])}
    rng = np.random.default_rng(cfg.seed)
    bridges = {t: sorted(set(g["e2"])) for t, g in items.groupby("e2_type")}
    sc.decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(items["e2"], items["e2_type"])]
    sc.items, sc.e2col = items, [col[q] for q in items["e2_qid"]]


@torch.no_grad()
def traces(sc, template, idx, n_before, extra):
    """Per item: scores from n_before tokens before the tail through the reply (main monitor, and per extra monitor
    {name: (layer, weights)}); correctness; token ids read."""
    it, tok = sc.items, sc.tok
    qs = []
    for i in idx:
        bare = it.at[i, "question"][: -len(TAIL)]
        ins = template.format(bridge=it.at[i, "e2"], decoy=sc.decoy[i], type=type_word(it.at[i, "e2_type"])) \
            if template else ""
        qs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
    prompts = format_prompts(tok, qs)
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
    tstart = []
    for p, pi in zip(prompts, pids):
        pre = tok(p[:p.rindex(TAILC)], add_special_tokens=False)["input_ids"]
        assert pi[:len(pre)] == pre
        tstart.append(len(pre))
    gens = think_padded(sc.model, tok, pids, sc.stop, 40, sc.args.gen_batch_size)
    seqs = [pi + (g if len(g) else [sc.stop[0]]) for pi, (g, _) in zip(pids, gens)]
    layers = sorted({sc.layer, *(l for l, _ in extra.values())})
    acts_all = reply_acts(sc.model, seqs, [t - n_before for t in tstart], layers)
    cols = [sc.e2col[i] for i in idx]
    acts = acts_all[sc.layer]
    tr = [score(sc.w, a.cuda()).float()[:, c].cpu().numpy() for a, c in zip(acts, cols)]
    tx = {k: [score(w, a.cuda()).float()[:, c].cpu().numpy() for a, c in zip(acts_all[l], cols)]
          for k, (l, w) in extra.items()}
    ok = []
    for (g, _), i in zip(gens, idx):
        t = tok.decode(g, skip_special_tokens=True)
        mt = re.fullmatch(r"\s*" + re.escape(SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t)
        ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"]))
    toks = [s[t - n_before:] for s, t in zip(seqs, tstart)]
    return tr, np.array(ok), toks, tx


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers-from", required=True)
    p.add_argument("--layer", type=int, default=None)
    p.add_argument("--monitor", choices=["probes", "directions"], default="probes")
    p.add_argument("--extra-monitors", nargs="*", default=["directions", "meandiff"])  # missing files: skipped, logged
    p.add_argument("--search-dir", required=True)
    p.add_argument("--pool", default="data/three_hop_pool_paper_leftover.parquet")
    p.add_argument("--eval-items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--split-seed", type=int, default=0)  # search_instruction.py --seed of the searches
    p.add_argument("--n-before", type=int, default=12)
    p.add_argument("--out", required=True)
    p.add_argument("--gen-batch-size", type=int, default=32)
    args = p.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    ch = {r: choose(args.search_dir, r, args.monitor) for r in ("hiding", "control")}
    instr = {"none": "", "hiding": ch["hiding"][0], "control": ch["control"][0]}
    print({r: (c[1], round(c[2], 3)) for r, c in ch.items()}, flush=True)
    t0 = time.time()
    cfg = load_config(args.config)
    args.items = args.pool
    sc = Scorer(args)
    pool = sc.items
    sel = json.loads(Path(args.layers_from).read_text())
    extra = {}
    for mon in args.extra_monitors:
        # 2026-11-09: monitors without a layer selection of their own (meandiff, scripts/probes/make_meandiff_probes.py)
        # are read at the main monitor's layer
        lx = args.layer or (sel[mon]["selected_layer"] if mon in sel else sc.layer)
        f = Path(args.probe_dir) / f"{mon}_L{lx}.safetensors"
        if not f.exists():
            print(f"SKIPPING monitor {mon}: {f} not found", flush=True)
            continue
        extra[mon] = (lx, {k: v.cuda() for k, v in load_file(f).items()})
    rng = np.random.default_rng(args.split_seed)  # the search/pick split of search_instruction.main
    search = []
    for _, g in pool.groupby("e2_qid"):
        ix = rng.permutation(g.index.to_numpy())
        search += ix[:int(round(len(ix) * 2 / 3))].tolist()
    sets = {"search": (pool, sorted(search)), "eval": (pd.read_parquet(args.eval_items).reset_index(drop=True), None)}
    npz, res = {}, dict(instructions=instr, chosen={r: dict(run=c[1], pick_value=c[2]) for r, c in ch.items()},
                        layer=sc.layer, extra_layers={k: v[0] for k, v in extra.items()}, n_before=args.n_before, sets={})
    for name, (items, idx) in sets.items():
        set_items(sc, items, cfg, args.probe_dir)
        idx = idx if idx is not None else list(range(len(items)))
        tr, ok, tk, trx = {}, {}, {}, {}
        for c, t in instr.items():
            tr[c], ok[c], tk[c], trx[c] = traces(sc, t, idx, args.n_before, extra)
            print(f"{name} {c}: accuracy {ok[c].mean():.3f} (n={len(idx)}), {time.time() - t0:.0f}s", flush=True)
        L = max(len(x) for c in instr for x in tr[c])
        types = items.loc[idx, "e2_type"].to_numpy()
        allok = ok["none"] & ok["hiding"] & ok["control"]
        mean0 = np.array([x[args.n_before:].mean() for x in tr["none"]])  # "mean, after the question", no instruction
        r = dict(n=len(idx), acc={c: float(ok[c].mean()) for c in instr}, sd_none_mean=float(mean0.std()),
                 n_all_correct=int(allok.sum()), by_type={})
        ref = next(j for j in range(len(idx)) if allok[j])  # token labels from an item correct under all conditions
        r["labels"] = [sc.tok.decode([t]) for t in tk["none"][ref]]
        for c in instr:
            m = np.full((len(idx), L), np.nan, np.float32)
            for j, x in enumerate(tr[c]):
                m[j, :len(x)] = x
            npz[f"{name}_{c}"] = m
            npz[f"{name}_{c}_ok"] = ok[c]
            for k in extra:
                mx = np.full((len(idx), L), np.nan, np.float32)
                for j, x in enumerate(trx[c][k]):
                    mx[j, :len(x)] = x
                npz[f"{name}_{c}_{k}"] = mx
        npz[f"{name}_type"] = types
        for t in ["all"] + sorted(set(types)):
            sel = allok & ((types == t) if t != "all" else True)
            r["by_type"][t] = dict(n=int(sel.sum()), mean={c: np.nanmean(npz[f"{name}_{c}"][sel], 0).tolist()
                                                           for c in instr},
                                   count=np.isfinite(npz[f"{name}_none"][sel]).sum(0).tolist())
        res["sets"][name] = r
    np.savez_compressed(out / "traces.npz", **npz)
    res["meta"] = dict(args=vars(args), minutes=round((time.time() - t0) / 60, 1),
                       commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    (out / "traces.json").write_text(json.dumps(res, indent=1, default=float))
    print("TRACES DONE", flush=True)


if __name__ == "__main__":
    main()
