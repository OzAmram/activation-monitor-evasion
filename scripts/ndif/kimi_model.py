"""Kimi K2.5 through NDIF (2026-12-08, user: run on NDIF; OK to run Moonshot's custom code locally). nnsight builds a
weightless local copy to trace against; the forward passes run on NDIF. Moonshot's code is pinned to the revision that
was reviewed (scanned 2026-12-08: no network, shell or dynamic-code use). Its config forces flash attention, which is not
installed here and does not change module names, so the local copy uses eager attention.
Needs /workspace/venvs/ndif_tf4 (nnsight 0.8.4, transformers 4.57.1: Moonshot's code does not import under transformers 5)."""
import os
from pathlib import Path

os.environ.pop("HF_HUB_ENABLE_HF_TRANSFER", None)
from nnsight import CONFIG, LanguageModel  # noqa: E402
from transformers import AutoConfig  # noqa: E402

REPO, REV = "moonshotai/Kimi-K2.5", "94b44e57fb4797fde1c1872bed70aef3c93a07f6"


def load():
    CONFIG.set_default_api_key(Path("/workspace/.cache/ndif/key").read_text().strip())
    cfg = AutoConfig.from_pretrained(REPO, revision=REV, trust_remote_code=True)

    def fix(c):
        if hasattr(c, "_attn_implementation"):
            c._attn_implementation = "eager"
        for k in ("text_config", "vision_config"):
            if getattr(c, k, None) is not None:
                fix(getattr(c, k))
    fix(cfg)
    return LanguageModel(REPO, revision=REV, trust_remote_code=True, config=cfg)
