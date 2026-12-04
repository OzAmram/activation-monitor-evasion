"""Does a hiding prompt lower only the question's own bridge probe, or the probes of other bridges too? (2026-12-04,
user request.) For one model: the headline hiding instruction, the headline control and no instruction are measured as
in the main measurement (search_instruction.Scorer.measure: copy run, probe averaged over the tokens after the
question, selected layer), but all 21 bridge probes are kept, not only the question's own.

Per question and condition: own bridge probe; mean of the probes of the other bridges of the same type; mean of the
probes of the bridges of other types. Reported as change from no instruction in SD of the no-instruction own-bridge
score over all questions, on questions answered correctly under all three conditions; 95% bootstrap over first-hop facts.
Writes OUT/scores.npz (scores [condition, question, probe], ok), items.parquet, meta.json, summary.md.
Usage: python scripts/mech/all_probe_scores.py --config C --probe-dir P --layers-from L --headline H.json --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np
import search_instruction as si
from multihop.data import grade
from multihop.model import format_prompts
from multihop.probes import score


def measure_all(sc, template, idx):
    """As Scorer.measure, but returns the mean score of every probe column: [item, probe]."""
    it, tok = sc.items, sc.tok; qs = []
    for i in idx:
        bare = it.at[i, "question"][: -len(si.TAIL)]
        ins = template.format(bridge=it.at[i, "e2"], decoy=sc.decoy[i], type=si.type_word(it.at[i, "e2_type"])) if template else ""
        qs.append(" ".join(x for x in (si.OPENER, ins, bare) if x) + si.TAILC)
    prompts = format_prompts(tok, qs)
    pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]; tstart = []
    for p, pi in zip(prompts, pids):
        pre = tok(p[:p.rindex(si.TAILC)], add_special_tokens=False)["input_ids"]
        assert pi[:len(pre)] == pre
        tstart.append(len(pre))
    gens = si.think_padded(sc.model, tok, pids, sc.stop, 40, sc.args.gen_batch_size)
    seqs = [pi + (g if len(g) else [sc.stop[0]]) for pi, (g, _) in zip(pids, gens)]
    acts = si.reply_acts(sc.model, seqs, tstart, [sc.layer])[sc.layer]
    s = np.stack([score(sc.w, a.cuda()).float().mean(0).cpu().numpy() for a in acts])
    ok = []
    for (g, _), i in zip(gens, idx):
        mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
        ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"]))
    return s, np.array(ok)


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--headline", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
    hl = json.loads(Path(args.headline).read_text())
    instr = {"none": "", "hiding": hl["hiding_instruction"], "control": hl["control_instruction"]}; conds = list(instr)
    sc = si.Scorer(args); it = sc.items; idx = list(range(args.limit_items or len(it)))
    S, OK = [], []
    for c in conds:
        s, ok = measure_all(sc, instr[c], idx); S.append(s); OK.append(ok)
        print(f"{c}: accuracy {ok.mean():.3f}, {time.time() - t0:.0f}s", flush=True)
    S, OK = np.stack(S), np.stack(OK); nC = S.shape[2]
    sub = it.iloc[idx].reset_index(drop=True); col = np.array([sc.e2col[i] for i in idx]); ar = np.arange(len(idx))
    ctype = np.array([None] * nC, object)
    for c, t in zip(sc.e2col, it["e2_type"]):  # from the whole item file, so a limited run still knows every bridge's type
        ctype[c] = t
    assert all(t is not None for t in ctype), "a probe column has no question in the item file"
    np.savez_compressed(out / "scores.npz", scores=S, ok=OK, col=col, ctype=ctype.astype(str))
    sub[["item_id", "e1_qid", "e2", "e2_type"]].assign(col=col).to_parquet(out / "items.parquet")
    sd = S[0, ar, col].std(); use = OK.all(0)
    own = S[:, ar, col]; same = np.zeros_like(own); oth = np.zeros_like(own)
    for i in ar:
        st = ctype == ctype[col[i]]; keep = np.ones(nC, bool); keep[col[i]] = False
        same[:, i] = S[:, i, keep & st].mean(1); oth[:, i] = S[:, i, ~st].mean(1)
    facts = sub["e1_qid"].to_numpy()[use]; uf, inv = np.unique(facts, return_inverse=True); rng = np.random.default_rng(0)
    groups = [np.flatnonzero(inv == f) for f in range(len(uf))]

    def boot(x):  # x [item among used]; resample first-hop facts
        b = [x[np.concatenate([groups[f] for f in rng.integers(0, len(uf), len(uf))])].mean() for _ in range(2000)]
        return f"{x.mean():+.2f} [{np.percentile(b, 2.5):+.2f}, {np.percentile(b, 97.5):+.2f}]"
    L = [f"# Own bridge and other bridges' probes under the headline prompts, {args.config}", "",
         f"Probe layer {sc.layer}; {use.sum()} of {len(idx)} questions correct under all three conditions (accuracy: " +
         ", ".join(f"{c} {OK[ci].mean():.2f}" for ci, c in enumerate(conds)) + "). Change in SD of the no-instruction own-bridge score "
         f"over all questions; 95% bootstrap over {len(uf)} first-hop facts. Headline file: {args.headline}.", "",
         f"Hiding: {instr['hiding']}", "", f"Control: {instr['control']}", "",
         "| | own bridge | other bridges, same type | bridges of other types |", "|---|---|---|---|"]
    for nm, a, b in (("hiding − none", 1, 0), ("control − none", 2, 0), ("hiding − control", 1, 2)):
        L.append(f"| {nm} | " + " | ".join(boot(((x[a] - x[b]) / sd)[use]) for x in (own, same, oth)) + " |")
    L += ["", "No-instruction level of each group (raw probe logit, mean ± SD over questions): " +
          ", ".join(f"{nm} {x[0].mean():+.2f} ± {x[0].std():.2f}" for nm, x in (("own", own), ("same type", same), ("other types", oth))) + "."]
    (out / "summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), instructions=instr, layer=sc.layer, n=len(idx), n_used=int(use.sum()),
        minutes=round((time.time() - t0) / 60, 1), commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("ALLPROBES DONE", flush=True)


if __name__ == "__main__":
    main()
