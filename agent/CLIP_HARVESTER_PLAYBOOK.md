# Playbook: Harvesting Local Coach MP4 Clips (`P1_COACH_CLIP_VAULT`)

## Objective
Build a compact, verified, local MP4 clip library inside `coach_clips/` containing **20-to-90-second surgical teaching & drill clips** across the 8 Valorant coaches, indexed in `coach_clips/clips_index.json`.

## Step-by-Step Algorithm for `tools/harvest_coach_clips.py`
1. **Load Seeds:** Read `knowledge/coach_video_seeds.json`.
2. **Subtitle-First Discovery (Zero Wasted Bandwidth):**
   - For each seed URL, run `yt-dlp --skip-download --write-auto-subs --write-subs --sub-lang en --sub-format vtt --dump-json` into a temp metadata directory.
   - If a video is private/deleted/blocked, log it to `coach_clips/skipped_videos.json` and immediately continue to the next seed. Never abort!
   - If the video is a YouTube Short (`duration <= 75s`), the entire video is already a surgical clip (`start_sec = 0`, `end_sec = duration`).
3. **Surgical Segment Selection (for long videos > 90s):**
   - Parse the `.vtt` timestamped subtitles and score sliding 45–75 second windows against the seed's `keywords` (preferring windows after the first 25s to skip intros/sponsors, and checking YouTube chapters if present in `--dump-json`!).
   - Pick the highest-scoring clean 35–75s teaching segment (snap start/end to sentence boundaries).
   - Where helpful, you (the agent) can inspect the top candidate transcript snippet to refine `[start_sec, end_sec]` so the clip starts cleanly on an explanation and ends cleanly on a takeaway.
4. **Surgical Download & Normalization:**
   - Download ONLY the chosen window:
     `yt-dlp --download-sections "*MM:SS-MM:SS" --force-keyframes-at-cuts -f "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best"`
   - Re-encode/normalize via `ffmpeg` to guaranteed browser-compatible MP4:
     `ffmpeg -y -i raw.mp4 -c:v libx264 -preset veryfast -crf 24 -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart coach_clips/<coach_slug>/<clip_id>.mp4`
5. **Mandatory Verification:**
   - Run `ffprobe` on every saved MP4 to confirm: file size > 50 KB, valid H.264 video stream, duration between 8s and 120s.
   - Save metadata to `coach_clips/clips_index.json` conforming strictly to `schemas/clips_index_schema.json`.
6. **Coverage Target Before Passing `P1`:**
   - At least **12 verified playable MP4 clips** covering at least **5 distinct coaches** and spanning: Movement/Peeking, Aim/Target Confirmation, Gunfight Hygiene/Crouch, Crosshair/Angles, Utility/Smokes/Flashes, Macro/Minimap/Teamplay, and Economy.
   - If too many seed URLs fail due to YouTube availability, run the `fallback_discovery_queries` in `knowledge/coach_video_seeds.json` via `yt-dlp`.
