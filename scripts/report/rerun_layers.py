"""Models rerun at a different probe layer (2026-12-10, user: middle-band layer rule, scripts/report/select_layer_copy.py).
The reports read these models' rerun outputs: headline <G>/fh2d<L>topicpaired_headline_d.json, all-probe runs
<G>/mech/allprobes_*_L<L>, every-layer run <G>/final_probes_d_multilayer_fh2d<L>topic. The superseded headline is kept in
<G>/superseded_layer<old>/ so that globs over <G>/*topicpaired_headline_d.json find only the current one.
"""
from pathlib import Path

RERUN = {"gemma4_26b_a4b": 20, "llama33": 40}  # old layers 6 and 44


def headline(G, key):
    return Path(G) / (f"fh2d{RERUN[key]}topicpaired_headline_d.json" if key in RERUN else "fh2dtopicpaired_headline_d.json")


def mech(G, key, d):
    return Path(G) / "mech" / (f"{d}_L{RERUN[key]}" if key in RERUN else d)


def multilayer(G, key):
    return Path(G) / f"final_probes_d_multilayer_fh2d{RERUN[key]}topic" if key in RERUN else None
