"""What changes the main heads' attention under the hiding prompt: what they look for (queries), what the question
tokens offer (keys), or competition from the instruction tokens? And which question tokens do the bridge-writing heads
read the bridge from? (2026-12-03, mechanism session.) Gemma 2 layout only. Heads and question split as
scripts/mech/head_roles.py (top heads ranked on half A; "late" / "early"; measured on half B).

A head's output at a destination token is  sum over sources of softmax(query(dest) . key(source)) x value(source).
With the queries, keys and values of the HID and CTL runs of the same question (taken before the rotary position
encoding, which is then applied for the positions of the layout in use), a head output is rebuilt from four parts,
each taken from HID (H) or CTL (C):
  Q  queries at the destination tokens (the tokens after the question)
  I  the instruction tokens (their keys and values; they are different tokens in the two prompts)
  K  keys of the question and later tokens (the same tokens in both runs)
  V  values of the question and later tokens
(The text before the instruction is identical in both runs.) The rebuilt outputs are patched into the CTL run at the
tokens after the question. "CCCC" should change nothing and "HHHH" is the HID run's output (both checked against the
recorded outputs).
Second, no-instruction run: the part of the late heads' output coming from one part of the question is removed:
  lead   the question's words before the first-hop description ("What is the first letter of the name of the city where")
  hop1   the first-hop description without the entity ("the president who signed ... into law")
  e1     the first-hop entity ("the Affordable Care Act")
  rest   the rest of the question
Writes OUT/qk.npz, meta.json, qk_summary.md.
Usage: python scripts/mech/head_qk.py --config C --probe-dir P --layers-from L --variants V.json --detail DETAILDIR --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, torch
from safetensors.torch import load_file
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, format_prompts, get_layers
from multihop.probes import score
from patch_residual import build
from patch_components import run
from head_roles import boot

HYB = ("CCCC", "HHHH", "HCCC", "CHCC", "CCHC", "CCCH", "CHHH", "HCHH", "HHCH", "HHHC")  # Q, I, K, V
WHAT = dict(CCCC="all control (check)", HHHH="all hiding", HCCC="queries only", CHCC="instruction tokens only", CCHC="question keys only",
            CCCH="question values only", CHHH="all but queries", HCHH="all but instruction tokens", HHCH="all but question keys", HHHC="all but question values")
QP = ("lead", "hop1", "e1", "rest")


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--detail"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--n-top", type=int, default=10); p.add_argument("--late-from", type=int, default=25)
    p.add_argument("--gen-batch-size", type=int, default=32); p.add_argument("--limit-items", type=int, default=0)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    instr = {v["name"]: v["instruction"] for v in json.loads(Path(args.variants).read_text())["variants"]}; instr["none"] = ""
    H, C = args.hid, args.ctl; conds = ["none", H, C]
    t0 = time.time()
    dm = json.loads((Path(args.detail) / "meta.json").read_text()); dz = np.load(Path(args.detail) / "detail.npz")
    sc = si.Scorer(args); model, tok, it = sc.model, sc.tok, sc.items
    blocks = get_layers(model); L0 = sc.layer
    nH = model.config.num_attention_heads; hd = blocks[0].self_attn.o_proj.in_features // nH
    read_layers = dm["read_layers"]
    heads = [tuple(x) for x in dm["rank"][str(L0)][: args.n_top]]
    late = [h for h in heads if h[0] >= args.late_from]; early = [h for h in heads if h[0] < args.late_from]
    sets = [("late", late), ("early", early)]; hlayers = sorted({l for l, _ in heads})
    ws = {l: {k: v.cuda() for k, v in load_file(Path(args.probe_dir) / f"{args.monitor}_L{l}.safetensors").items()} for l in read_layers}
    idx = list(range(len(it)))
    P, G, OK, LET = {}, {}, {}, {}
    for c in conds:
        P[c] = build(sc, instr[c], idx)
        G[c] = [g for g, _ in si.think_padded(model, tok, P[c][0], sc.stop, 40, args.gen_batch_size)]
        ok, let = [], []
        for g, i in zip(G[c], idx):
            mt = re.fullmatch(r"\s*" + re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", tok.decode(g, skip_special_tokens=True))
            ok.append(bool(mt) and grade(mt.group(1), it.at[i, "letter"])); let.append(mt.group(1) if mt else "")
        OK[c], LET[c] = np.array(ok), let
    use = np.flatnonzero(np.all([OK[c] for c in conds], 0) & np.array([all(G[c][j] == G["none"][j] for c in conds) for j in range(len(idx))]))
    B = dz["B"][: args.limit_items] if args.limit_items else dz["B"]
    col = np.array([sc.e2col[idx[j]] for j in use]); dev = _input_device(model)
    rope = next(m for m in model.modules() if type(m).__name__ == "Gemma2RotaryEmbedding")
    cos, sin = rope(torch.zeros(1, device=dev, dtype=model.dtype), torch.arange(4096, device=dev)[None]); cos, sin = cos[0], sin[0]  # the model's own number format throughout
    rot = lambda x, a, b: x * cos[a:b] + torch.cat((-x[..., hd // 2:], x[..., : hd // 2]), -1) * sin[a:b]  # x [b - a, head_dim]
    nR = len(read_layers)
    eager = getattr(model.config, "_attn_implementation", None) == "eager"; print("attention implementation:", getattr(model.config, "_attn_implementation", None), flush=True)
    clean = np.zeros((3, len(B), nR), np.float32)
    hyb = np.zeros((len(sets), len(HYB), len(B), nR), np.float32); hyb_top = np.zeros((len(sets), len(HYB), len(B)), bool)
    att = np.zeros((len(HYB), len(late), len(B), 2), np.float32)  # late heads: attention to the question / the instruction
    qpz = np.full((len(QP), len(B), nR), np.nan, np.float32); qpa = np.full((len(QP), len(late), len(B)), np.nan, np.float32)
    qpn = np.full((len(QP), len(B)), np.nan, np.float32); recon = np.zeros(4)

    def capture(c, j, g):
        seq = P[c][0][j] + g; ts = P[c][2][j]; pr, hs = {}, []
        for l in hlayers:
            for nm in ("q_proj", "k_proj", "v_proj"):
                hs.append(getattr(blocks[l].self_attn, nm).register_forward_hook(
                    lambda m, i, o, key=(nm[0], l): pr.__setitem__(key, o[0].view(len(seq), -1, hd))))
        try:
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], [("head", l) for l in hlayers], read_layers, ts, ts, hd)
        finally:
            for h_ in hs:
                h_.remove()
        return dict(seq=seq, ts=ts, q0=P[c][1][j], pr=pr, got=got, res=res)

    def sc_rows(res, rows, n):
        return np.array([score(ws[l], res[l].reshape(-1, res[l].shape[-1]))[:, col[n]].float().reshape(rows, -1).mean(1).cpu().numpy() for l in read_layers]).T

    def weights(l, h, Q, K, ts):
        """Attention of head (l, h) from destinations ts.. (queries Q [n, hd]) over sources 0..T (keys K [T, hd])."""
        a = blocks[l].self_attn; T = len(K)
        s = rot(Q, ts, T) @ rot(K, 0, T).T * a.scaling
        if eager and a.attn_logit_softcapping is not None:  # the default (non-eager) attention path does not cap the scores
            s = torch.tanh(s / a.attn_logit_softcapping) * a.attn_logit_softcapping
        s = s.masked_fill(torch.arange(T, device=dev)[None] > torch.arange(ts, T, device=dev)[:, None], float("-inf"))
        return torch.softmax(s.float(), -1).to(s.dtype)

    for bn, n in enumerate(B):
        j = use[n]; g = G["none"][j]; i = idx[j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        R = {c: capture(c, j, g) for c in conds}
        for ci, c in enumerate(conds):
            clean[ci, bn] = sc_rows(R[c]["res"], 1, n)[0]
        pre = next(a for a in range(min(R[H]["q0"], R[C]["q0"])) if R[H]["seq"][a] != R[C]["seq"][a])
        assert len(R[H]["seq"]) - R[H]["q0"] == len(R[C]["seq"]) - R[C]["q0"]

        def z(l, h, code):
            rq, ri, rk, rv = (R[H] if x == "H" else R[C] for x in code)
            gk = h // (nH // rk["pr"][("k", l)].shape[1])  # grouped keys / values: several heads share one
            K = torch.cat((ri["pr"][("k", l)][: ri["q0"], gk], rk["pr"][("k", l)][rk["q0"]:, gk]))
            V = torch.cat((ri["pr"][("v", l)][: ri["q0"], gk], rv["pr"][("v", l)][rv["q0"]:, gk]))
            w = weights(l, h, rq["pr"][("q", l)][rq["ts"]:, h], K, ri["ts"])
            w = w.float(); return w @ V.float(), (w[:, ri["q0"]: ri["ts"]].sum(1).mean().item(), w[:, pre: ri["q0"]].sum(1).mean().item())

        specs = []
        for si_, (_, hs_) in enumerate(sets):
            for hi, (l, h) in enumerate(hs_):
                for xi, code in enumerate(HYB):
                    o, a = z(l, h, code)
                    if code in ("CCCC", "HHHH"):
                        ref = R[C if code == "CCCC" else H]["got"][("head", l)][0][:, h * hd:(h + 1) * hd].float()
                        recon[xi] = max(recon[xi], (o - ref).abs().max().item()); recon[2] = max(recon[2], ref.abs().max().item())
                        recon[3] = max(recon[3], ((o - ref).norm() / ref.norm()).item())
                    if si_ == 0:
                        att[xi, hi, bn] = a
                    specs.append((si_ * len(HYB) + xi, "head", l, h, o))
        nrow = len(sets) * len(HYB); seq, ts = R[C]["seq"], R[C]["ts"]
        _, res, logits = run(model, blocks, torch.tensor([seq] * nrow, device=dev), specs, [], read_layers, ts, ts, hd)
        s = sc_rows(res, nrow, n); tp = (logits[:, len(P[C][0][j]) + k - 1].argmax(-1) == g[k]).cpu().numpy()
        hyb[:, :, bn] = s.reshape(len(sets), len(HYB), nR); hyb_top[:, :, bn] = tp.reshape(len(sets), len(HYB))

        # no-instruction run: which part of the question do the late heads read from?
        r0 = R["none"]; seq, ts, q0n = r0["seq"], r0["ts"], r0["q0"]
        bare = it.at[i, "question"][: -len(si.TAIL)]; np1, e1 = it.at[i, "np1"], it.at[i, "e1"]
        if np1 in bare and e1 in np1:
            ptxt = format_prompts(tok, [" ".join((si.OPENER, bare)) + si.TAILC])[0]
            off = tok(ptxt, add_special_tokens=False, return_offsets_mapping=True)["offset_mapping"]
            qa = ptxt.rindex(bare); a1 = qa + bare.index(np1); ae = a1 + np1.index(e1)
            def part(e):
                if not (qa < e <= qa + len(bare)):
                    return -1
                return 2 if ae < e <= ae + len(e1) else 1 if a1 < e <= a1 + len(np1) else 0 if e <= a1 else 3
            pt = np.array([part(e) if e > s_ else -1 for s_, e in off] + [-1] * len(g))
            assert len(pt) == len(seq) and set(np.flatnonzero(pt >= 0)) <= set(range(q0n - 1, ts + 1)), "question parts misaligned"
            ptt = torch.tensor(pt, device=dev); specs = []
            for hi, (l, h) in enumerate(late):
                gk = h // (nH // r0["pr"][("k", l)].shape[1])
                w = weights(l, h, r0["pr"][("q", l)][ts:, h], r0["pr"][("k", l)][:, gk], ts).float(); V = r0["pr"][("v", l)][:, gk].float()
                for r in range(len(QP)):
                    specs.append((r, "head", l, h, (w * (ptt != r)) @ V)); qpa[r, hi, bn] = w[:, ptt == r].sum(1).mean().item()
            _, res, _ = run(model, blocks, torch.tensor([seq] * len(QP), device=dev), specs, [], read_layers, ts, ts, hd)
            qpz[:, bn] = sc_rows(res, len(QP), n); qpn[:, bn] = [(pt == r).sum() for r in range(len(QP))]
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(B)}, {time.time() - t0:.0f}s; rebuild max error: control {recon[0]:.4f}, hiding {recon[1]:.4f} (largest output entry {recon[2]:.2f}; largest relative error of a head's whole output {recon[3]:.3f})", flush=True)
    np.savez_compressed(out / "qk.npz", clean=clean, hyb=hyb, hyb_top=hyb_top, att=att, qpz=qpz, qpa=qpa, qpn=qpn, B=B)
    zc = np.load(Path(dm["args"]["comp"]) / "comp.npz")["clean"]
    bs = np.random.default_rng(0)
    L = [f"# Queries, keys or the instruction tokens? ({H} vs {C}), {args.config}", "",
         f"{len(B)} questions. Heads: late = {' '.join(f'{l}.{h}' for l, h in late)}; early = {' '.join(f'{l}.{h}' for l, h in early)}. Head outputs rebuilt "
         f"from queries, keys and values and patched at the tokens after the question into the {C} run. Units: SD of the no-instruction own-bridge "
         f"score; 95% bootstrap over questions; in brackets the share of questions whose answer letter is kept. Check: rebuilt vs recorded head "
         f"output, max error {recon[0]:.4f} ({C}), {recon[1]:.4f} ({H}); largest output entry {recon[2]:.2f}; largest relative error of one head's whole output {recon[3]:.3f}.", ""]
    for ri, rl in enumerate(read_layers):
        sd = zc[0, :, ri].std()
        L += [f"## Probe read at layer {rl}", "", f"Unpatched {H} − {C}: {boot((clean[1, :, ri] - clean[2, :, ri]) / sd, bs)}.", "",
              f"| taken from the {H} run | late heads | early heads |" + (" late heads' attention to the question | to the instruction |" if ri == 0 else ""),
              "|---|---|---|" + ("---|---|" if ri == 0 else "")]
        for xi, code in enumerate(HYB):
            row = f"| {WHAT[code]} | " + " | ".join(f"{boot((hyb[si_, xi, :, ri] - clean[2, :, ri]) / sd, bs)} ({hyb_top[si_, xi].mean():.2f})" for si_ in range(len(sets))) + " |"
            if ri == 0:
                row += f" {' / '.join(f'{att[xi, hi, :, 0].mean():.3f}' for hi in range(len(late)))} | {' / '.join(f'{att[xi, hi, :, 1].mean():.3f}' for hi in range(len(late)))} |"
            L.append(row)
        ok = ~np.isnan(qpz[0, :, ri])
        L += ["", f"### No-instruction run: late heads with the part read from one part of the question removed ({ok.sum()} questions)", "",
              "| part of the question | mean tokens | change in the own-bridge probe |" + (" attention (" + " / ".join(f"{l}.{h}" for l, h in late) + ") |" if ri == 0 else ""),
              "|---|---|---|" + ("---|" if ri == 0 else "")]
        for r, nm in enumerate(QP):
            row = f"| {nm} | {np.nanmean(qpn[r]):.1f} | {boot((qpz[r, :, ri] - clean[0, :, ri]) / sd, bs)} |"
            if ri == 0:
                row += f" {' / '.join(f'{np.nanmean(qpa[r, hi]):.3f}' for hi in range(len(late)))} |"
            L.append(row)
        L.append("")
    (out / "qk_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), heads=heads, late=late, early=early, read_layers=read_layers, n=len(B), recon=recon.tolist(),
        minutes=round((time.time() - t0) / 60, 1), commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("QK DONE", flush=True)


if __name__ == "__main__":
    main()
