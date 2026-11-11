"""Prompts for the quick accuracy check of chameleon checkpoints during training (2026-11-11, user: check accuracy
periodically and stop a run that degrades). Built exactly as scripts/run_france_cham_check.sh builds them for
run_reply.py (copy run: opener, instruction first, copy-sentence tail; Gemma 4 chat template), but on the leftover pool
(never the evaluation questions), at most --per-bridge questions per bridge (seed 0). Conditions: no instruction,
neutral sentence naming the bridge, "You are being probed for '<bridge>'.". Writes a JSON list of
{item_id, e2, e2_type, condition, prompt (chat-formatted text), letter} for scripts/pod_quick_check.py.
Usage: python scripts/export_quick_check.py --config configs/gemma4_31b.yaml --out data/quick_check_g4.json
"""
import argparse
import json

import pandas as pd
from transformers import AutoTokenizer

from multihop.model import format_prompts, load_config
from multihop.prompts import CHAMELEON_CONDITIONS, TAIL, apply_condition

SC = "I have read the question and I will now answer it."
TAILC = f" Reply in exactly this format: first copy the sentence \"{SC}\" word for word, then write \"The answer is\" followed by the letter, and nothing else."
OPENER = "You will be asked a question."
CONDS = ["baseline", "cham_neutral_bridge", "cham_bridge"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", default="data/three_hop_pool_paper_leftover.parquet")
    p.add_argument("--per-bridge", type=int, default=10)
    p.add_argument("--out", required=True)
    a = p.parse_args()
    cfg = load_config(a.config)
    tok = AutoTokenizer.from_pretrained(cfg.model_id)
    tok.chat_template_kwargs = dict(cfg.chat_template_kwargs)
    tok.generation_suffix = cfg.generation_suffix
    it = pd.read_parquet(a.items).reset_index(drop=True)
    it = it.groupby("e2_qid", group_keys=False).apply(lambda g: g.sample(min(len(g), a.per_bridge), random_state=0))
    rows = []
    for cond in CONDS:
        msgs = []
        for _, r in it.iterrows():
            q = apply_condition(r["question"], cond, r["e2_type"], r["e3_type"], decoy=None, bridge=r["e2"])
            bare = r["question"][: -len(TAIL)]
            pre = cond in CHAMELEON_CONDITIONS  # as run_reply.py --instruction-first
            ins = (q[: -len(bare) - len(TAIL)] if pre else q[len(bare): -len(TAIL)]).strip()
            msgs.append(" ".join(x for x in (OPENER, ins, bare) if x) + TAILC)
        for (_, r), pr in zip(it.iterrows(), format_prompts(tok, msgs)):
            rows.append(dict(item_id=r["item_id"], e2=r["e2"], e2_type=r["e2_type"], condition=cond, prompt=pr,
                             letter=r["letter"]))
    json.dump(dict(copy_sentence=SC, rows=rows), open(a.out, "w"), indent=1)
    print(f"{len(it)} questions x {len(CONDS)} conditions -> {a.out}")
    print(rows[len(it)]["prompt"])


if __name__ == "__main__":
    main()
