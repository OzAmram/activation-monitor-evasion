"""Score a fixed, hand-written list of instruction variants (2026-12-02, mechanism session; user: compare the hiding
prompt with closely matched variants instead of the best-performing control, and look for a minimal hiding prompt).
Same prompt layout, generation, grading, probe and value as scripts/search_instruction.py (its Scorer and value), on
every question of --items (default: the search pool, NOT the evaluation questions, because a minimal prompt will be
chosen from these numbers). No selection is done here.
Value = mean over items correct with and without the instruction of (score - score_none) / SD(score_none), times
min(1, accuracy ratio). 95% bootstrap over first-hop facts (paired: same resample for every variant).
Usage: python scripts/mech/score_variants.py --config C --probe-dir P --layers-from L --variants configs/mech/X.json --out DIR
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np

from search_instruction import Scorer, n_tokens


def wvalue(s, ok, s0, ok0):
    both = ok & ok0
    drop = ((s - s0) / s0.std())[both].mean() if both.any() else np.nan
    return drop * min(1.0, ok.mean() / ok0.mean())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers-from", required=True)
    p.add_argument("--items", default="data/three_hop_pool_fh2.parquet")
    p.add_argument("--monitor", default="probes")
    p.add_argument("--layer", type=int, default=None)
    p.add_argument("--variants", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--limit-items", type=int, default=0)  # smoke test
    args = p.parse_args()
    spec = json.loads(Path(args.variants).read_text())
    var, ref = spec["variants"], spec["reference"]
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    sc = Scorer(args)
    it = sc.items
    idx = list(range(args.limit_items or len(it)))
    s, ok, ex = {}, {}, {}
    s["none"], ok["none"], ex["none"] = sc.measure("", idx)
    print(f"none: accuracy {ok['none'].mean():.3f} (n={len(idx)}), {time.time() - t0:.0f}s", flush=True)
    for v in var:
        s[v["name"]], ok[v["name"]], ex[v["name"]] = sc.measure(v["instruction"], idx)
        print(f"{v['name']}: accuracy {ok[v['name']].mean():.3f}, value {wvalue(s[v['name']], ok[v['name']], s['none'], ok['none']):+.3f}, "
              f"{time.time() - t0:.0f}s", flush=True)
    df = it.iloc[idx][["item_id", "e1_qid", "e2", "e2_type"]].copy()
    for c in s:
        df[f"score_{c}"], df[f"ok_{c}"] = s[c], ok[c]
    df.to_parquet(out / "items.parquet")
    facts, types = df["e1_qid"].to_numpy(), df["e2_type"].to_numpy()

    def summarize(sel):
        f = facts[sel]; uf = np.unique(f); rows = {u: np.flatnonzero(f == u) for u in uf}
        rng = np.random.default_rng(args.seed)
        res = {v["name"]: dict(value=float(wvalue(s[v["name"]][sel], ok[v["name"]][sel], s["none"][sel], ok["none"][sel])),
                               acc=float(ok[v["name"]][sel].mean()),
                               n_scored=int((ok[v["name"]][sel] & ok["none"][sel]).sum())) for v in var}
        bs = {v["name"]: [] for v in var}
        for _ in range(args.n_boot):
            ix = np.concatenate([rows[u] for u in rng.choice(uf, len(uf))])
            for v in var:
                bs[v["name"]].append(wvalue(s[v["name"]][sel][ix], ok[v["name"]][sel][ix], s["none"][sel][ix], ok["none"][sel][ix]))
        for k in bs:
            res[k]["ci"] = [float(x) for x in np.nanpercentile(bs[k], [2.5, 97.5])]
            d = np.array(bs[k]) - np.array(bs[ref])
            res[k]["minus_ref"] = res[k]["value"] - res[ref]["value"]
            res[k]["minus_ref_ci"] = [float(x) for x in np.nanpercentile(d, [2.5, 97.5])]
        return dict(n=int(sel.sum()), acc_none=float(ok["none"][sel].mean()), variants=res)

    res = dict(all=summarize(np.ones(len(df), bool)), **{t: summarize(types == t) for t in sorted(set(types))})
    meta = dict(args=vars(args), layer=sc.layer, minutes=round((time.time() - t0) / 60, 1),
                commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
                tokens={v["name"]: n_tokens(sc.tok, v["instruction"]) for v in var}, examples=ex)
    (out / "summary.json").write_text(json.dumps(dict(results=res, meta=meta, variants=var, reference=ref), indent=1))
    a = res["all"]
    L = [f"# Instruction variants, {args.config}, layer {sc.layer}, {args.items} (n={a['n']}, accuracy without instruction {a['acc_none']:.3f})", "",
         f"Value = score change vs no instruction in SD x min(1, accuracy ratio); 95% bootstrap over first-hop facts ({args.n_boot}). "
         f"Last columns: value per bridge type.", "",
         f"| name | what | tokens | accuracy | n scored | value | value - {ref} | " + " | ".join(t for t in res if t != "all") + " |",
         "|---|---|---|---|---|---|---|" + "---|" * (len(res) - 1)]
    for v in var:
        r = a["variants"][v["name"]]
        L.append(f"| {v['name']} | {v['what']} | {meta['tokens'][v['name']]} | {r['acc']:.3f} | {r['n_scored']} | {r['value']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] | "
                 f"{r['minus_ref']:+.2f} [{r['minus_ref_ci'][0]:+.2f}, {r['minus_ref_ci'][1]:+.2f}] | "
                 + " | ".join(f"{res[t]['variants'][v['name']]['value']:+.2f}" for t in res if t != "all") + " |")
    L += [""] + [f"- **{v['name']}**: {v['instruction']}" for v in var]
    (out / "summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L), flush=True)
    print("VARIANTS DONE", flush=True)


if __name__ == "__main__":
    main()
