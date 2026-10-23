import importlib.util
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import roc_auc_score

from multihop.probes import auroc_per_class, fire_threshold, score, train_ovr


def test_auroc_matches_sklearn():
    g = torch.Generator().manual_seed(0)
    s = torch.randn(500, 4, generator=g)
    y = torch.randint(-1, 4, (500,), generator=g)
    s[y == 2, 2] += 1.0
    au = auroc_per_class(s, y)
    for c in range(4):
        assert abs(au[c].item() - roc_auc_score((y == c).numpy(), s[:, c].numpy())) < 1e-5


def test_fire_threshold_fpr():
    neg = np.random.default_rng(0).normal(size=1000)
    t = fire_threshold(neg, 0.01)
    assert (neg > t).mean() <= 0.01
    assert (neg >= t).mean() > 0.01 - 1e-9


def test_train_ovr_separates_classes():
    g = torch.Generator().manual_seed(0)
    centers = torch.randn(5, 32, generator=g) * 3
    y = torch.randint(-1, 5, (3000,), generator=g)
    x = torch.randn(3000, 32, generator=g) + torch.where(y[:, None] >= 0, centers[y.clamp_min(0)], torch.zeros(32))
    pr = train_ovr(x.half(), y, 5, weight_decay=1e-3, epochs=20, batch=512, lr=1e-2)
    assert auroc_per_class(score(pr, x), y).min() > 0.99


def test_aggregate():
    spec = importlib.util.spec_from_file_location("ev", Path(__file__).parents[1] / "scripts/probes/eval_probes.py")
    ev = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ev)
    # two items: lengths 3 and 2; scores for one probe = position index within the prompt
    item = torch.tensor([0, 0, 0, 1, 1])
    pfe = torch.tensor([2, 1, 0, 1, 0])
    s = torch.tensor([[1.], [2.], [3.], [5.], [4.]])
    a = ev.aggregate(s, item, pfe, 2, k=2)
    assert a["last"][:, 0].tolist() == [3, 4]
    assert a["mean"][:, 0].tolist() == [2.5, 4.5]
    assert a["max"][:, 0].tolist() == [3, 5]
    assert a["max_all"][:, 0].tolist() == [3, 5]
