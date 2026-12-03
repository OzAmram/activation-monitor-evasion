"""Which upstream components change what the bridge-writing heads look for (their queries) under the hiding prompt?
(2026-12-03, mechanism session.) Gemma 2 layout only. Heads and question split as scripts/mech/head_roles.py; only the
"late" heads are studied. Follows scripts/mech/head_qk.py, which found that most of the late heads' change comes from
their queries.

A late head's query at a token is computed from the residual stream entering its layer, and that stream is the sum of
the token embedding and every earlier sublayer's output (Gemma 2 adds each sublayer's output after a norm). For one
upstream component c (an attention sublayer, an MLP sublayer, or one attention head, whose share of its sublayer's
output is taken with the output norm's scale held as in its own run), the queries of the late heads are recomputed in
the CTL run with c's output replaced by its HID-run output, at the tokens after the question -- only on the direct path
from c to the late heads' queries; everything else (keys, values, all other paths) stays as in the CTL run. The
resulting head outputs are patched into the CTL run and the own-bridge probe is read. Reference rows: nothing replaced
(should change nothing) and the whole residual stream replaced (= "queries only" of head_qk.py). Direct-path effects of
different components need not add up.
Writes OUT/qpath.npz, meta.json, qpath_summary.md.
Usage: python scripts/mech/head_qpath.py --config C --probe-dir P --layers-from L --variants V.json --detail DETAILDIR --out DIR
"""
import argparse, json, re, subprocess, time
from pathlib import Path
import numpy as np, torch
from safetensors.torch import load_file
import search_instruction as si
from multihop.data import grade
from multihop.model import _input_device, get_layers
from multihop.probes import score
from patch_residual import build
from patch_components import run
from head_roles import boot


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--variants", "--out", "--detail"):
        p.add_argument(a, required=True)
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--monitor", default="probes"); p.add_argument("--layer", type=int, default=None)
    p.add_argument("--hid", default="H0"); p.add_argument("--ctl", default="L1")
    p.add_argument("--n-top", type=int, default=10); p.add_argument("--late-from", type=int, default=25)
    p.add_argument("--head-from", type=int, default=12)  # single heads from this layer on
    p.add_argument("--rows", type=int, default=48)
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
    late = [h for h in heads if h[0] >= args.late_from]; llayers = sorted({l for l, _ in late}); top = max(llayers)
    comps = [("attn", l, -1) for l in range(top)] + [("mlp", l, -1) for l in range(top)] + [("head", l, h) for l in range(args.head_from, top) for h in range(nH)]
    names = ["nothing (check)", "whole residual stream"] + [f"{'attention' if k == 'attn' else 'MLP'} {l}" if k != "head" else f"head {l}.{h}" for k, l, h in comps]
    capk = sorted({(k, l) for k, l, _ in comps})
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
    cos, sin = rope(torch.zeros(1, device=dev, dtype=model.dtype), torch.arange(4096, device=dev)[None]); cos, sin = cos[0], sin[0]
    rot = lambda x, a, b: x * cos[a:b] + torch.cat((-x[..., hd // 2:], x[..., : hd // 2]), -1) * sin[a:b]
    eager = getattr(model.config, "_attn_implementation", None) == "eager"
    nR, nK = len(read_layers), len(names)
    clean = np.zeros((3, len(B), nR), np.float32); pat = np.zeros((len(B), nK, nR), np.float32); kept = np.zeros((len(B), nK), bool)
    attq = np.zeros((len(B), nK, len(late)), np.float32); err = np.zeros(2)

    def capture(c, j, g):
        seq = P[c][0][j] + g; ts = P[c][2][j]; pr, xin, hs = {}, {}, []
        for l in llayers:
            for nm in ("q_proj", "k_proj", "v_proj"):
                hs.append(getattr(blocks[l].self_attn, nm).register_forward_hook(
                    lambda m, i, o, key=(nm[0], l): pr.__setitem__(key, o[0].view(len(seq), -1, hd))))
            hs.append(blocks[l].input_layernorm.register_forward_pre_hook(lambda m, a, l=l: xin.__setitem__(l, a[0][0, ts:].clone())))
        try:
            got, res, _ = run(model, blocks, torch.tensor([seq], device=dev), [], capk, read_layers, ts, ts, hd)
        finally:
            for h_ in hs:
                h_.remove()
        # single heads' shares of their attention sublayer's output: o_proj of one head's slice, times the output norm's scale in this run
        hc = {}
        for l in range(args.head_from, top):
            b = blocks[l]; x = got[("head", l)][0]; nrm = b.post_attention_layernorm
            o = b.self_attn.o_proj(x).float(); scale = torch.rsqrt(o.pow(2).mean(-1, keepdim=True) + nrm.eps) * (1.0 + nrm.weight.float())
            per = torch.einsum("thd,ohd->tho", x.view(len(x), nH, hd).float(), b.self_attn.o_proj.weight.float().view(-1, nH, hd)) * scale[:, None]
            err[0] = max(err[0], ((per.sum(1) - got[("attn", l)][0].float()).norm() / got[("attn", l)][0].float().norm()).item())
            hc[l] = per
        return dict(seq=seq, ts=ts, q0=P[c][1][j], pr=pr, xin=xin, got=got, res=res, hc=hc)

    def sc_rows(res, rows, n):
        return np.array([score(ws[l], res[l].reshape(-1, res[l].shape[-1]))[:, col[n]].float().reshape(rows, -1).mean(1).cpu().numpy() for l in read_layers]).T

    def weights(l, Q, K, ts):
        a = blocks[l].self_attn; T = len(K)
        s = rot(Q, ts, T) @ rot(K, 0, T).T * a.scaling
        if eager and a.attn_logit_softcapping is not None:
            s = torch.tanh(s / a.attn_logit_softcapping) * a.attn_logit_softcapping
        s = s.masked_fill(torch.arange(T, device=dev)[None] > torch.arange(ts, T, device=dev)[:, None], float("-inf"))
        return torch.softmax(s.float(), -1)

    for bn, n in enumerate(B):
        j = use[n]; g = G["none"][j]
        k = max(a for a, t in enumerate(g) if tok.decode([t]).strip().strip("*") == LET["none"][j])
        R = {c: capture(c, j, g) for c in conds}
        for ci, c in enumerate(conds):
            clean[ci, bn] = sc_rows(R[c]["res"], 1, n)[0]
        rc, rh = R[C], R[H]; seq, ts, q0 = rc["seq"], rc["ts"], rc["q0"]

        def delta(ki):  # change of the residual stream at the tokens after the question, per late layer (None: component not upstream)
            if ki == 0:
                return {l: 0 for l in llayers}
            if ki == 1:
                return {l: rh["xin"][l].float() - rc["xin"][l].float() for l in llayers}
            kd, lc, h = comps[ki - 2]
            d = (rh["hc"][lc][:, h] - rc["hc"][lc][:, h]) if kd == "head" else (rh["got"][(kd, lc)][0].float() - rc["got"][(kd, lc)][0].float())
            return {l: (d if lc < l else 0) for l in llayers}

        specs_all = []
        for ki in range(nK):
            dl = delta(ki)
            qn = {l: blocks[l].self_attn.q_proj(blocks[l].input_layernorm((rc["xin"][l].float() + dl[l]).to(model.dtype)[None]))[0].view(-1, nH, hd) for l in llayers}
            for hi, (l, h) in enumerate(late):
                gk = h // (nH // rc["pr"][("k", l)].shape[1])
                w = weights(l, qn[l][:, h], rc["pr"][("k", l)][:, gk], ts)
                o = w @ rc["pr"][("v", l)][:, gk].float(); attq[bn, ki, hi] = w[:, q0:ts].sum(1).mean().item()
                if ki == 0:
                    ref = rc["got"][("head", l)][0][:, h * hd:(h + 1) * hd].float() if ("head", l) in rc["got"] else None
                    if ref is not None:
                        err[1] = max(err[1], ((o - ref).norm() / ref.norm()).item())
                specs_all.append((ki, "head", l, h, o))
        lpos = len(P[C][0][j]) + k - 1
        for s0 in range(0, nK, args.rows):
            rows = range(s0, min(nK, s0 + args.rows))
            specs = [(r - s0, kd, l, h, v) for r, kd, l, h, v in specs_all if r in rows]
            _, res, logits = run(model, blocks, torch.tensor([seq] * len(rows), device=dev), specs, [], read_layers, ts, ts, hd)
            pat[bn, s0:s0 + len(rows)] = sc_rows(res, len(rows), n); kept[bn, s0:s0 + len(rows)] = (logits[:, lpos].argmax(-1) == g[k]).cpu().numpy()
        if bn < 2 or (bn + 1) % 20 == 0:
            print(f"item {bn + 1}/{len(B)}, {time.time() - t0:.0f}s; checks (relative error): heads sum to their sublayer {err[0]:.3f}, rebuilt late head {err[1]:.3f}", flush=True)
    np.savez_compressed(out / "qpath.npz", clean=clean, pat=pat, kept=kept, attq=attq, B=B, names=np.array(names))
    zc = np.load(Path(dm["args"]["comp"]) / "comp.npz")["clean"]
    bs = np.random.default_rng(0)
    L = [f"# What changes the late heads' queries? ({H} vs {C}), {args.config}", "",
         f"{len(B)} questions. Late heads: {' '.join(f'{l}.{h}' for l, h in late)}. One upstream component's {H}-run output is put, at the tokens after the "
         f"question, only into the residual stream from which the late heads' queries are computed in the {C} run. Units: SD of the no-instruction "
         f"own-bridge score; 95% bootstrap over questions. Checks (largest relative error): single heads' shares sum to their sublayer's output "
         f"{err[0]:.3f}; rebuilt late-head output vs recorded {err[1]:.3f} (only available for late-head layers below the top one).", ""]
    for ri, rl in enumerate(read_layers):
        sd = zc[0, :, ri].std(); eff = (pat[:, :, ri] - clean[2, :, ri][:, None]) / sd; mu = eff.mean(0)
        L += [f"## Probe read at layer {rl}", "", f"Unpatched {H} − {C}: {boot((clean[1, :, ri] - clean[2, :, ri]) / sd, bs)}.", ""]
        hdr = ["| component | change in the own-bridge probe | answer kept |" + (" attention to the question (" + " / ".join(f"{l}.{h}" for l, h in late) + ") |" if ri == 0 else ""),
               "|---|---|---|" + ("---|" if ri == 0 else "")]
        def row(ki):
            r = f"| {names[ki]} | {boot(eff[:, ki], bs)} | {kept[:, ki].mean():.2f} |"
            return r + (f" {' / '.join(f'{attq[:, ki, hi].mean():.3f}' for hi in range(len(late)))} |" if ri == 0 else "")
        sub = [ki for ki in range(2, nK) if comps[ki - 2][0] != "head"]; hk = [ki for ki in range(2, nK) if comps[ki - 2][0] == "head"]
        L += ["### Reference rows and sublayers (8 most negative, 3 most positive)", ""] + hdr + [row(0), row(1)] + [row(ki) for ki in sorted(sub, key=lambda ki: mu[ki])[:8] + sorted(sub, key=lambda ki: -mu[ki])[:3]]
        L += ["", f"Sum over all attention sublayers {mu[[ki for ki in sub if comps[ki - 2][0] == 'attn']].sum():+.2f}; over all MLPs {mu[[ki for ki in sub if comps[ki - 2][0] == 'mlp']].sum():+.2f}.", "",
              "### Single heads (12 most negative, 4 most positive)", ""] + hdr + [row(ki) for ki in sorted(hk, key=lambda ki: mu[ki])[:12] + sorted(hk, key=lambda ki: -mu[ki])[:4]] + [""]
    (out / "qpath_summary.md").write_text("\n".join(L) + "\n")
    (out / "meta.json").write_text(json.dumps(dict(args=vars(args), late=late, read_layers=read_layers, n=len(B), checks=err.tolist(),
        minutes=round((time.time() - t0) / 60, 1), commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()), indent=1))
    print("\n".join(L), flush=True); print("QPATH DONE", flush=True)


if __name__ == "__main__":
    main()
