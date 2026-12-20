#!/usr/bin/env bash
# Installs an idempotent 6-hour cron entry (`0 */6 * * *`) for the Valorant VOD Coach worker on Linux.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

if [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then
  VENV_PYTHON="$REPO_ROOT/.venv/bin/python"
else
  VENV_PYTHON="$(command -v python3)"
fi

mkdir -p "$REPO_ROOT/logs"
CRON_TAG="# valorantvod-duvera-6h-worker"
CRON_CMD="0 */6 * * * cd \"$REPO_ROOT\" && PATH=\"\$HOME/.local/bin:/usr/local/bin:/usr/bin:/bin\" \"$VENV_PYTHON\" \"$REPO_ROOT/worker/poll_queue.py\" >> \"$REPO_ROOT/logs/worker_cron.log\" 2>&1 $CRON_TAG"

( crontab -l 2>/dev/null | grep -v "$CRON_TAG" || true; echo "$CRON_CMD" ) | crontab -

echo "[OK] Installed 6-hour Linux cron job:"
crontab -l | grep "$CRON_TAG"
