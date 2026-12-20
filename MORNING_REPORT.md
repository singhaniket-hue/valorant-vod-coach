# Valorant AI VOD Coach — Overnight Build & End-to-End Test Morning Report

**Build Status:** `ALL 8 PHASES COMPLETED & VERIFIED (P0 -> P7)`  
**Completed At:** `2026-12-20 06:51 IST`  
**Offline Dashboard Ready:** `output/leoplayz_test/report.html`

---

## 1. Open the Interactive Offline Coaching Dashboard

Run in Windows PowerShell from the repository root (`e:\Valorant coaching`):

```powershell
Invoke-Item "output\leoplayz_test\report.html"
```

Or open directly in any browser:
- `e:\Valorant coaching\output\leoplayz_test\report.html`

The entire `output/leoplayz_test/` folder is **100% offline, self-contained, and portable** (`./assets/player_clips/`, `./assets/annotated/`, `./assets/coach_clips/`, `./assets/round_hud/`) with zero external CDN dependencies.

---

## 2. Phase-Gate & Pipeline Verification Summary

Every deterministic phase gate (`tools/verify_phase.py --phase <ID>`) and the full bundle audit (`tools/verify_pipeline.py`) passed with exit code `0`:

| Phase ID | Title | Result | Key Verified Output |
| :--- | :--- | :--- | :--- |
| `P0_ENV_SETUP` | Environment & Dependency Setup | **PASS** | `.venv` (Python 3.13), `ffmpeg`/`ffprobe` 8.1.1, `yt-dlp` 2026.12.12, OpenCV, Pillow, Jinja2, `jsonschema`, `gdown`, `rapidocr-onnxruntime` |
| `P1_COACH_CLIP_VAULT` | Coach Clip Harvester & Local MP4 Vault | **PASS** | **25 verified H.264/AAC MP4 clips** across **all 8 named coaches** + `General_Seed` (`coach_clips/clips_index.json`) |
| `P2_CORE_TOOLKIT` | Deterministic VOD Media & Telestrator Tools | **PASS** | `tools/ingest_vod.py`, `tools/segment_rounds.py`, `tools/extract_evidence.py`, `tools/annotate_frame.py`, `tools/_media_utils.py` |
| `P3_REPORT_AND_VERIFY` | Offline HTML5 Dashboard & Pipeline Verifier | **PASS** | `templates/report.html.j2`, `tools/build_html_report.py`, `tools/verify_pipeline.py`, `analyze.ps1`, `analyze.sh` |
| `P4_TEST_VOD_DOWNLOAD` | Active Match Test Slice (`@leoplayz2817`) | **PASS** | `test_data/leoplayz_test_vod.mp4` (`900.0s` / 15.0 min, `1280x720 @ 60.0fps`, Competitive Ranked slice `01:18:20 -> 01:33:20` from `LIogE6VcqhA`) |
| `P5_EXTRACT_AND_CALIBRATE` | Stream Calibration & Evidence Packs | **PASS** | `work/leoplayz_test/hud_roi_calibrated.json`, `work/leoplayz_test/match_timeline.json`, **9 consecutive playable Attack rounds** extracted |
| `P6_FULL_AGENT_COACHING` | Radiant-Level Round-by-Round VOD Review | **PASS** | `output/leoplayz_test/report.json` (**9 rounds**, **17 verified 1st-person moments**, **9 broadcast telestrator PNGs**, **3 top leaks**, **3 tailored drills**) |
| `P7_BUILD_VERIFY_REPORT` | Final Offline HTML Bundle & Full Audit | **PASS** | `output/leoplayz_test/report.html` (**50 verified H.264 MP4s**, **27 verified PNG/JPG images**, **16 bundled coach clips**, 0 external URLs) |

---

## 3. Coach Clip Vault Statistics (`coach_clips/`)

- **Total Verified Playable Clips:** `25` H.264/AAC (`+faststart`, `<=720p`) surgical teaching & drill clips (`28s–72s` each)
- **Coaches Covered (8/8 Named Coaches + General):**
  - **Woohoojin** (`4` clips: `CLIP_WHJ_MOVE_1`, `CLIP_WHJ_OVERAIM`, `CLIP_WHJ_HYGIENE_24`, `CLIP_WHJ_GOLD_ROUTINE`, `CLIP_WHJ_DEFAULT` — `5` total!)
  - **Konpeki** (`4` clips: `CLIP_KONPEKI_LOW_ELO`, `CLIP_KONPEKI_COUNTERSTRAFE`, `CLIP_KONPEKI_GUN_MECH`, `CLIP_KONPEKI_1TIP_GUN`)
  - **w0rthyTV** (`3` clips: `CLIP_WORTHY_OFF_ANGLES`, `CLIP_WORTHY_COMMS`, `CLIP_WORTHY_VOD_SYS`)
  - **Dopai** (`3` clips: `CLIP_DOPAI_208ACS`, `CLIP_DOPAI_BURST_DEAD`, `CLIP_DOPAI_FLASH_SHORT`)
  - **CHARLATAN** (`3` clips: `CLIP_CHAR_CROSSHAIR`, `CLIP_CHAR_HOLD_ANGLES`, `CLIP_CHAR_THINK_RADIANT`)
  - **zasko III** (`2` clips: `CLIP_ZASKO_WHIFF`, `CLIP_ZASKO_ANGLE_HOLD`)
  - **Slayerkey** (`2` clips: `CLIP_SLAYER_2SS`, `CLIP_SLAYER_SHOOT_SLOWER`)
  - **OD26** (`1` clip: `CLIP_OD26_GAMESENSE`)
  - **General_Seed** (`2` clips: `CLIP_FLASH_GUIDE_3M`, `CLIP_PEEK_CLEAR_PT2`)
