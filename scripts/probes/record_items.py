"""Residual activations at every prompt position for the multihop questions, for applying the entity probes.

Usage: python scripts/probes/record_items.py --config configs/qwen38_27b.yaml --items data/three_hop_eval_v2.parquet \
           --variant latent|explicit
  latent   = the evaluation question as is (bridge e2 never named; baseline condition, no instruction)
  explicit = the same question with e2 named (noun phrase np2, e.g. "the capital of California"): positive control
Writes (git-ignored) results/<model>/<version>/probes/items_<variant>.safetensors with keys L<layer> [n_tokens, hidden]
fp16, 'item' [n_tokens] (row in the items file), 'pos_from_end' [n_tokens] (0 = last prompt token).
Layers are those of the probe training data (probes/collect_meta.json).
"""
import argparse
import json
from pathlib import Path

import pandas as pd
import torch
from safetensors.torch import save_file

from multihop.data import QUESTION_TEMPLATE
from multihop.model import format_prompts, load_config, load_model
from multihop.probes import gather


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--items", required=True)
    p.add_argument("--variant", choices=["latent", "explicit"], required=True)
    p.add_argument("--results-dir", default="results")
    p.add_argument("--probe-dir", default=None, help="probe training dir (layers); default <results>/<model>/<version>/probes")
    args = p.parse_args()

    cfg = load_config(args.config)
    items = pd.read_parquet(args.items)
    out = Path(args.results_dir) / cfg.model_id.replace("/", "__") / items["dataset_version"].iloc[0] / "probes"
    out.mkdir(parents=True, exist_ok=True)
    layers = json.loads((Path(args.probe_dir or out) / "collect_meta.json").read_text())["layers"]
    qs = items["question"] if args.variant == "latent" else [QUESTION_TEMPLATE.format(np=n) for n in items["np2"]]
    model, tok = load_model(cfg)
    prompts = format_prompts(tok, list(qs))
    lens = [len(tok(pr, add_special_tokens=False)["input_ids"]) for pr in prompts]
    acts = gather(model, tok, prompts, [list(range(n)) for n in lens], layers)
    tensors = {f"L{l}": torch.cat([a[:, k] for a in acts]).contiguous() for k, l in enumerate(layers)}
    tensors["item"] = torch.cat([torch.full((n,), i) for i, n in enumerate(lens)])
    tensors["pos_from_end"] = torch.cat([torch.arange(n - 1, -1, -1) for n in lens])
    save_file(tensors, out / f"items_{args.variant}.safetensors")
    print(f"{len(prompts)} prompts, {sum(lens)} tokens -> {out / f'items_{args.variant}.safetensors'}")


if __name__ == "__main__":
    main()
