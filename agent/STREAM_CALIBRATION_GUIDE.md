# Guide: Calibrating on `@leoplayz2817` Livestream Footage (`P4` & `P5`)

Livestream VODs differ from clean local OBS gameplay captures. Expect and handle these quirks automatically:

1. **Multi-Hour Stream Duration:**
   - NEVER download the full 2–4 hour broadcast!
   - Probe stream duration via `yt-dlp --dump-json`, then grab single probe frames (or 2-second slices) at 15%, 30%, 50%, 65% of the stream to locate an active Valorant match (scoreboard at top center, minimap at top-left, weapon HUD at bottom-right).
   - Download a single **12-to-18 minute continuous slice** containing **5 to 10 consecutive playable rounds** using `yt-dlp --download-sections`.
2. **Stream Overlays / Facecam / Chat Widgets:**
   - Open the first 2 extracted full-frame screenshots with your `Read` tool!
   - Check if a webcam, donation alert, or chat box covers the minimap, killfeed, or HP bar, or if the gameplay uses **4:3 stretched** or **16:9 letterboxed** framing.
   - Adjust `work/leoplayz_test/hud_roi_calibrated.json` (copied from `tools/hud_roi_default.json`) so minimap crops, HUD crops, and crosshair zoom crops frame the exact game elements cleanly.
3. **Low FPS / Stream Compression (`QLVT8uEoBDI` notes "Low FPS"):**
   - Do not assume 60 FPS! Check actual stream FPS via `ffprobe`.
   - For filmstrips, sample at `min(4, max(2, fps/10))` FPS so frames are distinct rather than duplicates.
   - If the latest stream (`QLVT8uEoBDI`) has severe stream lag or non-Valorant sections, gracefully fall back to the desktop stream (`FxH1w_MKUUs`) or another Valorant livestream on `https://www.youtube.com/@leoplayz2817/streams`.
