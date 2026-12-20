#!/usr/bin/env bash
# Reusable End-to-End Valorant VOD Coaching CLI (macOS / Linux / Git Bash)
# Usage:
#   ./analyze.sh --url "https://www.youtube.com/watch?v=..." --rank Gold --agent claude
#   ./analyze.sh --url "https://drive.google.com/file/d/..." --rank Diamond --match-id my_match --agent codex

set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

URL=""
RANK="Gold"
AGENT="claude"
MATCH_ID="match_$(date +%Y%m%d_%H%M%S)"
START_SEC=""
DURATION_SEC=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --url) URL="$2"; shift 2 ;;
    --rank) RANK="$2"; shift 2 ;;
    --agent) AGENT="$2"; shift 2 ;;
    --match-id) MATCH_ID="$2"; shift 2 ;;
    --start-sec) START_SEC="$2"; shift 2 ;;
    --duration-sec) DURATION_SEC="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 1 ;;
  esac
done

if [[ -z "$URL" ]]; then
  echo "Usage: ./analyze.sh --url <YOUTUBE_OR_GDRIVE_OR_LOCAL_MP4> [--rank Gold] [--match-id id] [--agent claude|codex|extract-only]" >&2
  exit 1
fi

if [[ -x ".venv/bin/python" ]]; then
  PY=".venv/bin/python"
elif [[ -x ".venv/Scripts/python.exe" ]]; then
  PY=".venv/Scripts/python.exe"
else
  PY="python3"
fi

VOD_PATH="work/${MATCH_ID}/source_vod.mp4"
META_PATH="work/${MATCH_ID}/source_vod_meta.json"
TIMELINE_PATH="work/${MATCH_ID}/match_timeline.json"
OUT_DIR="output/${MATCH_ID}"

INGEST_ARGS=(--url "$URL" --output "$VOD_PATH" --meta-out "$META_PATH")
[[ -n "$START_SEC" ]] && INGEST_ARGS+=(--start-sec "$START_SEC")
[[ -n "$DURATION_SEC" ]] && INGEST_ARGS+=(--duration-sec "$DURATION_SEC")

echo "[1/4] Ingesting VOD -> $VOD_PATH"
"$PY" tools/ingest_vod.py "${INGEST_ARGS[@]}"

echo "[2/4] Segmenting rounds & combat events -> $TIMELINE_PATH"
"$PY" tools/segment_rounds.py --video "$VOD_PATH" --match-id "$MATCH_ID" --source-url "$URL" --output "$TIMELINE_PATH"

echo "[3/4] Extracting multimodal evidence packs (buy HUDs, minimap strips, filmstrips, clips)..."
"$PY" tools/extract_evidence.py --timeline "$TIMELINE_PATH"

if [[ "$AGENT" == "extract-only" ]]; then
  echo "[DONE] Evidence packs ready in work/${MATCH_ID}/."
  exit 0
fi

COACH_PROMPT="Analyze the extracted Valorant VOD in work/${MATCH_ID}/ (player stated rank: ${RANK}, source: ${URL}). Strictly follow agent/ANALYZE_VOD_PLAYBOOK.md and agent/QUALITY_BAR.md. Visually inspect every round's buy_phase.jpg, minimap_strip.jpg, and event filmstrips, write ${OUT_DIR}/report.json conforming to schemas/report_schema.json, render telestrator PNGs via tools/annotate_frame.py --report ${OUT_DIR}/report.json --video ${VOD_PATH}, compile ${OUT_DIR}/report.html via tools/build_html_report.py --report ${OUT_DIR}/report.json --output-dir ${OUT_DIR}, and verify with tools/verify_pipeline.py --report-dir ${OUT_DIR}."

echo "[4/4] Running AI VOD Coach ($AGENT) -> ${OUT_DIR}/report.html"
if [[ "$AGENT" == "claude" ]]; then
  claude -p "$COACH_PROMPT" --permission-mode dontAsk --allowedTools "Read,Write,Edit,Bash,Glob,Grep"
elif [[ "$AGENT" == "codex" ]]; then
  codex exec -s danger-full-access -a never --skip-git-repo-check "$COACH_PROMPT"
else
  echo "Unsupported --agent '$AGENT' (use claude, codex, or extract-only)." >&2
  exit 1
fi

"$PY" tools/verify_pipeline.py --report-dir "$OUT_DIR"
echo "[SUCCESS] Offline coaching dashboard ready: ${OUT_DIR}/report.html"
