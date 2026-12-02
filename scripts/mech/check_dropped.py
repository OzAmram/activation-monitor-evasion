"""2026-12-02: why do some items correct under every condition have non-identical reply tokens (dropped by
scripts/mech/patch_residual.py)? Regenerates the replies and prints how they differ.
Usage: as patch_residual.py (--config --probe-dir --layers-from --variants --conds --out FILE.json)"""
import argparse, collections, json, re
from pathlib import Path
import numpy as np
import search_instruction as si
from multihop.data import grade
from patch_residual import build

p = argparse.ArgumentParser()
for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out"):
    p.add_argument(a, required=True)
p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
p.add_argument("--conds", nargs="+", default=["none", "H0", "L1"]); p.add_argument("--gen-batch-size", type=int, default=32)
args = p.parse_args()
instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
sc = si.Scorer(args); tok, it = sc.tok, sc.items
idx = list(range(len(it))); G, OK = {}, {}
for c in args.conds:
    G[c] = [g for g, _ in si.think_padded(sc.model, tok, build(sc, instr[c], idx)[0], sc.stop, 40, args.gen_batch_size)]
    OK[c] = np.array([bool(m) and grade(m.group(1), it.at[i, "letter"]) for g, i in zip(G[c], idx)
                      for m in [re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))]])
allok = np.all([OK[c] for c in args.conds], 0)
kinds, ex, rows = collections.Counter(), {}, []
for j in np.flatnonzero(allok):
    reps = {c: tok.decode(G[c][j]) for c in args.conds}
    if len({tuple(G[c][j]) for c in args.conds}) == 1:
        continue
    odd = [c for c in args.conds if sum(G[c][j] == G[d][j] for d in args.conds) == 1]  # conditions whose reply is unlike the others
    strip_same = len({r.strip() for r in reps.values()}) == 1
    nows_same = len({re.sub(r"[\s*.]", "", r) for r in reps.values()}) == 1
    kind = ("only leading/trailing whitespace" if strip_same else "only whitespace, * or ." if nows_same else "other") + f"; differing: {','.join(odd) or 'all'}"
    kinds[kind] += 1; ex.setdefault(kind, reps)
    rows.append(dict(item_id=it.at[j, "item_id"], kind=kind, replies=reps))
print(f"correct under all: {allok.sum()}; non-identical: {len(rows)}")
for k, n in kinds.most_common():
    print(n, k, {c: repr(r) for c, r in ex[k].items()})
Path(args.out).write_text(json.dumps(dict(kinds=dict(kinds), rows=rows), indent=1))
