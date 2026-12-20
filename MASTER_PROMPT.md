# Master Autonomous Prompt (Copy-Paste Into Antigravity, Claude Code, or Codex)

Copy everything inside the code block below if you are launching a single-session continuous agent run (instead of `overnight/run_overnight.sh` / `.ps1`):

```text
Read AGENTS.md, ARCHITECTURE.md, overnight/STATE.json, and overnight/TASK_QUEUE.json right now.

Your mission is to autonomously build, populate, test, and verify the entire Valorant AI VOD Coach system from start to finish WITHOUT stopping to ask me any questions.

Execute every unfinished phase in overnight/TASK_QUEUE.json sequentially from P0_ENV_SETUP through P7_BUILD_VERIFY_REPORT:
1. Set up the local Python environment and verify ffmpeg/ffprobe/yt-dlp.
2. Harvest and verify a local library of surgical 20–90s Valorant coach MP4 clips across the 8 coaches seeded in knowledge/coach_video_seeds.json, saved in coach_clips/ and indexed in coach_clips/clips_index.json.
3. Implement all deterministic Python tools in tools/ (ingest_vod.py, segment_rounds.py, extract_evidence.py, annotate_frame.py, build_html_report.py, verify_pipeline.py) plus reusable analyze.sh / analyze.ps1 scripts.
4. Automatically fetch a real 12–18 minute active Valorant match slice (6–10 playable rounds, skipping lobby/queue screens) from https://www.youtube.com/@leoplayz2817/streams (see knowledge/test_target_leoplayz.json).
5. Run round segmentation and evidence extraction on that test VOD, visually inspect the extracted frames to calibrate HUD ROIs for any livestream overlay/facecam/FPS quirks, and verify clean filmstrips and minimap strips.
6. Perform the complete expert round-by-round VOD analysis yourself following agent/ANALYZE_VOD_PLAYBOOK.md, agent/QUALITY_BAR.md, knowledge/mechanics_ontology.json, knowledge/rank_router.json, knowledge/economy_weapon_meta_2026.json, and knowledge/drills_catalog.json. Visually inspect every round's evidence images directly—zero guesswork.
7. Generate telestrator freeze-frame annotations ("Actual" vs "High-Elo Expected"), slice playable player MP4 clips, map real local coach MP4 clips for every mistake and recommended drill, and compile the self-contained offline dashboard at output/leoplayz_test/report.html.
8. Run python tools/verify_phase.py --phase <ID> after EVERY phase and tools/verify_pipeline.py at the end. Fix any failure automatically before advancing. Update overnight/STATE.json and overnight/PROGRESS.md after each phase.
9. When all 8 phases pass, write MORNING_REPORT.md summarizing everything built, exact counts of clips/rounds analyzed, any skipped YouTube URLs, and the exact path to output/leoplayz_test/report.html.

Begin immediately with the first incomplete phase in overnight/STATE.json. Do not stop until P7_BUILD_VERIFY_REPORT is verified and MORNING_REPORT.md is written.
```
