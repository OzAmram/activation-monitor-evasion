#!/bin/bash
# 2026-11-25: both Llama probe sets for the copy-protocol layer check (one pod job; see scripts/run_layersel_copy_all.sh)
set -e
bash scripts/run_layersel_copy.sh llama33 x
bash scripts/run_layersel_copy.sh llama33 d