- **Failure Modes & Drills Covered:** Full coverage across `M01`–`M12` and `D01`–`D13`.
- **Skipped Seed URLs (`coach_clips/skipped_videos.json`):** `3` URLs returned YouTube `HTTP Error 403: Forbidden` (`ZASKO_300MS`, `CHAR_MOVEMENT`, `ZASKO_TRACE`) and were cleanly logged and skipped without interrupting the harvest; sibling seeds from both `zasko III` and `CHARLATAN` succeeded cleanly.

---

## 4. Test VOD Review Highlights (`@leoplayz2817` — `LIogE6VcqhA`)

- **Match Context:** Solo Queue Competitive on Mumbai Server (`https://www.youtube.com/watch?v=LIogE6VcqhA&t=4700s`), slice `01:18:20 -> 01:33:20` (`900.0s`, `720p60`).
- **Map / Agent / Rank:** **Corrode** (Second-Half Attack, Match Rounds 13–21, climbing from `3-9` halftime deficit to `9-12`) | **Astra** | **Ascendant 2** (verified directly from live on-screen tracker widget + active HUD **Shooting Error Graph**).
- **Top Verified Strengths:**
  1. **2026 Patch 13.11 Regen-Shield & Bonus Economy Math:** Textbook Round 2 `Bulldog + Regen Shield + 4 Stars` (`50 cr` left) bonused into Round 3 (`3,700 cr` banked + 2 defender Vandals shredded), plus exact `3,550 cr` `Vandal + Regen Shield` threshold buys in Rounds 6 and 9.
  2. **Stationary Shot-1 Headshot Lethality (`54–61%` Live HS):** High conversion whenever velocity drops below the `27.5%` deadzone (`R1` Ghost 1-tap on Phoenix, `R2` Bulldog 4K, `R4/R5/R8` 160-dmg Vandal headshots).
  3. **Round 5 Barrier-Drop `Cosmic Divide` Split:** Decisive diagonal Mid/B-CT wall converted a broken `5-11` force into `6-11`.
- **Top 3 Recurring Root-Cause Leaks & Assigned Daily Routine (`35 min/day`):**
  1. **`M03_RUSHED_SHOT_OR_MOVE_ERROR` (`4x` — R2, R4, R7, R8):** Firing before `<27.5%` deadzone on elevation/close-pocket surprises (`1.53°` blue error walking up A stairs vs. Vyse in R4; `3.30°` blue error walking out of Mid smoke without slicing close-right Chamber in R7) -> **`D04_TARGET_CONFIRM_DM`** (`15 min`, `CLIP_ZASKO_WHIFF`).
  2. **`M06_CAUGHT_WITH_UTIL_OR_KNIFE` (`5x` — R1, R3, R6, R7, R9):** Exposed mid-choke Astral Form lockouts (R3), 8-second knife rotate + full-screen TAB open during live 4v4/3v1 (R6), and dry-peeking Mid 8s into `8-12` Match Point carrying Spike (R9) -> **`D08_PRE_ROUND_INTENT_LOOP`** (`10 min`, `CLIP_OD26_GAMESENSE`).
  3. **`M12_ECONOMY_OR_SHIELD_BLINDNESS` (`4x` — R4, R5, R8, R9):** Holding `Cosmic Divide READY` uncast across R4, R7, R8, and R9 against a `4,700–5,600 cr` Chamber Operator/Headhunter, missing a rifle drop for broke `2,250 cr` Jett while holding `6,000 cr` (R4), and splitting `3-Force / 2-Eco` at `5-11` (R5) -> **`D13_BUY_PHASE_CHECKLIST`** (`10 min`, `CLIP_KONPEKI_1TIP_GUN`).

---

## 5. Analyzing Any Future VOD

```powershell
# Analyze a YouTube VOD, livestream slice, Google Drive link, or local MP4 on Windows:
.\analyze.ps1 -Url "https://www.youtube.com/watch?v=..." -Rank "Gold" -Agent "claude"

# Or extract deterministic evidence packs ready for interactive Antigravity VOD review:
.\analyze.ps1 -Url "https://drive.google.com/file/d/..." -Rank "Ascendant" -Agent "extract-only"
```
