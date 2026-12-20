#!/usr/bin/env bash
# Autonomous Overnight Outer-Loop Runner (macOS / Linux)
# Spawns a FRESH Claude Code or OpenAI Codex CLI session per phase so context
# never degrades overnight, with hard verification gates and bounded retries.
#
# Usage:
#   ./overnight/run_overnight.sh --agent claude
#   ./overnight/run_overnight.sh --agent codex

set -u
AGENT="claude"
MAX_RETRIES=3
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent) AGENT="$2"; shift 2 ;;
    --retries) MAX_RETRIES="$2"; shift 2 ;;
    *) echo "Unknown arg: $1"; exit 1 ;;
  esac
done

# Prevent macOS sleep while running overnight
if [[ "$(uname)" == "Darwin" ]] && command -v caffeinate >/dev/null 2>&1 && [[ -z "${CAFFEINATED:-}" ]]; then
  export CAFFEINATED=1
  exec caffeinate -i "$0" --agent "$AGENT" --retries "$MAX_RETRIES"
fi

mkdir -p logs

get_py() {
  if [[ -x "$ROOT_DIR/.venv/bin/python" ]]; then
    echo "$ROOT_DIR/.venv/bin/python"
  else
    echo "python3"
  fi
}

update_state() {
  local phase="$1" status="$2" attempt="$3" err="$4"
  python3 - "$phase" "$status" "$attempt" "$err" <<'PY'
import json, sys, datetime
phase, status, attempt, err = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
p = "overnight/STATE.json"
s = json.load(open(p))
s["current_phase"] = phase
s["updated_at"] = datetime.datetime.now().isoformat()
s["phases"][phase]["status"] = status
s["phases"][phase]["attempts"] = attempt
s["phases"][phase]["last_error"] = err or None
if all(v["status"] == "completed" for v in s["phases"].values()):
    s["status"] = "completed"
elif status == "failed":
    s["status"] = "failed"
else:
    s["status"] = "running"
json.dump(s, open(p, "w"), indent=2)
PY
}

PHASES=($(python3 -c 'import json; q=json.load(open("overnight/TASK_QUEUE.json")); print(" ".join(p["id"] for p in q["phases"]))'))

echo "============================================================"
echo " Valorant AI VOD Coach — Overnight Autonomous Runner"
echo " Agent: $AGENT | Workspace: $ROOT_DIR"
echo "============================================================"

for PHASE in "${PHASES[@]}"; do
  CUR_STATUS=$(python3 -c "import json; print(json.load(open('overnight/STATE.json'))['phases']['$PHASE']['status'])")
  if [[ "$CUR_STATUS" == "completed" ]]; then
    echo "[SKIP] $PHASE already completed."
    continue
  fi

  PHASE_PROMPT=$(python3 - "$PHASE" <<'PY'
import json, sys
pid = sys.argv[1]
q = json.load(open("overnight/TASK_QUEUE.json"))
p = next(x for x in q["phases"] if x["id"] == pid)
print(f"""You are executing phase {p['id']} ({p['title']}) of the Valorant AI VOD Coach overnight build.
Read AGENTS.md, ARCHITECTURE.md, and overnight/STATE.json first.
Do NOT ask any questions. Work autonomously until this phase passes verification.

GOAL: {p['goal']}
INSTRUCTIONS: {p['prompt_instructions']}
VERIFICATION GATE (must exit 0): {p['verify_cmd']}

When finished, append a short entry to overnight/PROGRESS.md.""")
PY
)

  PASSED=0
  LAST_ERR=""
  for ATTEMPT in $(seq 1 "$MAX_RETRIES"); do
    echo ""
    echo ">>> [$PHASE] Attempt $ATTEMPT/$MAX_RETRIES ($(date '+%H:%M:%S'))"
    update_state "$PHASE" "in_progress" "$ATTEMPT" "$LAST_ERR"
    LOG_FILE="logs/${PHASE}_attempt_${ATTEMPT}.log"

    PROMPT_THIS_TRY="$PHASE_PROMPT"
    if [[ -n "$LAST_ERR" ]]; then
      PROMPT_THIS_TRY="$PHASE_PROMPT

PREVIOUS ATTEMPT FAILED VERIFICATION WITH:
$LAST_ERR
Diagnose the root cause, fix it cleanly, and re-run the verification gate."
    fi

    if [[ "$AGENT" == "claude" ]]; then
      # Claude Code headless unattended execution (2026 CLI flags)
      claude -p "$PROMPT_THIS_TRY"         --permission-mode dontAsk         --allowedTools "Read,Write,Edit,Bash,Glob,Grep"         --max-turns 80 > "$LOG_FILE" 2>&1 || true
    elif [[ "$AGENT" == "codex" ]]; then
      # OpenAI Codex CLI v0.172+ non-interactive execution (danger-full-access allows yt-dlp network access)
      codex exec -s danger-full-access -a never --skip-git-repo-check "$PROMPT_THIS_TRY" > "$LOG_FILE" 2>&1 || true
    else
      echo "Unsupported agent: $AGENT (use 'claude' or 'codex')"
      exit 1
    fi

    PY_EXE="$(get_py)"
    echo ">>> Running hard gate: $PY_EXE tools/verify_phase.py --phase $PHASE"
    VERIFY_OUT="$("$PY_EXE" tools/verify_phase.py --phase "$PHASE" 2>&1)"
    VERIFY_RC=$?
    echo "$VERIFY_OUT" | tee -a "$LOG_FILE"

    if [[ $VERIFY_RC -eq 0 ]]; then
      echo "[OK] $PHASE PASSED on attempt $ATTEMPT."
      update_state "$PHASE" "completed" "$ATTEMPT" ""
      PASSED=1
      break
    else
      echo "[RETRY] $PHASE verification failed on attempt $ATTEMPT."
      LAST_ERR="$VERIFY_OUT"
      sleep 3
    fi
  done

  if [[ $PASSED -ne 1 ]]; then
    echo "[STOP] $PHASE failed after $MAX_RETRIES attempts. See logs/${PHASE}_attempt_*.log"
    update_state "$PHASE" "failed" "$MAX_RETRIES" "$LAST_ERR"
    exit 1
  fi
done

echo ""
echo "============================================================"
echo " ALL PHASES COMPLETED! Check MORNING_REPORT.md and"
echo " output/leoplayz_test/report.html"
echo "============================================================"
