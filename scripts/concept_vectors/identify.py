"""Entity-specificity check without steering: can a held-out context's activation be matched to the right entity?

For each layer and each template t: entity vectors = mean over the other templates of the name-token activations,
minus the same-group mean; query = the activation for template t, minus the same-group mean for t. Top-1 accuracy of
cosine nearest neighbour among all entities of the same group (test + contrast, ~80-90 candidates, chance ~1-2%).
Usage: uv run python scripts/concept_vectors/identify.py
"""
import pandas as pd
import torch
from safetensors.torch import load_file

OUT = "results/Qwen__Qwen3.8-27B/v2/concept_vectors"
ACT_LAYERS = [4, 8, 12, 16, 20, 24, 28, 32, 40, 48]
ent = pd.read_parquet(f"{OUT}/entities.parquet")
A = load_file(f"{OUT}/acts_name.safetensors")["acts"]  # [n, T, L, H]
T = A.shape[1]
for li, l in enumerate(ACT_LAYERS):
    a = A[:, :, li].float()
    hits, n = 0, 0
    for g, sub in ent.groupby("group"):
        x = a[torch.tensor(sub.index.to_numpy())]  # [m, T, H]
        x = x - x.mean(0, keepdim=True)  # same-group mean per template
        for t in range(T):
            keep = [s for s in range(T) if s != t]
            v = torch.nn.functional.normalize(x[:, keep].mean(1), dim=-1)
            q = torch.nn.functional.normalize(x[:, t], dim=-1)
            hits += (q @ v.T).argmax(1).eq(torch.arange(len(sub))).sum().item()
            n += len(sub)
    print(f"layer {l}: held-out-template identification top-1 = {hits / n:.3f} (n={n})")
