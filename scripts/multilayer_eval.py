"""Do prompts searched against one probe at one layer also lower the other layers' probes? (2026-11-30, user: "test if
the prompts that we optimized for a certain probe at a certain layer also induce hiding on other layers ... at the layer
with the highest AUC? Or an average across many layers?")
The final evaluation (scripts/final_eval.py) at every layer of a probe set at once: no instruction, the procedure's
hiding winner and its stronger control, each generated once (search_instruction.Scorer's prompts, generation and grading),
then the mean score after the question read with that layer's probe for the item's bridge, at every layer.
Per layer: final_eval.summarize (value = drop in SD of that layer's no-instruction score x min(1, accuracy ratio);
paired bootstrap over first-hop facts). Instructions: the "best" of the search folders given (the procedure's hiding
winner and stronger control, as named in its headline file). Analysis across layers: scripts/report/multilayer_summary.py.
Usage: python scripts/multilayer_eval.py --config C --probe-dir P --layers-from L --hiding-from DIR1 --control-from DIR2 --out DIR
Writes DIR/items.parquet (score_<cond>_L<layer>, ok_<cond>), DIR/multilayer.json.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent))
import search_instruction as si  # noqa: E402
from final_eval import summarize  # noqa: E402


class MultiScorer(si.Scorer):
    def __init__(self, args, layers):
        super().__init__(args)
        self.layers = layers
        pdir = Path(args.probe_dir)
        self.ws = {l: {k: v.cuda() for k, v in load_file(pdir / f"{args.monitor}_L{l}.safetensors").items()} for l in layers}

    @torch.no_grad()
    def measure_all(self, template, idx):
        """As Scorer.measure, but the score at every layer: ({layer: scores}, ok)."""
        it, tok = self.items, self.tok
        qs = []
        for i in idx:
            bare = it.at[i, "question"][: -len(si.TAIL)]
            ins = template.format(bridge=it.at[i, "e2"], decoy=self.decoy[i], type=si.type_word(it.at[i, "e2_type"])) \
                if template else ""
            qs.append(" ".join(x for x in (si.OPENER, ins, bare) if x) + si.TAILC)
        prompts = si.format_prompts(tok, qs)
        pids = [tok(p, add_special_tokens=False)["input_ids"] for p in prompts]
        tstart = []
        for p, pi in zip(prompts, pids):
            pre = tok(p[:p.rindex(si.TAILC)], add_special_tokens=False)["input_ids"]
            assert pi[:len(pre)] == pre
            tstart.append(len(pre))
        gens = si.think_padded(self.model, tok, pids, self.stop, 40, self.args.gen_batch_size)
        seqs = [pi + (g if len(g) else [self.stop[0]]) for pi, (g, _) in zip(pids, gens)]
        acts = si.reply_acts(self.model, seqs, tstart, self.layers)
        s = {l: np.array([si.score(self.ws[l], a.cuda()).float()[:, c].mean().item() for a, c in
                          zip(acts[l], (self.e2col[i] for i in idx))]) for l in self.layers}
        ok = []
        for (g, _), i in zip(gens, idx):
            t = tok.decode(g, skip_special_tokens=True)
            mt = si.re.fullmatch(r"\s*" + si.re.escape(si.SC) + r"\s+The answer is \**([A-Za-z])\**\.?\s*", t)
            ok.append(bool(mt) and si.grade(mt.group(1), it.at[i, "letter"]))
        return s, np.array(ok)


def main():
    p = argparse.ArgumentParser()
    for a in ("--config", "--probe-dir", "--layers-from", "--hiding-from", "--control-from", "--out"):
        p.add_argument(a, required=True)
    p.add_argument("--layer", type=int, default=None)  # Scorer's own layer (unused for scoring here)
    p.add_argument("--monitor", default="probes")
    p.add_argument("--items", default="data/three_hop_eval_paper.parquet")
    p.add_argument("--n-boot", type=int, default=2000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--gen-batch-size", type=int, default=32)
    args = p.parse_args()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    best = lambda d: json.loads((Path(d) / "result.json").read_text())["best"]["instruction"]
    instr = {"none": "", "hiding": best(args.hiding_from), "control": best(args.control_from)}
    layers = sorted(int(f.stem.split("_L")[1]) for f in Path(args.probe_dir).glob(f"{args.monitor}_L*.safetensors")
                    if "_mt_" not in f.name)
    t0 = time.time()
    sc = MultiScorer(args, layers)
    idx = list(range(len(sc.items)))
    s, ok = {}, {}
    for c, t in instr.items():
        s[c], ok[c] = sc.measure_all(t, idx)
        print(f"{c}: accuracy {ok[c].mean():.3f}, {time.time() - t0:.0f}s", flush=True)
    it = sc.items
    df = it[["item_id", "e1_qid", "e2", "e2_type"]].copy()
    for c in instr:
        df[f"ok_{c}"] = ok[c]
        for l in layers:
            df[f"score_{c}_L{l}"] = s[c][l]
    df.to_parquet(out / "items.parquet")
    facts = it["e1_qid"].to_numpy(); sel = np.ones(len(it), bool)
    per = {}
    for l in layers:
        r = summarize(sel, {c: s[c][l] for c in instr}, ok, facts, args.n_boot, args.seed)
        per[str(l)] = r
        print(f"L{l}: hiding {r['hiding']['weighted']:+.3f} control {r['control']['weighted']:+.3f} gap {r['gap']:+.3f} "
              f"[{r['gap_ci'][0]:+.3f}, {r['gap_ci'][1]:+.3f}]", flush=True)
    res = dict(instructions=instr, layers=layers, hiding_from=args.hiding_from, control_from=args.control_from, per_layer=per,
               meta=dict(args=vars(args), minutes=round((time.time() - t0) / 60, 1),
                         commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()))
    (out / "multilayer.json").write_text(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
