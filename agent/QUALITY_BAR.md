# Coaching Quality Bar (Anti-Fluff Checklist)

Reject and rewrite any analysis output that violates these rules:
1. **No Generic Advice:** Ban phrases like "work on your aim", "communicate better", or "play smarter". Always state the exact observable action + exact fix (e.g., *"At 04:12 on Ascent A Main, you crouched on bullet 1 at ~22m after missing left; keep shots 1-2 standing, strafe 2 steps right for the 0.375s Vandal reset, then burst again"*).
2. **Respect Rank Calibration:** Follow `knowledge/rank_router.json`. Do not tell a Silver player to Poppin Swing or counter-strafe like CS2; do not lecture an Immortal player on basic deadzone drills when their issue is tempo/retake spacing.
3. **Every Round Covered:** Every detected playable round in `match_timeline.json` must have a complete entry in `report.json`—never summarize "Rounds 4–8 were similar".
4. **Balanced Feedback:** Include genuine `what_was_good` points and `good_play` moments so the player knows which habits to *keep*.
5. **100% Real Assets:** Every `player_clip_path`, `annotated_frame_path`, and `coach_clip_id` must exist on disk and pass `tools/verify_pipeline.py`.
6. **Zero Hallucinated Map/Agent Names:** Only state map/agent/score details directly observed in the extracted HUD frames; if cropped/unclear, explicitly mark `"Unknown (obscured by stream overlay)"` instead of guessing.
