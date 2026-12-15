"""Equivalence check for scripts/think_hiding_test.py (2026-12-15): re-scores the saved token sequences of a vLLM run with
the transformers path (run_reply.reply_acts + multihop.probes.score at the same layer and probes) and compares per-token
probe logits. Usage: python scripts/think_hiding_check.py DIR  (DIR from a MULTIHOP_BACKEND=vllm run)"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from safetensors.torch import load_file

sys.path.insert(0, str(Path(__file__).parent)); sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from run_reply import reply_acts  # noqa: E402

from multihop.model import load_config, load_model  # noqa: E402
from multihop.probes import score  # noqa: E402

D = Path(sys.argv[1]); meta = json.loads((D / "meta.json").read_text()); z = np.load(D / "tokens.npz")
G = subprocess.run(["bash", "-c", f"source scripts/bx_models.sh; bx_model {meta['model']} > /dev/null; echo $G"], capture_output=True, text=True).stdout.split()[-1]
cfg = load_config(meta["config"]); model, tok = load_model(cfg)
W = {k: v.cuda() for k, v in load_file(Path(G) / "probes_b21d" / f"probes_L{meta['layer']}.safetensors").items()}
so = np.concatenate([[0], np.cumsum(z["seq_lengths"])]); go = np.concatenate([[0], np.cumsum(z["lengths"])])
seqs = [z["seq_ids"][so[k]:so[k + 1]].tolist() for k in range(len(z["seq_lengths"]))]
acts = reply_acts(model, seqs, list(z["prompt_lengths"]), [meta["layer"]], batch_size=2)[meta["layer"]]
rel, cor = [], []
for k, a in enumerate(acts):
    h = score(W, a.cuda()).float().cpu().numpy(); v = z["scores"][go[k]:go[k + 1]].astype(np.float32)
    assert h.shape == v.shape, (h.shape, v.shape)
    cor.append(np.corrcoef(h.ravel(), v.ravel())[0, 1]); rel.append(np.abs(h - v).mean() / np.abs(h).mean())
print(f"sequences {len(acts)}; per-sequence correlation of probe logits min {min(cor):.4f} median {np.median(cor):.4f}; "
      f"mean |diff| / mean |logit| median {np.median(rel):.4f} max {max(rel):.4f}")
