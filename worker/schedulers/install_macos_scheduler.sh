#!/usr/bin/env bash
# Installs the 6-hour macOS launchd agent for Valorant AI VOD Coach (`com.duvera.valorantvod.worker`).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
TEMPLATE="$SCRIPT_DIR/com.duvera.valorantvod.worker.plist.template"
LAUNCH_AGENTS_DIR="$HOME/Library/LaunchAgents"
DEST_PLIST="$LAUNCH_AGENTS_DIR/com.duvera.valorantvod.worker.plist"

if [[ -x "$REPO_ROOT/.venv/bin/python" ]]; then
  VENV_PYTHON="$REPO_ROOT/.venv/bin/python"
else
  VENV_PYTHON="$(command -v python3)"
fi

mkdir -p "$LAUNCH_AGENTS_DIR" "$REPO_ROOT/logs"
EXTRA_PATH="$HOME/.local/bin"

sed \
  -e "s|__REPO_ROOT__|$REPO_ROOT|g" \
  -e "s|__VENV_PYTHON__|$VENV_PYTHON|g" \
  -e "s|__EXTRA_PATH__|$EXTRA_PATH|g" \
  "$TEMPLATE" > "$DEST_PLIST"

launchctl unload "$DEST_PLIST" >/dev/null 2>&1 || true
launchctl load "$DEST_PLIST"

echo "[OK] Installed and loaded 6-hour macOS launchd worker:"
echo "     Plist: $DEST_PLIST"
echo "     Logs:  $REPO_ROOT/logs/worker_stdout.log"
echo "     Check: launchctl list | grep com.duvera.valorantvod.worker"
