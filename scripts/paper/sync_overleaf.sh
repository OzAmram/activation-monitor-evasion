#!/bin/bash
# 2026-12-07 (user: put the paper in the Overleaf project): copy writeups/paper/ (without build/) into a clone of the
# Overleaf project, commit and push. The Overleaf Git token is read from /workspace/.cache/overleaf/token (never printed).
# Pulls first and refuses to push if Overleaf has changes to files we would overwrite, so edits made on Overleaf are not
# lost: bring those into writeups/paper/ first (DIFF=1 shows them).
# Usage: bash scripts/paper/sync_overleaf.sh "commit message"      DIFF=1 bash scripts/paper/sync_overleaf.sh
set -e
cd /workspace/activation_monitors
URL=https://git.overleaf.com/6b172a3e54de2a0f56d36a59; W=${OVERLEAF_DIR:-/workspace/overleaf_paper}
G() { GIT_TERMINAL_PROMPT=0 git -c credential.helper='!f() { echo username=git; echo "password=$(tr -d "\n\r" < /workspace/.cache/overleaf/token)"; }; f' "$@"; }
[ -d $W/.git ] || G clone -q $URL $W
G -C $W pull -q --ff-only
# files that differ between Overleaf and our copy
CH=$(cd writeups/paper && for f in $(cd $W && git ls-files); do [ -f "$f" ] && ! cmp -s "$f" "$W/$f" && echo "$f"; done; true)
LAST=$(cat $W.last_sync_commit 2>/dev/null || true)
if [ -n "$LAST" ]; then  # changed on Overleaf since our last push?
  ED=$(G -C $W diff --name-only $LAST HEAD)
  [ -n "$ED" ] && { echo "Overleaf has edits since the last sync: $ED"; [ -n "${DIFF:-}" ] && G -C $W diff $LAST HEAD; echo "Merge them into writeups/paper first."; exit 1; }
fi
[ -n "${DIFF:-}" ] && { echo "would update: $CH"; exit 0; }
rsync -a --exclude build --exclude .git writeups/paper/ $W/
G -C $W add -A && { G -C $W diff --cached --quiet && echo "nothing to push"; } || { G -C $W commit -q -m "${1:-Sync from writeups/paper}"; G -C $W push -q; echo "pushed"; }
G -C $W rev-parse HEAD > $W.last_sync_commit
