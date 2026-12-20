# Architecture: Deterministic Eyes + Smart Agent Brain

## 1. Design Philosophy
This system is built specifically for **smart, multimodal coding agents** (Claude Code, OpenAI Codex, Antigravity) running on fixed subscriptions—not as a legacy ML monolith requiring labeled datasets or pay-per-token API orchestration.

- **Python scripts (`tools/`) are the Deterministic Eyes & Hands:** Fast, repeatable, zero-training media processing (downloading, round/event slicing, HUD cropping, labeled contact-sheet filmstrips, minimap trajectory strips, FFmpeg clipping, OpenCV telestrator drawing, Jinja2 HTML rendering, and `ffprobe`/schema verification).
- **The AI Agent is the Radiant Coach Brain:** Reads `knowledge/mechanics_ontology.json`, `knowledge/rank_router.json`, `knowledge/drills_catalog.json`, and `knowledge/economy_weapon_meta_2026.json`, visually inspects the compact contact sheets & buy-phase snapshots, diagnoses root-cause mistakes with rank-calibrated judgment, specifies telestrator annotations, selects exact local `coach_clips/*.mp4` explanations/drills, and writes validated `report.json`.

---

## 2. End-to-End Pipeline Dataflow

```text
[Input: YouTube URL / @channel stream / Google Drive URL / Local MP4]
        │
        ▼
(1) tools/ingest_vod.py
    - yt-dlp (supports surgical --clip-window for livestreams) or gdown (Google Drive)
    - Normalizes source metadata via ffprobe (fps, resolution, duration)
        │
        ▼
(2) tools/segment_rounds.py
    - Scans normalized HUD ROIs (tools/hud_roi_default.json, auto-calibrated per VOD)
    - Detects round transitions (buy phase / barrier drop / score tick / end banner)
    - Detects combat events (killfeed deltas, HP/shield drops, death screen, audio peaks)
    - Optional faster-whisper audio pass for comms/spike-cue timeline (graceful fallback)
    - Outputs: work/<match_id>/match_timeline.json
        │
        ▼
(3) tools/extract_evidence.py
    For every detected round & high-signal event, generates a compact Multimodal Evidence Pack:
    - buy_phase.jpg           -> Full HUD + Tab scoreboard (if opened) for economy/shield/ult check
    - minimap_strip.jpg       -> Timestamped 4x3 grid of cropped minimap every 3–5s (macro, spacing, smokes)
    - event_XX_filmstrip.jpg  -> Timestamped 3x4 grid at 4–6 FPS around [t-3.0s .. t+0.5s] + crosshair zoom
    - event_XX_clip.mp4       -> Playable H.264/AAC clip (4s pre-roll + 2s post-roll) + optional 0.5x slow-mo
    - round_XX_meta.json      -> Timestamps, event triggers, OCR hints, audio transcript snippet
        │
        ▼
(4) SMART AI AGENT (Claude Code / Codex / Antigravity) following agent/ANALYZE_VOD_PLAYBOOK.md
    - Loads: mechanics_ontology.json, rank_router.json, economy_weapon_meta_2026.json,
             drills_catalog.json, coach_clips/clips_index.json
    - Inspects evidence images round-by-round (batched 3–4 rounds at a time for sharp visual attention)
    - Emits structured analysis/report.json conforming strictly to schemas/report_schema.json:
        * Match executive summary + Top 3 recurring root-cause leaks
        * Round-by-round breakdown: Good plays, Mistakes (mapped to M01–M12 + mechanic IDs),
          "What Could Have Been Better", "How a High-Elo Player Approaches This"
        * Telestrator annotation specs (normalized coordinates for arrows/boxes/labels on key freeze-frames)
        * Exact matched local coach_clips/*.mp4 for both in-round concepts AND personalized drills
        * Custom daily practice routine with exact Range/DM/Aimtrainer pass benchmarks
        │
        ▼
(5) tools/annotate_frame.py + tools/build_html_report.py
    - Draws clean tactical overlays onto freeze-frames ("Actual" vs. "Expected High-Elo")
    - Copies/links local player clips, annotated PNGs, and matched coach MP4s into output/<match_id>/assets/
    - Renders self-contained offline dashboard: output/<match_id>/report.html
        │
        ▼
(6) tools/verify_pipeline.py
    - Validates report.json against schemas/report_schema.json
    - Verifies every referenced MP4/JPG/PNG exists, is non-empty, and passes ffprobe
    - Verifies zero broken HTML asset paths and non-generic coaching quality checks
```

---

## 3. Coach Clip Vault Architecture (`coach_clips/`)
Rather than downloading gigabytes of full YouTube videos:
1. `tools/harvest_coach_clips.py` reads `knowledge/coach_video_seeds.json` (8 coaches: Woohoojin, zasko III, CHARLATAN, w0rthyTV, Dopai, Slayerkey, OD26, Konpeki).
2. Downloads lightweight auto/manual subtitles (`--write-subs --write-auto-subs --skip-download`).
3. Matches transcript spans against mechanic/mistake/drill keywords (and optionally uses agent inspection of transcript windows to pick exact 25–90 second teaching segments).
4. Uses `yt-dlp --download-sections "*MM:SS-MM:SS"` + `ffmpeg` re-encode (`libx264`, `yuv420p`, `aac`, `-movflags +faststart`, 720p max) to save compact, web-playable local MP4s under `coach_clips/<coach>/<clip_id>.mp4`.
5. Indexes every verified clip in `coach_clips/clips_index.json` conforming to `schemas/clips_index_schema.json`.
6. Any video that is region-blocked, private, or rate-limited is logged to `coach_clips/skipped_videos.json` and skipped cleanly—never crashing the overnight build.

---

## 4. Why This Beats Traditional Approaches
- **Zero Model Training:** No need to label 10,000 screenshots for YOLO. Contact sheets + native multimodal vision let Claude/Codex/Antigravity read minimaps, crosshair placement, buy menus, and utility geometry directly.
- **90% Fewer Tokens Than Raw Video:** A 3-second gunfight at 4 FPS = one 12-panel labeled JPEG (`1920x1080`) instead of thousands of raw video frames.
- **Zero Extra API Costs:** Runs directly inside the user's Claude Code, Codex, or Antigravity subscription.
- **100% Portable Offline HTML Output:** Every player clip, telestrator PNG, and coach drill MP4 lives inside `output/<match_id>/assets/` with relative links.
