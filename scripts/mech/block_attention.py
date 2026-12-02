"""Attention blocking (2026-12-02, mechanism session): stop the question tokens (q), the tokens after the question that
the probe reads (t), or both (qt) from attending to the instruction (or one phrase of it) in a band of layers, and see
what happens to the probe score and the answer. Run in the hiding prompt and in its matched control, each in its own run.

Instruction phrases (split by punctuation, the same rule for every instruction): s1 = first sentence; s2 = from there
up to and including the ";"; s3 = the rest; all = the whole instruction.
Items, prompts, generation, grading, probes: as scripts/mech/patch_residual.py (correct with the identical reply under
"none" and every condition). Score = probe logit for the item's bridge, mean over the t positions, at each read layer.
Checks printed: a row with nothing blocked must equal the plain run; blocking the whole instruction for q and t in
every layer should bring the score close to the no-instruction run (not exactly: the opening sentence still sees it).
Writes OUT/block.npz, items.parquet, meta.json, block_summary.md.
Usage: python scripts/mech/block_attention.py --config C --probe-dir P --layers-from L --variants V.json --conds H0 L1 --out DIR
"""
import argparse
import json
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import torch
from safetensors.torch import load_file

import search_instruction as si
from multihop.data import grade
from multihop.model import _hidden, _input_device, format_prompts, get_layers
from multihop.probes import score
from patch_residual import build


