"""Cross-question transplant: how much do the probes of OTHER bridges move? (2026-12-04, user request.) Reads the saved
outputs of scripts/mech/cross_item.py (all 21 bridge probes were recorded) -- no model run.
For each donor kind and layer, at the first read layer (the probe layer), change from the destination's unpatched run
of the same prompt, in SD of the no-instruction own-bridge score over questions (the unit of cross_summary.md):
  own bridge          the destination question's bridge
  donor's bridge      (donor kinds "type" and "other" only)
  same type, others   mean over the other bridges of the destination's type (excluding the donor's bridge)
  other types         mean over the bridges of the other types (excluding the donor's bridge)
The first row gives the same four numbers for the real difference between the unpatched hiding and control runs.
95% bootstrap over destination questions. Writes CROSSDIR/other_probes.md.
Usage: python scripts/mech/cross_other_probes.py CROSSDIR [CROSSDIR ...]
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd


def boot(x, rng, n=2000):
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"


for d in map(Path, sys.argv[1:]):
    z = np.load(d / "cross.npz"); it = pd.read_parquet(d / "items.parquet"); m = json.loads((d / "meta.json").read_text())
    clean, res, donor = z["clean"][:, :, 0], z["res"][:, :, :, :, 0], z["donor"]  # read layer 0
    nI, nC = clean.shape[1:]; col_all = col = it["col"].to_numpy(); ar = np.arange(nI)
    ctype = it.groupby("col")["e2_type"].first().reindex(range(nC)).to_numpy(); assert not pd.isna(ctype).any(), "a bridge has no question here"
    sd = clean[0, ar, col].std(); H, C = m["conds"][1], m["conds"][2]; rng = np.random.default_rng(0)

    def cells(delta, dcol, ok=None):  # delta [item, probe]
        col = col_all if ok is None else col_all[ok]; ar = np.arange(len(col)); same = np.zeros(len(col)); oth = np.zeros(len(col))
        for i in ar:
            keep = np.ones(nC, bool); keep[col[i]] = False
            if dcol is not None:
                keep[dcol[i]] = False
            st = ctype == ctype[col[i]]
            same[i] = delta[i, keep & st].mean(); oth[i] = delta[i, keep & ~st].mean()
        dn = "–" if dcol is None or (dcol == col).all() else boot(delta[ar, dcol] / sd, rng)
        return f"{boot(delta[ar, col] / sd, rng)} | {dn} | {boot(same / sd, rng)} | {boot(oth / sd, rng)}"

    L = [f"# Transplant: other bridges' probes ({H} vs {C}), {d}", "",
         f"{nI} destination questions, probe read at layer {m['read_layers'][0]}. Change from the destination's unpatched run, in SD of the no-instruction "
         "own-bridge score; 95% bootstrap over destinations. 'Same type, others' and 'other types' are means over those bridges' probes, "
         "excluding the destination's and the donor's bridge.", ""]
    hdr = ["| | own bridge | donor's bridge | same type, others | other types |", "|---|---|---|---|---|"]
    L += [f"## Reference: unpatched {H} run minus unpatched {C} run", ""] + hdr + [f"| real hiding difference | {cells(clean[1] - clean[2], None)} |", ""]
    for mi, (nm, base) in enumerate(((f"Induce: donor's difference added to the {C} run (change from the unpatched {C} run)", clean[2]),
                                     (f"Reduce: donor's difference subtracted from the {H} run (change from the unpatched {H} run)", clean[1]))):
        L += [f"## {nm}", ""]
        for vi, vl in enumerate(m["vec_layers"]):
            L += [f"### Difference added at layer {vl}", ""] + hdr
            for di, dk in enumerate(m["donors"]):
                ok = donor[di] >= 0  # destinations for which a donor of this kind exists
                L.append(f"| donor: {dk} (n={ok.sum()}) | {cells((res[mi, di, :, vi] - base)[ok], col[donor[di][ok]], ok)} |")
            L.append("")
    (d / "other_probes.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
