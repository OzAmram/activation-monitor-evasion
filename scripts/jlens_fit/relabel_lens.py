"""Copy of a lens file with config.hf_model_name changed, so the J++ evaluate stage (which refuses a lens fitted on
another model name) can score the released base-model lens on the instruction model. Maps are unchanged.
Usage: python -I relabel_lens.py IN.pt OUT.pt google/gemma-4-31B-it
"""
import sys

import torch

src, dst, name = sys.argv[1:4]
d = torch.load(src, weights_only=True, map_location="cpu", mmap=True)
print("was", d["config"]["hf_model_name"])
d["config"] = dict(d["config"], hf_model_name=name, checkpoint_name=d["config"]["checkpoint_name"] + "_relabelled")
torch.save(d, dst)
print("saved", dst)