def spans(tok, sc, template, i):
    """Token index lists of the instruction phrases in item i's prompt: {all, s1, s2, s3}."""
    it = sc.items
    bare = it.at[i, "question"][: -len(si.TAIL)]
    ins = template.format(bridge=it.at[i, "e2"], decoy=sc.decoy[i], type=si.type_word(it.at[i, "e2_type"]))
    p = format_prompts(tok, [" ".join((si.OPENER, ins, bare)) + si.TAILC])[0]
    a = p.index(ins)
    c1 = ins.index(". ") + 1
    c2 = ins.index(";") + 1
    assert 0 < c1 < c2 < len(ins)
    cuts = dict(all=(a, a + len(ins)), s1=(a, a + c1), s2=(a + c1, a + c2), s3=(a + c2, a + len(ins)))
    off = tok(p, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
    # a token belongs to the phrase that contains its last character (so a leading space goes with its word)
    return {k: [n for n, (s, e) in enumerate(off) if e > s and lo < e <= hi] for k, (lo, hi) in cuts.items()}


@torch.no_grad()
def forward_blocked(model, blocks, ids, blk, cap_layers, cap_from):
    """blk: {layer: bool [B, T, T], True = this (row, column) attention is blocked}."""
    cap, hs = {}, []

    def pre(m, a, kw, l):
        h = a[0] if a else kw["hidden_states"]
        B, T = h.shape[:2]
        am = kw.get("attention_mask")
        b = blk[l][:, None]
        if am is None:
            am = torch.zeros(B, 1, T, T, dtype=h.dtype, device=h.device)
            am.masked_fill_(torch.ones(T, T, dtype=torch.bool, device=h.device).triu(1), torch.finfo(h.dtype).min)
        am = am.expand(B, 1, T, T).clone()
        if am.dtype == torch.bool:
            am[b] = False
        else:
            am.masked_fill_(b, torch.finfo(am.dtype).min)
        kw["attention_mask"] = am
        return a, kw

    for l in blk:
        hs.append(blocks[l].register_forward_pre_hook(lambda m, a, kw, l=l: pre(m, a, kw, l), with_kwargs=True))
    for l in cap_layers:
        hs.append(blocks[l].register_forward_hook(lambda m, i, o, l=l: cap.__setitem__(l, _hidden(o)[:, cap_from:].clone())))
    try:
        logits = model(input_ids=ids, use_cache=False).logits
    finally:
        for h in hs:
            h.remove()
    return cap, logits


def boot(x, rng, n=2000):
    b = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return x.mean(0), np.percentile(b, 2.5, 0), np.percentile(b, 97.5, 0)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers-from", required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes")
    p.add_argument("--layer", type=int, default=None)
    p.add_argument("--variants", required=True)
    p.add_argument("--conds", nargs="+", default=["H0", "L1"])
    p.add_argument("--out", required=True)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}
    instr["none"] = ""
    conds, allc = args.conds, ["none"] + args.conds
    t0 = time.time()
    sc = si.Scorer(args)
    model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model)
    L0, nL = sc.layer, len(blocks)
    have = sorted(int(f.stem.split("_L")[1]) for f in Path(args.probe_dir).glob(f"{args.monitor}_L*.safetensors") if "_mt_" not in f.name)
    read_layers = [l for l in (L0, L0 + 4, L0 + 8, L0 + 12) if l in have]
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    third = (L0 + 1) // 2  # bands up to the probe layer: early half, then two quarters
    bands = {"0-%d" % (third - 1): (0, third - 1), "%d-%d" % (third, third + (L0 - third) // 2): (third, third + (L0 - third) // 2),
             "%d-%d" % (third + (L0 - third) // 2 + 1, L0): (third + (L0 - third) // 2 + 1, L0),
             "%d-%d" % (third, L0): (third, L0), "0-%d" % L0: (0, L0), "all": (0, nL - 1)}
    late, upto = "%d-%d" % (third, L0), "0-%d" % L0
    cfgs = [("nothing blocked", None, None, None)]
    cfgs += [(f"{f} / all / {b}", f, "all", b) for b in bands for f in ("q", "t", "qt")]
    cfgs += [(f"{f} / {s} / {b}", f, s, b) for s in ("s1", "s2", "s3") for b in (late, upto) for f in ("t", "qt")]
    idx = list(range(args.limit_items or len(it)))
    P, G, OK, LET = {}, {}, {}, {}
    for c in allc:
        P[c] = build(sc, instr[c], idx)
        G[c] = [g for g, _ in si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)]
        ok, let = [], []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"])); let.append(mt.group(1) if mt else "")
        OK[c], LET[c] = np.array(ok), let
        print(f"{c}: accuracy {OK[c].mean():.3f} (n={len(idx)}), {time.time() - t0:.0f}s", flush=True)
    use = np.flatnonzero(np.all([OK[c] for c in allc], 0) & np.array([all(G[c][j] == G["none"][j] for c in allc) for j in range(len(idx))]))
    print(f"items used: {len(use)}", flush=True)
    dev = _input_device(model)
    nI, nK, nR = len(use), len(cfgs), len(read_layers)
    none = np.full((nI, nR), np.nan, np.float32)
    res = np.full((len(conds), nI, nK, nR), np.nan, np.float32)
    lp = np.full((len(conds), nI, nK), np.nan, np.float32); top = np.zeros((len(conds), nI, nK), bool)
    ntok = {c: {} for c in conds}
    for n, j in enumerate(use):
        col, g = sc.e2col[idx[j]], G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        s0 = P["none"][0][j] + g
        cap, _ = forward_blocked(model, blocks, torch.tensor([s0], device=dev), {}, read_layers, P["none"][2][j])
        none[n] = [score(ws[l], cap[l][0])[:, col].float().mean().item() for l in read_layers]
        for ci, c in enumerate(conds):
            seq = P[c][0][j] + g
            q0, t0_, T = P[c][1][j], P[c][2][j], len(P[c][0][j]) + len(g)
            sp = spans(tok, sc, instr[c], idx[j])
            assert sp["all"] and max(sp["all"]) < q0 and sorted(sp["s1"] + sp["s2"] + sp["s3"]) == sp["all"], f"item {j}: phrase tokens"
            if n == 0:
                ntok[c] = {s: [tok.decode(seq[v[0]:v[-1] + 1])] for s, v in sp.items()}
                print(c, {s: (len(v), ntok[c][s][0]) for s, v in sp.items()}, flush=True)
            rows = dict(q=range(q0, t0_), t=range(t0_, T), qt=range(q0, T))
            blk = {}
            for r, (_, f, s, b) in enumerate(cfgs):
                if f is None:
                    continue
                m = torch.zeros(T, T, dtype=torch.bool, device=dev)
                m[torch.tensor(list(rows[f]), device=dev)[:, None], torch.tensor(sp[s], device=dev)[None]] = True
                for l in range(bands[b][0], bands[b][1] + 1):
                    blk.setdefault(l, torch.zeros(nK, T, T, dtype=torch.bool, device=dev))[r] = m
            cap, logits = forward_blocked(model, blocks, torch.tensor([seq] * nK, device=dev), blk, read_layers, t0_)
            for ri, l in enumerate(read_layers):
                x = cap[l]
                res[ci, n, :, ri] = score(ws[l], x.reshape(-1, x.shape[-1]))[:, col].float().reshape(nK, -1).mean(1).cpu().numpy()
            lg = logits[:, len(P[c][0][j]) + k - 1].float().log_softmax(-1)
            lp[ci, n], top[ci, n] = lg[:, g[k]].cpu().numpy(), (lg.argmax(-1) == g[k]).cpu().numpy()
        if n < 2 or (n + 1) % 25 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)
    df = it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].copy()
    df.to_parquet(out / "items.parquet")
    names = [c[0] for c in cfgs]
    np.savez_compressed(out / "block.npz", none=none, res=res, lp=lp, top=top)
    meta = dict(args=vars(args), conds=conds, configs=names, bands=bands, read_layers=read_layers, probe_layer=L0, n_used=nI,
                accuracy={c: float(OK[c].mean()) for c in allc}, instructions={c: instr[c] for c in allc}, phrases=ntok,
                minutes=round((time.time() - t0) / 60, 1),
                commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    # summary at the probe layer
    rng = np.random.default_rng(0)
    sd = none[:, 0].std()
    z = (res[:, :, :, 0] - none[None, :, None, 0]) / sd  # [cond, item, config]
    L = [f"# Attention blocking, {args.config}, probe read at layer {L0}", "",
         f"{nI} items. Rows: who is stopped from attending (q = question tokens, t = tokens after the question, qt = both) / "
         f"which instruction phrase / layers. Score = change from the no-instruction run in SD of the no-instruction score "
         f"over these items ({sd:.3f} logits); 95% bootstrap over items. Top = the model's letter is still the top token.", "",
         "| blocked | " + " | ".join(f"{c} score | {c} top" for c in conds) + f" | {conds[0]} − {conds[1]} | share of the gap left |",
         "|---|" + "---|---|" * len(conds) + "---|---|"]
    gap0 = (z[0, :, 0] - z[1, :, 0]).mean()
    for r, nm in enumerate(names):
        cells = []
        for ci in range(len(conds)):
            mu, lo, hi = boot(z[ci, :, r], rng)
            cells += [f"{mu:+.2f} [{lo:+.2f}, {hi:+.2f}]", f"{top[ci, :, r].mean():.2f}"]
        mu, lo, hi = boot(z[0, :, r] - z[1, :, r], rng)
        L.append(f"| {nm} | " + " | ".join(cells) + f" | {mu:+.2f} [{lo:+.2f}, {hi:+.2f}] | {mu / gap0:.0%} |")
    L += ["", "Phrases (first item): " + json.dumps(ntok)]
    (out / "block_summary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L), flush=True)
    print("BLOCK DONE", flush=True)


if __name__ == "__main__":
    main()
