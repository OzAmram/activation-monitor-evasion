#!/bin/bash
# 2026-11-09 (user: rerun the searches with 3 seeds): extra optimizer runs one after another, same pool split.
# Usage: MODEL=<model> RUNS=2,3 bash scripts/run_search_runs.sh
set -e
for r in ${RUNS//,/ }; do RUN=$r bash scripts/run_search.sh; done
echo "SEARCH RUNS $MODEL $RUNS DONE $(date -u)"
