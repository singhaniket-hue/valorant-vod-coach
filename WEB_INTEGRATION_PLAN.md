# Web Platform & 6-Hour Antigravity Worker Integration Plan (`valorantvod.duvera.app`)

## 1. Repository Audit Summary

### Verified Existing Python Media & Verification CLI Interfaces (`tools/`)
All Python tools run via `.venv/Scripts/python.exe` (Windows) or `.venv/bin/python` (macOS/Linux) with native `ffmpeg` / `ffprobe` resolution in `tools/_media_utils.py`:

1. **`tools/ingest_vod.py`**
   - Flags: `--url <YOUTUBE_OR_GDRIVE_OR_LOCAL_PATH>`, `--output <DEST_MP4>`, `--meta-out <META_JSON>`, `--clip-window <MM:SS-MM:SS|HH:MM:SS-HH:MM:SS>`, `--start-sec <FLOAT>`, `--duration-sec <FLOAT>`, `--max-duration-sec 1500`, `--max-height 720`.
   - Enforces a 25-minute (`1500s`) hard safety cap on YouTube livestreams using HLS `m3u8` concurrent fragment downloads (`--concurrent-fragments 8`).
2. **`tools/segment_rounds.py`**
   - Flags: `--video <MP4>`, `--match-id <ID>`, `--source-url <URL>`, `--roi-config <JSON>`, `--max-events-per-round 3`, `--output work/<ID>/match_timeline.json`.
   - Uses 1-Hz HUD signals, audio RMS peaks, and `RapidOCR` Barrier-Drop Clock Invariant (`schemas/match_timeline_schema.json`).
3. **`tools/extract_evidence.py`**
   - Flags: `--timeline work/<ID>/match_timeline.json`, `--roi-config <JSON>`, `--force`.
   - Materializes `buy_phase.jpg`, `minimap_strip.jpg`, `rXX_eYY_filmstrip.jpg`, `rXX_eYY_keyframe.jpg`, `rXX_eYY_clip.mp4`, `rXX_eYY_slowmo.mp4`, and `round_XX_meta.json`.
