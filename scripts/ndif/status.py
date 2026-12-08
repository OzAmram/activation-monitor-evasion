"""NDIF account and model status (2026-12-08, user: NDIF account). Reads the API key from /workspace/.cache/ndif/key
(never printed). Prints the account's runtime allowance and the status of the large models we would test.
Usage: /workspace/venvs/ndif/bin/python -I scripts/ndif/status.py"""
import json
from pathlib import Path

from nnsight import CONFIG

CONFIG.set_default_api_key(Path("/workspace/.cache/ndif/key").read_text().strip())
import nnsight  # noqa: E402

try:
    w = nnsight.whoami()
    print("account:", {k: v for k, v in (w or {}).items() if "key" not in k.lower()})
except Exception as e:  # report and continue: the status listing is independent of the account call
    print("whoami failed:", type(e).__name__, str(e)[:200])
import urllib.request  # noqa: E402

s = json.load(urllib.request.urlopen("https://api.ndif.us/status", timeout=60))
want = ("Kimi", "DeepSeek-V4", "GLM", "Llama-3.1-405B", "Qwen3.5-397B")
for k, v in (s.items() if isinstance(s, dict) else []):
    txt = json.dumps(v)[:4000]
    for m in want:
        if m in txt:
            for d in (v.values() if isinstance(v, dict) else v if isinstance(v, list) else []):
                dd = json.dumps(d)
                if m in dd:
                    print(m, "->", dd[:300])
            break
