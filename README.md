# Valorant AI VOD Coach — Autonomous Agent Build & Analysis Kit

An **agent-native** automated Valorant VOD coaching system designed specifically for smart coding/multimodal agents (**Claude Code**, **OpenAI Codex CLI**, and **Antigravity**).

Instead of training brittle ML models from scratch, this system uses **lightweight deterministic Python tools** (`yt-dlp`, `ffmpeg`, OpenCV, optional OCR/Whisper) to extract compact visual/audio evidence packs (buy-phase snapshots, minimap trajectories, high-FPS gunfight filmstrips, sliced MP4 clips), and lets the **AI agent itself** act as the Radiant-level VOD reviewer, coach-clip matcher, telestrator annotator, and HTML dashboard builder.

---

## What Happens Overnight
When launched unattended, the agent executes **8 resumable, self-verified phases (`P0` -> `P7`)**:
1. **`P0_ENV_SETUP`**: Verifies `python3`, `ffmpeg`, `ffprobe`, `yt-dlp`, builds `.venv`, installs dependencies.
2. **`P1_COACH_CLIP_VAULT`**: Mines subtitles from the 8 coaching channels seeded in `knowledge/coach_video_seeds.json`, surgically downloads short 20–90s concept & drill clips into `coach_clips/` as H.264/AAC MP4s, verifies playback via `ffprobe`, and builds `coach_clips/clips_index.json`.
3. **`P2_CORE_TOOLKIT`**: Builds `tools/ingest_vod.py`, `tools/segment_rounds.py`, `tools/extract_evidence.py`, and `tools/annotate_frame.py`.
4. **`P3_REPORT_AND_VERIFY`**: Builds `tools/build_html_report.py`, offline interactive `templates/report.html.j2`, `tools/verify_pipeline.py`, and reusable `analyze.sh` / `analyze.ps1`.
5. **`P4_TEST_VOD_DOWNLOAD`**: Automatically pulls a 12–18 minute active Valorant match slice (6–10 playable rounds, skipping lobby/queue) from `https://www.youtube.com/@leoplayz2817/streams` into `test_data/`.
6. **`P5_EXTRACT_AND_CALIBRATE`**: Runs round segmentation & evidence extraction on the `@leoplayz2817` test VOD, visually inspects frames for stream overlays/facecam/aspect ratio, calibrates HUD ROIs if needed, and produces clean round/event evidence packs.
7. **`P6_FULL_AGENT_COACHING`**: Performs an expert round-by-round VOD review using `knowledge/mechanics_ontology.json`, `knowledge/rank_router.json`, and `knowledge/drills_catalog.json`, writes `output/leoplayz_test/report.json`, slices exact player MP4 clips, renders annotated "What Was Expected" freeze-frames, and maps local `coach_clips/*.mp4` drills.
8. **`P7_BUILD_VERIFY_REPORT`**: Generates `output/leoplayz_test/report.html`, runs full automated validation (`tools/verify_pipeline.py`), and writes `MORNING_REPORT.md`.

---

## Quickstart: Run Overnight Without Interruption

### Option A — macOS / Linux (Recommended: Fresh Context Per Phase)
```bash
chmod +x overnight/run_overnight.sh
# Using Claude Code:
./overnight/run_overnight.sh --agent claude

# OR using OpenAI Codex CLI (v0.172+):
./overnight/run_overnight.sh --agent codex
```
> On macOS, `run_overnight.sh` automatically wraps execution in `caffeinate -i` so your Mac does not sleep mid-run.

### Option B — Windows PowerShell (Fresh Context Per Phase)
```powershell
# Using Claude Code:
.\overnight\run_overnight.ps1 -Agent claude

# OR using OpenAI Codex CLI:
.\overnight\run_overnight.ps1 -Agent codex
```

### Option C — Antigravity / Single-Session Interactive IDE Agent
1. Open this folder (`valorant-vod-coach/`) in **Antigravity**, **Claude Code**, or **Codex**.
2. Set terminal/command approval to autonomous / auto-accept for this workspace.
3. Paste the contents of **`MASTER_PROMPT.md`** and walk away.

---

## Analyzing Any Future VOD (After Overnight Build Completes)
```bash
# YouTube URL or Google Drive URL + player rank:
./analyze.sh --url "https://www.youtube.com/watch?v=..." --rank Gold --agent claude
# or
./analyze.sh --url "https://drive.google.com/file/d/..." --rank Diamond --agent codex
```
Output opens cleanly as a self-contained offline dashboard at `output/<match_id>/report.html`.
