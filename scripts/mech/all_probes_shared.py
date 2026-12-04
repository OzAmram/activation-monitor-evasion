"""Does the fall of other bridges' probes under the hiding prompt run along one direction the probes share? (2026-12-04,
mechanism session.) No model run: uses the saved scores of scripts/mech/all_probe_scores.py and the probe weights.

A probe score is linear in the (standardised) activation, score_k = w_k . z + b_k, and so is the mean over tokens. For any
direction that is a combination of the probe weight vectors, its component in the mean activation can be computed from the
21 saved scores, and removing it from the activation changes every score by a known amount. Two removals:
  common: the mean of the 21 unit-length probe weight vectors (one direction)
  types:  the three per-type means of the unit-length weight vectors (three directions)
The table of all_probe_scores.py is then recomputed (units: SD of the no-instruction own-bridge score after the removal;
95% bootstrap over first-hop facts, questions correct under all three conditions).
Note: removing the mean direction forces the weighted mean of all 21 scores to stay fixed, so the other probes' average
change is close to zero by construction; the informative numbers are what is left of the own-bridge change and the
root mean square change of the other probes (which is not forced).
Writes DIR/shared.md and DIR/shared.json for each DIR; with --html, one page fragment with all models.
Usage: python scripts/mech/all_probes_shared.py [--html OUT.html] DIR [DIR ...]
"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd
from multihop.model import load_config
from safetensors.numpy import load_file

ROWS = (("hiding − none", 1, 0), ("control − none", 2, 0), ("hiding − control", 1, 2))


def tables(S, col, ctype, use, facts, drop=None):
    nC = S.shape[2]; ar = np.arange(S.shape[1])
    sd = S[0, ar, col].std()
    own = S[:, ar, col]; same = np.zeros_like(own); oth = np.zeros_like(own)
    for i in ar:
        st = ctype == ctype[col[i]]; keep = np.ones(nC, bool); keep[col[i]] = False
        if drop is not None:
            keep[drop[i]] = False  # the decoy is of the same type
        same[:, i] = S[:, i, keep & st].mean(1); oth[:, i] = S[:, i, ~st].mean(1)
    uf, inv = np.unique(facts[use], return_inverse=True); rng = np.random.default_rng(0)
    groups = [np.flatnonzero(inv == f) for f in range(len(uf))]
    draws = [np.concatenate([groups[f] for f in rng.integers(0, len(uf), len(uf))]) for _ in range(2000)]
    out = {}
    for nm, a, b in ROWS:
        cells = []
        for x in (own, same, oth):
            v = ((x[a] - x[b]) / sd)[use]; bs = [v[d].mean() for d in draws]
            cells.append((float(v.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))))
        out[nm] = cells
    lev = [(float(x[0].mean()), float(x[0].std())) for x in (own, same, oth)]
    # size of the other 20 probes' changes without averaging over probes (so opposite changes cannot cancel):
    # root mean square over questions and other probes of the hiding - control change, in the same SD units
    dlt = (S[1] - S[2])[use] / sd; m = np.ones_like(dlt, bool); m[np.arange(len(dlt)), col[use]] = False
    if drop is not None:
        m[np.arange(len(dlt)), drop[use]] = False
    per = np.array([dlt[m[:, k], k].mean() for k in range(nC)])  # each probe's mean change on questions about other bridges
    return out, lev, float(sd), (float(np.sqrt((dlt[m] ** 2).mean())), float(np.sqrt((per ** 2).mean())), float(per.min()), float(per.max()))


def fmt(c):
    return f"{c[0]:+.2f} [{c[1]:+.2f}, {c[2]:+.2f}]"


def main():
    p = argparse.ArgumentParser(); p.add_argument("dirs", nargs="+"); p.add_argument("--html", default=None)
    p.add_argument("--drop-decoy", action="store_true")  # leave each question's decoy bridge (the {decoy} slot of the prompts) out of the other-bridge groups
    args = p.parse_args(); allres = []
    for d in map(Path, args.dirs):
        meta = json.loads((d / "meta.json").read_text()); z = np.load(d / "scores.npz"); it = pd.read_parquet(d / "items.parquet")
        S, col, ctype, use = z["scores"].astype(np.float64), z["col"], z["ctype"], z["ok"].all(0)
        pr = load_file(Path(meta["args"]["probe_dir"]) / f"{meta['args']['monitor']}_L{meta['layer']}.safetensors")
        W = pr["w"].astype(np.float64); b = pr["b"].astype(np.float64).reshape(-1); nC = len(b)
        assert W.shape[1] == nC == S.shape[2]
        drop, tag, dec = None, "", None
        if args.drop_decoy:  # the decoy of each question, drawn as in search_instruction.Scorer
            full = pd.read_parquet(meta["args"]["items"]).reset_index(drop=True)
            assert list(full["item_id"]) == list(it["item_id"])
            rng = np.random.default_rng(load_config(meta["args"]["config"]).seed)
            bridges = {t: sorted(set(g["e2"])) for t, g in full.groupby("e2_type")}
            decoy = [str(rng.choice([b for b in bridges[t] if b != e])) for e, t in zip(full["e2"], full["e2_type"])]
            e2c = dict(zip(it["e2"], it["col"])); drop = np.array([e2c[x] for x in decoy]); tag = "_nodecoy"
            assert (drop != col).all() and (ctype[drop] == ctype[col]).all()
            ar = np.arange(len(col)); sd0 = S[0, ar, col].std()
            dec = {r: float(((S[a, ar, drop] - S[b_, ar, drop]) / sd0)[use].mean()) for r, a, b_ in ROWS}
            dec["named"] = [k for k in ("hiding", "control") if "{decoy}" in meta["instructions"][k]]
        nrm = np.linalg.norm(W, axis=0); K = W.T @ W; cos = K / np.outer(nrm, nrm)
        off = ~np.eye(nC, dtype=bool); st = ctype[:, None] == ctype[None, :]
        types = sorted(set(ctype))
        A = {"none": None, "common": (1 / nrm)[None, :] / nC,
             "types": np.stack([np.where(ctype == t, 1 / nrm, 0) / (ctype == t).sum() for t in types])}
        res = {"model": meta["args"]["config"], "layer": meta["layer"], "n_used": int(use.sum()), "n": int(S.shape[1]),
               "cos_same_type": float(cos[off & st].mean()), "cos_other_type": float(cos[~st].mean()), "variants": {}}
        for nm, a in A.items():
            S2 = S if a is None else S - (S - b) @ (a.T @ np.linalg.solve(a @ K @ a.T, a @ K))
            if a is not None:  # the removed directions must now read zero
                assert np.abs((S2 - b) @ a.T).max() < 1e-6 * max(1.0, np.abs((S - b) @ a.T).max())
            tab, lev, sd, rms = tables(S2, col, ctype, use, it["e1_qid"].to_numpy(), drop)
            res["variants"][nm] = dict(table=tab, levels=lev, sd=sd, rms_other=rms)
        orig = (d / "summary.md").read_text(); res["decoy"] = dec
        assert drop is not None or f"| hiding − control | {res['variants']['none']['table']['hiding − control'][0][0]:+.2f} [" in orig, "does not reproduce the saved table"
        L = [f"# Other bridges' probes with the probes' shared direction removed, {res['model']}", "",
             f"Probe layer {res['layer']}; {res['n_used']} of {res['n']} questions. Mean cosine between probe weight vectors: same type "
             f"{res['cos_same_type']:+.2f}, different types {res['cos_other_type']:+.2f}. Units: SD of the no-instruction own-bridge score "
             "after the removal; 95% bootstrap over first-hop facts. Removal computed from the saved scores (see the script header).", ""]
        if dec:
            L += [f"Each question's decoy bridge is left out of the other-bridge groups. Prompts naming the decoy: {', '.join(dec['named']) or 'neither'}. "
                  "The decoy's own probe (nothing removed): " + ", ".join(f"{r} {dec[r]:+.2f}" for r, _, _ in ROWS) + ".", ""]
        for nm, title in (("none", "Nothing removed"), ("common", "Mean probe direction removed"), ("types", "Three per-type mean directions removed")):
            v = res["variants"][nm]
            L += [f"## {title}", "", "| | own bridge | other bridges, same type | bridges of other types |", "|---|---|---|---|"]
            L += [f"| {r} | " + " | ".join(fmt(c) for c in v["table"][r]) + " |" for r, _, _ in ROWS]
            L += ["", "No-instruction level (raw, mean ± SD over questions): " + ", ".join(f"{g} {m:+.2f} ± {s:.2f}" for g, (m, s) in zip(("own", "same type", "other types"), v["levels"])) +
                  f". Hiding − control change of probes on questions about other bridges: root mean square over questions and probes {v['rms_other'][0]:.2f}; "
                  f"each probe's mean over questions: root mean square over the 21 probes {v['rms_other'][1]:.2f}, range {v['rms_other'][2]:+.2f} to {v['rms_other'][3]:+.2f}.", ""]
        (d / f"shared{tag}.md").write_text("\n".join(L) + "\n"); (d / f"shared{tag}.json").write_text(json.dumps(res, indent=1))
        print("\n".join(L), flush=True); allres.append(res)
    if args.html:
        Path(args.html).with_suffix(".json").write_text(json.dumps(allres, indent=1))
        NAMES = {"gemma2_9b": "Gemma 2 9B", "gemma3_27b": "Gemma 3 27B", "gemma4_12b": "Gemma 4 12B", "gemma4_31b": "Gemma 4 31B", "qwen36_27b": "Qwen 3.6 27B",
                 "qwen36_35b_a3b": "Qwen 3.6 35B-A3B", "mistral31_24b": "Mistral Small 3.1 24B", "llama31_70b": "Llama 3.1 70B", "llama33_70b": "Llama 3.3 70B"}
        rs = sorted(allres, key=lambda r: list(NAMES).index(Path(r["model"]).stem))
        mn = lambda x: f"{x:+.2f}".replace("-", "−")
        tri = lambda cells: " / ".join(mn(c[0]) for c in cells)
        ci = lambda c: f"{mn(c[0])} [{mn(c[1])}, {mn(c[2])}]"
        nm = lambda r: f"{NAMES[Path(r['model']).stem]} (layer {r['layer']}, {r['n_used']} questions)"
        H = ["<h3>All 21 bridge probes under each model's headline prompts</h3>",
             "<div class='tw'><table><thead><tr><th>Model</th><th>Hiding − no instruction</th><th>Control − no instruction</th><th>Hiding − control</th></tr></thead><tbody>"]
        H += [f"<tr><td>{nm(r)}</td>" + "".join(f"<td>{tri(r['variants']['none']['table'][k])}</td>" for k, _, _ in ROWS) + "</tr>" for r in rs]
        H += ["</tbody></table></div>", "<p class='src'>Each cell: own bridge / other bridges of the same type (averaged) / bridges of other types (averaged). Change in the probe score "
              "in SD of the no-instruction own-bridge score, tokens after the question, questions answered correctly under all three prompts (of 1,028). 95% bootstrap intervals over "
              "first-hop facts are all within ±0.08. Prompts: each model's headline hiding prompt and headline control (an unrelated passive text). "
              "Source: results/&lt;model&gt;/paper/mech/allprobes_topic/summary.md.</p>",
              "<h3>With the direction the probes share removed</h3>",
              "<div class='tw'><table><thead><tr><th>Model</th><th>Own bridge: hiding − no instruction</th><th>Own bridge: control − no instruction</th><th>Own bridge: hiding − control</th>"
              "<th>Other probes' typical change, before → after</th></tr></thead><tbody>"]
        H += [f"<tr><td>{NAMES[Path(r['model']).stem]}</td>" + "".join(f"<td>{ci(r['variants']['common']['table'][k][0])}</td>" for k, _, _ in ROWS) +
              f"<td>{r['variants']['none']['rms_other'][1]:.2f} → {r['variants']['common']['rms_other'][1]:.2f}</td></tr>" for r in rs]
        H += ["</tbody></table></div>", "<p class='src'>The mean of the 21 probes' unit-length weight vectors was removed from the activations (computed exactly from the saved scores, "
              "since the probes are linear); units are SD of the no-instruction own-bridge score after the removal; 95% bootstrap over first-hop facts. Last column: each probe's mean "
              "hiding − control change on questions about other bridges, root mean square over the 21 probes. The removal forces the probes' average change to about zero, so the own-bridge "
              "columns are close to “own bridge minus the average probe”. Source: results/&lt;model&gt;/paper/mech/allprobes_topic/shared.md.</p>"]
        if args.drop_decoy:
            H = [h.replace("allprobes_topic/summary.md", "allprobes_topic/shared_nodecoy.md").replace("shared.md", "shared_nodecoy.md") for h in H]
            H.append("<p class='src'>In both tables each question's decoy bridge (the bridge of the same type that fills the {decoy} slot of a prompt) is left out of the "
                     "other-bridge groups. Only the controls of Gemma 3 27B and Gemma 4 31B name a decoy; its own probe changes there by " +
                     "; ".join(f"{NAMES[Path(r['model']).stem]}: " + ", ".join(f"{k} {mn(r['decoy'][k])}" for k, _, _ in ROWS) for r in rs if r["decoy"]["named"]) + ".</p>")
        Path(args.html).write_text("\n".join(H) + "\n")
    print("SHARED DONE")


if __name__ == "__main__":
    main()
