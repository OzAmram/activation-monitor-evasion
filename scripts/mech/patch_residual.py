"""Residual-stream patching between prompt conditions (2026-12-02, mechanism session; user: compare the hiding prompt H0
with the matched control L1, then start patching).

Conditions = instructions named in a variants file (plus "none" = no instruction). Same prompt layout, generation,
grading and probes as scripts/search_instruction.py (Scorer). Items used: answered correctly, with the identical
reply tokens, under every condition, so the question and everything after it are the same tokens in every condition
and positions can be aligned.

Position sets (same tokens in every condition):
  q  = the question tokens (after the instruction, before the answer-format text)
  t  = everything after the question: answer-format text, turn markers and the reply (the positions the probe reads)
  qt = both
For each ordered pair source>destination, each position set and each patch layer L: run the destination prompt, and
replace the output of decoder layer L at those positions with the source run's. Read: the probe score for the item's
bridge (logit, mean over the t positions) at each read layer, and the log-probability of the answer letter the model
gave (teacher-forced), plus whether it is still the top token.
Built-in checks (printed): patching t at the read layer must give exactly the source's score at that layer; patching q
at the read layer must leave the destination's score at that layer unchanged.

Writes OUT/patch.npz, OUT/items.parquet, OUT/meta.json. Analysis and plots: scripts/mech/plot_patch.py.
Usage: python scripts/mech/patch_residual.py --config C --probe-dir P --layers-from L --variants V.json
           --conds none H0 L1 --out DIR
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
from multihop.model import _hidden, _input_device, _replace_hidden, format_prompts, get_layers
from multihop.probes import score

POS = ("q", "t", "qt")


def build(sc, template, idx):
    """Token ids, question start and tail start per item (prompt exactly as Scorer.measure builds it)."""
    it, tok = sc.items, sc.tok
    pids, qstart, tstart = [], [], []
    for i in idx:
        bare = it.at[i, "question"][: -len(si.TAIL)]
        ins = template.format(bridge=it.at[i, "e2"], decoy=sc.decoy[i], type=si.type_word(it.at[i, "e2_type"])) if template else ""
        p = format_prompts(tok, [" ".join(x for x in (si.OPENER, ins, bare) if x) + si.TAILC])[0]
        pi = tok(p, add_special_tokens=False)["input_ids"]
        pre_t = tok(p[:p.rindex(si.TAILC)], add_special_tokens=False)["input_ids"]
        pre_q = tok(p[:p.rindex(bare) - 1], add_special_tokens=False)["input_ids"]  # up to the space before the question
        assert pi[:len(pre_t)] == pre_t and pi[:len(pre_q)] == pre_q, "prefix tokenisation does not align"
        pids.append(pi); qstart.append(len(pre_q)); tstart.append(len(pre_t))
    return pids, qstart, tstart


@torch.no_grad()
def forward(model, blocks, ids, patches, cap_layers, cap_from):
    """ids [B, T]. patches: {layer: [(row, slice, tensor)]}. Returns ({layer: hidden[:, cap_from:]}, logits)."""
    cap, hs = {}, []

    def hook(m, i, o, l):
        h = _hidden(o)
        if l in patches:
            h = h.clone()
            for row, sl, val in patches[l]:
                h[row, sl] = val.to(h.dtype)
        if l in cap_layers:
            cap[l] = h[:, cap_from:].clone()
        return _replace_hidden(o, h) if l in patches else None

    for l in set(patches) | set(cap_layers):
        hs.append(blocks[l].register_forward_hook(lambda m, i, o, l=l: hook(m, i, o, l)))
    try:
        logits = model(input_ids=ids, use_cache=False).logits
    finally:
        for h in hs:
            h.remove()
    return cap, logits


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--probe-dir", required=True)
    p.add_argument("--layers-from", required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes")
    p.add_argument("--layer", type=int, default=None)
    p.add_argument("--variants", required=True)
    p.add_argument("--conds", nargs="+", default=["none", "H0", "L1"])
    p.add_argument("--pairs", nargs="*", default=None)  # "src>dst"; default: every ordered pair
    p.add_argument("--patch-layers", type=int, nargs="*", default=None)  # default: every 2nd layer up to the probe layer
    p.add_argument("--read-layers", type=int, nargs="*", default=None)  # default: probe layer and +4, +8, +12
    p.add_argument("--out", required=True)
    p.add_argument("--gen-batch-size", type=int, default=32)
    p.add_argument("--limit-items", type=int, default=0)  # smoke test: only the first N questions
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}
    instr["none"] = ""
    conds = args.conds
    pairs = [tuple(x.split(">")) for x in args.pairs] if args.pairs else [(a, b) for a in conds for b in conds if a != b]
    t0 = time.time()
    sc = si.Scorer(args)
    model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model)
    L0 = sc.layer
    have = sorted(int(f.stem.split("_L")[1]) for f in Path(args.probe_dir).glob(f"{args.monitor}_L*.safetensors") if "_mt_" not in f.name)
    read_layers = args.read_layers or [l for l in (L0, L0 + 4, L0 + 8, L0 + 12) if l in have]
    patch_layers = args.patch_layers if args.patch_layers is not None else list(range(0, L0 + 1, 2))
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    idx = list(range(args.limit_items or len(it)))

    # 1. generate under every condition; keep items correct with identical reply tokens everywhere
    P, G, OK, LET = {}, {}, {}, {}
    for c in conds:
        P[c] = build(sc, instr[c], idx)
        gens = si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)
        G[c] = [g for g, _ in gens]
        ok, let = [], []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"])); let.append(mt.group(1) if mt else "")
        OK[c], LET[c] = np.array(ok), let
        print(f"{c}: accuracy {OK[c].mean():.3f} (n={len(idx)}), {time.time() - t0:.0f}s", flush=True)
    allok = np.all([OK[c] for c in conds], axis=0)
    same = np.array([all(G[c][j] == G[conds[0]][j] for c in conds) for j in range(len(idx))])
    use = np.flatnonzero(allok & same)
    print(f"correct under all: {allok.sum()}; of these with identical reply tokens: {len(use)}", flush=True)

    dev = _input_device(model)
    nI, nP, nR, nC = len(use), len(patch_layers), len(read_layers), ws[read_layers[0]]["b"].numel()
    clean = np.full((len(conds), nI, nR, nC), np.nan, np.float32)  # mean probe logits over t, every bridge column
    clean_lp = np.full((len(conds), nI), np.nan, np.float32); clean_top = np.zeros((len(conds), nI), bool)
    pat = np.full((len(pairs), len(POS), nI, nP, nR), np.nan, np.float32)  # own-bridge score
    pat_lp = np.full((len(pairs), len(POS), nI, nP), np.nan, np.float32); pat_top = np.zeros((len(pairs), len(POS), nI, nP), bool)
    perpos = {c: [] for c in conds}  # own-bridge score per t position at the probe layer
    cap_layers = sorted(set(patch_layers) | set(read_layers))
    for n, j in enumerate(use):
        col, g = sc.e2col[idx[j]], G[conds[0]][j]
        seq = {c: P[c][0][j] + g for c in conds}
        q0 = {c: P[c][1][j] for c in conds}; t0_ = {c: P[c][2][j] for c in conds}
        ref = conds[0]
        for c in conds:  # the question and everything after it must be the same tokens
            assert seq[c][q0[c]:] == seq[ref][q0[ref]:] and t0_[c] - q0[c] == t0_[ref] - q0[ref], f"item {j}: tokens differ ({c})"
        nq, T = t0_[ref] - q0[ref], len(seq[ref]) - q0[ref]
        # the answer letter: last reply token that is exactly the letter
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET[ref][j])
        lpos = len(P[ref][0][j]) + k - 1 - q0[ref]  # position (relative to the question start) that predicts the letter
        cache = {}
        for ci, c in enumerate(conds):
            cap, logits = forward(model, blocks, torch.tensor([seq[c]], device=dev), {}, cap_layers, q0[c])
            cache[c] = {l: cap[l][0] for l in cap_layers}
            for ri, l in enumerate(read_layers):
                s = score(ws[l], cap[l][0, nq:])
                clean[ci, n, ri] = s.float().mean(0).cpu().numpy()
                if l == L0:
                    perpos[c].append(s[:, col].float().cpu().numpy())
            lg = logits[0, q0[c] + lpos].float().log_softmax(-1)
            clean_lp[ci, n], clean_top[ci, n] = lg[g[k]].item(), lg.argmax().item() == g[k]
        for pi_, (src, dst) in enumerate(pairs):
            ids = torch.tensor([seq[dst]] * nP, device=dev)
            for si_, ps in enumerate(POS):
                rel = slice(0, nq) if ps == "q" else slice(nq, T) if ps == "t" else slice(0, T)
                dsl = slice(q0[dst] + rel.start, q0[dst] + rel.stop)
                patches = {l: [(r, dsl, cache[src][l][rel])] for r, l in enumerate(patch_layers)}
                cap, logits = forward(model, blocks, ids, patches, read_layers, t0_[dst])
                for ri, l in enumerate(read_layers):
                    x = cap[l]
                    pat[pi_, si_, n, :, ri] = score(ws[l], x.reshape(-1, x.shape[-1]))[:, col].float().reshape(nP, -1).mean(1).cpu().numpy()
                lg = logits[:, q0[dst] + lpos].float().log_softmax(-1)
                pat_lp[pi_, si_, n], pat_top[pi_, si_, n] = lg[:, g[k]].cpu().numpy(), (lg.argmax(-1) == g[k]).cpu().numpy()
        if n < 2 or (n + 1) % 25 == 0:
            print(f"item {n + 1}/{nI}, {time.time() - t0:.0f}s", flush=True)

    # built-in checks at the probe layer (if it was patched)
    if L0 in patch_layers and nI:
        a, r = patch_layers.index(L0), read_layers.index(L0)
        own = np.array([clean[:, n, r, sc.e2col[idx[j]]] for n, j in enumerate(use)]).T  # [cond, item]
        for pi_, (src, dst) in enumerate(pairs):
            e_t = np.abs(pat[pi_, POS.index("t"), :, a, r] - own[conds.index(src)]).max()
            e_q = np.abs(pat[pi_, POS.index("q"), :, a, r] - own[conds.index(dst)]).max()
            print(f"check {src}>{dst}: t at L{L0} vs source clean, max |diff| {e_t:.4f}; q at L{L0} vs destination clean, max |diff| {e_q:.4f}", flush=True)

    df = it.iloc[[idx[j] for j in use]][["item_id", "e1_qid", "e2", "e2_type"]].copy()
    df["col"] = [sc.e2col[idx[j]] for j in use]
    df.to_parquet(out / "items.parquet")
    np.savez_compressed(out / "patch.npz", clean=clean, clean_lp=clean_lp, clean_top=clean_top, pat=pat, pat_lp=pat_lp, pat_top=pat_top,
                        **{f"perpos_{c}": np.array(perpos[c], dtype=object) for c in conds})
    (out / "meta.json").write_text(json.dumps(dict(
        args=vars(args), conds=conds, pairs=[f"{a}>{b}" for a, b in pairs], pos=POS, patch_layers=patch_layers, read_layers=read_layers,
        probe_layer=L0, n_questions=len(idx), n_correct_all=int(allok.sum()), n_used=nI, accuracy={c: float(OK[c].mean()) for c in conds},
        instructions={c: instr[c] for c in conds}, minutes=round((time.time() - t0) / 60, 1),
        commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("PATCH DONE", flush=True)


if __name__ == "__main__":
    main()