4. **`tools/annotate_frame.py`**
   - Batch flag: `--report output/<ID>/report.json --video <MP4>` (renders every moment's `annotation_spec` to `output/<ID>/annotated/*.png`).
5. **`tools/build_html_report.py`**
   - Flags: `--report output/<ID>/report.json --output-dir output/<ID> [--clips-index coach_clips/clips_index.json] [--timeline work/<ID>/match_timeline.json]`.
   - Bundles self-contained offline `output/<ID>/report.html` + `output/<ID>/assets/`.
6. **`tools/verify_pipeline.py`**
   - Flags: `--report-dir output/<ID>`.
   - Validates `report.json` against `schemas/report_schema.json`, checks anti-fluff rules (`agent/QUALITY_BAR.md`), verifies zero external CDN leaks in `report.html`, and runs `ffprobe` / Pillow decode checks on every asset.

### Verified Headless Agent CLI Flags Installed on Host
- **Google Antigravity CLI (`agy` -> `C:\Users\Name\AppData\Local\agy\bin\agy.exe`):**
  ```bash
  agy --dangerously-skip-permissions --print-timeout 45m -p "<COACH_PROMPT>"
  ```
- **Claude Code CLI (`claude` -> `C:\Users\Name\.local\bin\claude.exe`):**
  ```bash
  claude -p "<COACH_PROMPT>" --dangerously-skip-permissions --allowedTools "Read,Write,Edit,Bash,Glob,Grep"
  ```
- **OpenAI Codex CLI (`codex` fallback):**
  ```bash
  codex exec -s danger-full-access -a never --skip-git-repo-check "<COACH_PROMPT>"
  ```

---

## 2. Exact `schemas/report_schema.json` Contract & R2 Media Key Mapping

`report.json` contains four required top-level objects:
1. **`match_meta`**: `match_id`, `player_label`, `source_url`, `map_name`, `agent_name`, `assessed_rank`, `rank_lens`, `rounds_analyzed`, `generated_at`.
2. **`executive_summary`**:
   - `overall_verdict` (`string`, `minLength: 40`)
   - `top_strengths` (`string[]`)
   - `top_leaks[]`: `{ mistake_id, title, occurrences, rounds_affected: number[], why_it_costs_rounds, fix_summary, coach_clip_id }`
   - `category_scores`: `{ aim_hygiene, movement_peeking, positioning_angles, utility_usage, teamplay_macro, economy_decisions }` (`1..10`)
3. **`rounds[]`**:
   - `round_number`, `score_before?`, `side`, `outcome`
   - `buy_audit`: `{ player_loadout, verdict: 'Optimal' | 'Acceptable' | 'Suboptimal' | 'Critical_Error', note }`
   - `round_summary`, `what_was_good: string[]`
   - `moments[]`:
     - `moment_id`, `timestamp_sec`, `polarity` (`'mistake' | 'good_play' | 'missed_opportunity'`), `mistake_id?`, `category`, `headline`
     - `what_happened`, `why_it_mattered`, `better_choice`, `high_elo_approach`
     - `player_clip_path` -> rewritten by worker to R2 key `reports/<submission_id>/player_clips/<filename>.mp4`
     - `slowmo_clip_path?` -> rewritten by worker to R2 key `reports/<submission_id>/player_clips/<filename>_slowmo.mp4`
     - `annotated_frame_path?` -> rewritten by worker to R2 key `reports/<submission_id>/annotated/<filename>.png`
     - `annotation_spec?`, `coach_clip_id?` (resolved via `coach_clips/clips_index.json` -> R2 key `coach-clips/<clip_id>.mp4`)
     - Optional round HUD images (`buy_frame_path`, `minimap_strip_path`) uploaded to `reports/<submission_id>/round_hud/...` for full lightbox parity with `templates/report.html.j2`.
4. **`practice_plan`**:
   - `daily_minutes`, `focus_statement`
   - `drills[]`: `{ drill_id, name, why_assigned, duration_min, setup, protocol: string[], pass_benchmark, coach_clip_id }`

### Existing Real Fixture for `/demo` & Worker Dry-Run
- `output/leoplayz_test/report.json` (**9 rounds**, **17 moments**, **9 telestrator frames**, **16 matched coach clips** across Corrode / Astra / Ascendant 2) + `coach_clips/clips_index.json` (**25 verified clips** across all 8 coaches) will serve as the real ground-truth fixture for `/demo` (with sanitized/bundled preview assets and clip metadata) and `worker/poll_queue.py --dry-run`.

---

## 3. Architecture Overview (`valorantvod.duvera.app`)

```text
Player Browser (https://valorantvod.duvera.app — Next.js on Vercel)
   ├── /login      -> Supabase Auth (Discord, Google, Email Magic Link/Password)
   ├── /dashboard  -> POST /api/submissions (rate-limited: 1 active, 2 / 7d)
   │               -> POST /api/uploads/presign (optional direct <=500MB MP4 -> R2 PUT)
   ├── /reports/id -> GET /api/reports/[id] (verifies user_id/admin, hydrates 2h presigned R2 GET URLs)
   ├── /demo       -> Public interactive 4-tab VOD report viewer using real Corrode/Astra fixture
   └── /admin      -> Queue monitor, worker heartbeat status, 1-click POST /api/admin/retry/[id]
          │
          ▼ (Outbound HTTPS polling every 6 hours — zero inbound ports)
Local Always-On Machine (`worker/poll_queue.py` via launchd / cron / Task Scheduler)
   ├── RPC `claim_next_submission(worker_id)` (FOR UPDATE SKIP LOCKED)
   ├── `ingest_vod.py` / R2 raw download -> `segment_rounds.py` -> `extract_evidence.py`
   ├── Headless `agy --dangerously-skip-permissions --print-timeout 45m -p ...`
   ├── `annotate_frame.py` -> `build_html_report.py` -> `verify_pipeline.py`
   ├── Upload `player_clips/*.mp4`, `annotated/*.png`, `round_hud/*.jpg`, `report.html` -> Cloudflare R2
   ├── Save R2-keyed `report_json` + `status='completed'` -> Supabase
   ├── Send completion email via Resend + admin webhook via Discord
   └── Cleanup `work/job_<id>/`, `output/job_<id>/`, and temporary `r2_raw_upload_key`
```
