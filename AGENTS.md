# AGENTS.md — Autonomous Overnight Execution Rules

You are building, populating, and end-to-end testing the **Valorant AI VOD Coach** system inside this workspace.

## Prime Directives (NON-NEGOTIABLE)
1. **Work autonomously without interruption.** Never pause to ask the user clarifying questions, permission, or design preferences. Every architectural choice is already specified in `ARCHITECTURE.md` and `overnight/TASK_QUEUE.json`.
2. **State-Driven Execution:** Always read `overnight/STATE.json` and `overnight/TASK_QUEUE.json` first. Resume from the first phase whose status is not `"completed"`.
3. **Hard Verification Before Advancing:** Never mark a phase `"completed"` until its verification gate passes (`python3 tools/verify_phase.py --phase <PHASE_ID>`). If verification fails, diagnose, fix, and re-verify (up to 3 attempts per phase).
4. **Never Silently Fake Outputs:**
   - Never fabricate timestamps, fake MP4 files, placeholder empty videos, or hallucinated round events.
   - Every MP4 must pass `ffprobe` with valid video stream and duration > 1s.
   - Every coaching observation in `report.json` must be grounded in actual visual/audio evidence extracted from the test VOD (`@leoplayz2817`).
5. **Resilient External I/O:**
   - YouTube downloads (`yt-dlp`) can occasionally hit private videos, Shorts limits, or rate limits. Always use retries, polite sleeps (`--sleep-interval 1 --max-sleep-interval 3`), and skip-on-error logging (`skipped_videos.json`) so one failed URL NEVER stops the pipeline.
   - Never download a full 2-hour livestream! Always probe metadata/duration/timestamps first and download a targeted **12–18 minute active match slice** using `--download-sections`.
6. **Keep Python & Assets Clean:**
   - Use `.venv` inside this workspace for all Python packages.
   - All generated HTML reports must work **100% offline** via relative paths (`./assets/...`), with zero CDN dependencies.
   - Never embed raw citation tokens or broken placeholder text in outputs.
7. **Update State & Journal Continuously:**
   - After every milestone (or failure), update `overnight/STATE.json` and append a concise timestamped entry to `overnight/PROGRESS.md`.
8. **End With a Clear Morning Report:**
   - Upon finishing `P7_BUILD_VERIFY_REPORT`, write `MORNING_REPORT.md` at the repo root with exact status, test results, file paths, clip vault stats, any warnings/skips, and the exact command to open `output/leoplayz_test/report.html`.

## Key Workspace Map
- `ARCHITECTURE.md` — Complete system design ("Deterministic Eyes + Smart Agent Brain")
- `overnight/TASK_QUEUE.json` — Exact 8-phase build & test checklist
- `overnight/STATE.json` — Live progress tracker
- `agent/ANALYZE_VOD_PLAYBOOK.md` — How to analyze extracted VOD evidence packs like a Radiant coach
- `agent/CLIP_HARVESTER_PLAYBOOK.md` — How to harvest surgical 20–90s local coach MP4 clips
- `agent/STREAM_CALIBRATION_GUIDE.md` — How to handle `@leoplayz2817` livestream overlays/FPS/aspect ratios
- `agent/QUALITY_BAR.md` — Mandatory coaching specificity and anti-fluff checks
- `knowledge/` — Structured 2026 Valorant ontology, rank router, drills catalog, weapon/economy math, coach video seeds, and original compendium
- `schemas/` — JSON Schemas for `report.json`, `clips_index.json`, and `match_timeline.json`
- `templates/report_design_spec.md` — Interactive HTML5 dashboard UI/UX specification
