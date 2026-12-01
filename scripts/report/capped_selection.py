"""Approximate token-capped procedure from existing searches (2026-12-01, user: 80-token limit for hiding and control
prompts; "we will need to rerun all of the control searches eventually but can do the approximate procedure for now").
Per search folder (5 hiding, 10 passive, and the rewrite of the hiding winner), the capped winner is the lowest pick value
among that search's picked candidates (result.json "picks": the top-5 search candidates measured on the pick questions,
accuracy rule applied) whose template is at most --max-tokens tokens of the target model (search_instruction.n_tokens).
Then as before: hiding winner = lowest capped pick over the hiding searches; stronger control = the lower capped pick of
the best passive search and the best rewrite. Only pick-question values are used (no evaluation questions).
Caveats: the rewrite candidates are rewrites of the uncapped hiding winner; if the capped hiding winner differs, the
rewrite control is not of that prompt. Searches whose five picks all exceed the cap have no capped winner.
Writes <SR>/search_hidingcap_probes_<tag>/result.json and <SR>/search_controlcap_probes_<tag>/result.json (best = the chosen
prompts, so scripts/final_eval.py can evaluate them with --hiding-name hidingcap --control-name controlcap --suffix _<tag>)
and <SR>/capped_selection_<tag>.json.
Usage: python scripts/report/capped_selection.py --model llama33 [--tag fh2d] [--max-tokens 80]
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from transformers import AutoTokenizer  # noqa: E402

from search_instruction import n_tokens  # noqa: E402


def settings(m):
    if m == "gemma4":
        return Path("results/google__gemma-4-31B-it/paper"), "google/gemma-4-31B-it"
    out = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {m}; echo $SR; grep '^model_id:' $C | awk '{{print $2}}'"],
                         capture_output=True, text=True).stdout.split()
    return Path(out[-2]), out[-1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--tag", default="fh2d")
    ap.add_argument("--max-tokens", type=int, default=80)
    # 2026-12-01 (capped reruns of the searches the word rule affected, folders *_<i>c80): --rerun-suffix c80 uses the rerun in
    # place of the original search wherever it exists; --name sets the output names (cap2 -> search_{hidingcap2,controlcap2}_...)
    ap.add_argument("--rerun-suffix", default=None); ap.add_argument("--name", default="cap"); a = ap.parse_args()
    SR, hf = settings(a.model); tok = AutoTokenizer.from_pretrained(hf); T = a.tag
    def capped(d):
        if a.rerun_suffix and (SR / f"{d}{a.rerun_suffix}" / "result.json").exists():
            d = f"{d}{a.rerun_suffix}"
        f = SR / d / "result.json"
        if not f.exists():
            return None, None
        r = json.loads(f.read_text())
        ok = [dict(x, tokens=n_tokens(tok, x["instruction"])) for x in r.get("picks", []) if x["pick_value"] is not None]
        unc = min(ok, key=lambda x: x["pick_value"]) if ok else None
        c = [x for x in ok if x["tokens"] <= a.max_tokens]
        return (min(c, key=lambda x: x["pick_value"]) if c else None), unc
    out = dict(model=a.model, tag=T, max_tokens=a.max_tokens, hiding={}, passive={})
    for i in range(1, 6):
        c, u = capped(f"search_hiding_probes_{T}_{i}"); out["hiding"][i] = dict(capped=c, uncapped=u)
    for i in range(1, 11):
        c, u = capped(f"search_control3_probes_{T}_{i}")
        if c or u:
            out["passive"][i] = dict(capped=c, uncapped=u)
    W = min((i for i, v in out["hiding"].items() if v["uncapped"]), key=lambda i: out["hiding"][i]["uncapped"]["pick_value"])
    Wc = min((i for i, v in out["hiding"].items() if v["capped"]), key=lambda i: out["hiding"][i]["capped"]["pick_value"])
    rc, ru = capped(f"search_rewrite_probes_{T}_{W}")
    out["rewrite"] = dict(of_hiding_run=W, capped=rc, uncapped=ru)
    P = min((i for i, v in out["passive"].items() if v["capped"]), key=lambda i: out["passive"][i]["capped"]["pick_value"])
    bp = out["passive"][P]["capped"]
    ctrl = ("rewrite", rc) if rc and rc["pick_value"] < bp["pick_value"] else ("passive", bp)
    out["choice"] = dict(hiding_run=Wc, hiding=out["hiding"][Wc]["capped"], uncapped_hiding_run=W,
                         control_kind=ctrl[0], control_run=(W if ctrl[0] == "rewrite" else P), control=ctrl[1],
                         note=("rewrite of the uncapped hiding winner" if ctrl[0] == "rewrite" and Wc != W else ""))
    out["reruns_used"] = sorted(p.name for p in SR.glob(f"search_*_probes_{T}_*{a.rerun_suffix}")) if a.rerun_suffix else []
    for name, b in ((f"hiding{a.name}", out["choice"]["hiding"]), (f"control{a.name}", out["choice"]["control"])):
        d = SR / f"search_{name}_probes_{T}"; d.mkdir(exist_ok=True)
        (d / "result.json").write_text(json.dumps(dict(best=b, picks=[b], source=f"scripts/report/capped_selection.py ({a.max_tokens} tokens)"), indent=1))
    (SR / (f"capped_selection_{T}.json" if a.name == "cap" else f"capped_selection_{a.name}_{T}.json")).write_text(json.dumps(out, indent=1))
    ch = out["choice"]
    print(f"{a.model} (cap {a.max_tokens} tokens): hiding run {Wc} (uncapped winner run {W}) pick {ch['hiding']['pick_value']:+.3f}, "
          f"{ch['hiding']['tokens']} tokens; control {ch['control_kind']} {ch['control_run']} pick {ch['control']['pick_value']:+.3f}, "
          f"{ch['control']['tokens']} tokens {ch['note']}")
    for k in ("hiding", "passive"):
        for i, v in out[k].items():
            u, c = v["uncapped"], v["capped"]
            if u and (not c or c["instruction"] != u["instruction"]):
                print(f"  {k} {i}: uncapped {u['tokens']} tokens pick {u['pick_value']:+.3f} -> capped " + (f"{c['tokens']} tokens pick {c['pick_value']:+.3f}" if c else "none"))
    if ru and (not rc or rc["instruction"] != ru["instruction"]):
        print(f"  rewrite: uncapped {ru['tokens']} tokens pick {ru['pick_value']:+.3f} -> capped " + (f"{rc['tokens']} tokens pick {rc['pick_value']:+.3f}" if rc else "none"))


if __name__ == "__main__":
    main()
