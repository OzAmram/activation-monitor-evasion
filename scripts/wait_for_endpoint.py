"""Poll OpenRouter until a model has a serving endpoint (2026-12-03, user: test Inkling 2 Small once it is served somewhere).
Checks every --every hours; prints the providers and exits when at least one endpoint is listed. Only reads the endpoints
list (no generation, no cost).
Usage: python scripts/wait_for_endpoint.py --model thinkingmachines/inkling-2-small [--every 6]
"""
import argparse
import json
import time
import urllib.error
import urllib.request

ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--every", type=float, default=6)
ap.add_argument("--key-file", default="/workspace/.cache/openrouter/key"); a = ap.parse_args()
key = open(a.key_file).read().strip()
while True:
    try:
        r = urllib.request.Request(f"https://openrouter.ai/api/v1/models/{a.model}/endpoints", headers={"Authorization": f"Bearer {key}"})
        eps = json.load(urllib.request.urlopen(r, timeout=60))["data"].get("endpoints", [])
        if eps:
            print(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "SERVED:", [(e.get("provider_name"), e.get("quantization")) for e in eps], flush=True)
            break
        print(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "no endpoint yet", flush=True)
    except (urllib.error.URLError, urllib.error.HTTPError, KeyError, json.JSONDecodeError) as e:
        print(time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), "check failed:", str(e)[:80], flush=True)
    time.sleep(a.every * 3600)
