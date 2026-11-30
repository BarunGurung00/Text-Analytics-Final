#!/usr/bin/env bash
# Pull, commit and push the data folder. Safe to run when nothing changed.
# Usage: ./scripts/sync.sh ["optional message"]
set -euo pipefail
cd "$(dirname "$0")/.."

git pull --rebase --autostash || echo "[sync] pull skipped (no remote or offline)"

if [[ -z "$(git status --porcelain data/ 2>/dev/null)" ]]; then
  echo "[sync] no data changes"
  exit 0
fi

rows=0
if [[ -f data/processed/news_scored.csv ]]; then
  rows=$(wc -l < data/processed/news_scored.csv | tr -d ' ')
fi

msg="${1:-data: $(date +%F) ${rows} headlines}"
git add data/
git commit -m "$msg"
git push
echo "[sync] pushed: $msg"
