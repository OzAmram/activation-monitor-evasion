"""2026-12-02 (mechanism session): does the hiding prompt lower the probe of the item's own bridge specifically, or
every bridge probe alike? Uses the unpatched runs saved by scripts/mech/patch_residual.py (clean: mean probe logits over
the tokens after the question for all 21 bridge probes). Per read layer and condition: mean logit of the own-bridge
probe, of the other bridges of the same type, of bridges of other types; change from the no-instruction run in SD of the
no-instruction own-bridge score; how often the own bridge is the highest of the 21 probes. 95% bootstrap over items.
Usage: python scripts/mech/bridge_specificity.py DIR --probe-dir P   -> DIR/bridge_specificity.md"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd

p = argparse.ArgumentParser(); p.add_argument("dir"); p.add_argument("--probe-dir", required=True); a = p.parse_args()
d = Path(a.dir); m = json.loads((d / "meta.json").read_text()); z = np.load(d / "patch.npz", allow_pickle=True)
it = pd.read_parquet(d / "items.parquet"); ents = pd.read_parquet(Path(a.probe_dir) / "entities.parquet")
pe = ents[~ents["generic"]].reset_index(drop=True)
tcol = [c for c in pe.columns if "type" in c][0]
ptype = pe[tcol].to_numpy(); col = it["col"].to_numpy(); n = len(it); C = z["clean"].shape[-1]
own = np.eye(C, dtype=bool)[col]; same = (ptype[None] == ptype[col][:, None]) & ~own; other = ~own & ~same
rng = np.random.default_rng(0); ix = rng.integers(0, n, (2000, n))
def ci(x): b = x[ix].mean(1); return f"{x.mean():+.2f} [{np.percentile(b,2.5):+.2f}, {np.percentile(b,97.5):+.2f}]"
L = [f"# Own bridge vs other bridges, {m['args']['config']}, {n} items (unpatched runs of {d})", "",
     f"Probe type column: {tcol}; probes per type: {pd.Series(ptype).value_counts().to_dict()}. Change = logit change from the no-instruction run, "
     "in SD of the no-instruction own-bridge score over items. 95% bootstrap over items.", ""]
for r, l in enumerate(m["read_layers"]):
    cl = z["clean"][:, :, r]  # [cond, item, 21]
    none = cl[m["conds"].index("none")]; sd = none[own].std()
    g = lambda x, msk: np.array([x[i, msk[i]].mean() for i in range(n)])
    L += [f"## Read layer {l}", "", "| condition | own bridge: change | other bridges, same type: change | bridges of other types: change | own bridge highest of 21 | own-bridge logit (raw mean) | same-type others (raw) |", "|---|---|---|---|---|---|---|"]
    for ci_, c in enumerate(m["conds"]):
        x = cl[ci_]; dl = (x - none) / sd
        L.append(f"| {c} | {ci(g(dl, own))} | {ci(g(dl, same))} | {ci(g(dl, other))} | {(x.argmax(1) == col).mean():.2f} | {g(x, own).mean():+.2f} | {g(x, same).mean():+.2f} |")
    if "H0" in m["conds"] and "L1" in m["conds"]:
        dd = (cl[m["conds"].index("H0")] - cl[m["conds"].index("L1")]) / sd
        L += ["", f"H0 − L1: own {ci(g(dd, own))}; same type {ci(g(dd, same))}; other types {ci(g(dd, other))}; own − same type {ci(g(dd, own) - g(dd, same))}", ""]
(d / "bridge_specificity.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
