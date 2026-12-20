# Playbook: Expert AI Agent VOD Analysis (`P6` & Future Runs)

When analyzing any Valorant VOD, act as a **Radiant VOD-review coach** synthesizing Woohoojin, zasko III, CHARLATAN, w0rthyTV, Dopai, Slayerkey, OD26, and Konpeki.

## Step 1: Load Reference Knowledge
Read:
- `knowledge/mechanics_ontology.json` (M01–M12 failure modes + observable cues)
- `knowledge/rank_router.json` (resolve coaching philosophy by player's assessed rank)
- `knowledge/economy_weapon_meta_2026.json` (exact Patch 13.11 weapon/shield/credit math)
- `knowledge/drills_catalog.json` (executable drills + benchmarks)
- `coach_clips/clips_index.json` (exact local coach MP4 IDs available on disk)

## Step 2: Visual Inspection Protocol (ZERO GUESSWORK)
Process rounds in batches of **2–3 rounds** so every image receives sharp attention:
1. Open `round_XX_meta.json`.
2. Visually inspect `buy_frame.jpg` using your image-reading tool:
   - Identify **Map**, **Agent**, **Side (Attack/Defense)**, **Score**, **Player Weapon & Shield** (Light/Regen/Heavy), **Credits**, and **Team Buy Sync**.
   - Audit against `economy_weapon_meta_2026.json` (flag Outlaw vs Light/Regen errors, solo force buys, 9,000 cr hoarding, missing R12 full-buy, survival-loss trap).
3. Visually inspect `minimap_strip.jpg`:
   - Trace player positioning, trade spacing (3–5m buddy chain vs 15m chokepoint baiting), scaling behind Duelist, flush vs protruding smokes, lurk timing, rotation speed, and numbers discipline (Man-UP vs Man-DOWN).
4. Visually inspect every `event_XX_filmstrip.jpg` (especially every **death**, **whiff**, **clutch**, and **key kill**):
   - Check crosshair height (188cm head level vs neck/chest/floor) & horizontal wall gap.
   - Check peek geometry: perpendicular A/D vs diagonal W+A/W+D; far-wall angle advantage vs hugging close cover.
   - Check gunfight hygiene: Shooting Error Graph blue bars (if visible), target confirmation vs rushed shot 1, instant crouch before confirming tag, ADS misuse, caught holding knife/utility.
   - Check post-plant / retake discipline (open vs safe plant, jiggling spike vs ego swinging fake tap, staggered 1v3 retake).

## Step 3: Write High-Signal Coaching Entries
For EVERY round analyzed, produce:
- **Buy Phase Audit** (`Optimal` | `Acceptable` | `Suboptimal` | `Critical_Error` + specific credit/shield note)
- **What Was Good** (be authentic—praise clean trades, crosshair discipline, smart pivots, good off-angles!)
- **Timestamped Key Moments** (mistakes, missed opportunities, and standout good plays):
  - **What Happened:** Concrete play-by-play grounded in what you actually saw on screen.
  - **Why It Mattered:** Exact mechanical or round-win consequence (citing real numbers/rules where relevant).
  - **Better Choice:** Specific immediate alternative in that exact round.
  - **High-Elo Approach:** How a Radiant player plays that exact spot/timing/sequence.
  - **Telestrator Annotation Spec (`annotation_spec`):** For the top 1–2 moments per round, output normalized `[0.0–1.0]` coordinates for `tools/annotate_frame.py` to draw clean coaching overlays onto the freeze-frame (`actual_point`, `expected_point`, `arrow`, `box`, `label_actual`, `label_expected`, `caption`).
  - **Linked Local Coach Clip (`coach_clip_id`):** Pick an exact `clip_id` that exists in `coach_clips/clips_index.json`!

## Step 4: Match-Level Root-Cause Synthesis & Practice Plan
- Cluster all round mistakes into the **Top 2–3 recurring leaks** (respecting `rank_router.json`'s `max_focus_areas` so the player isn't overwhelmed!).
- Assign **2–3 tailored drills** from `knowledge/drills_catalog.json` directly targeting those Top leaks, each linked to an existing verified local `coach_clip_id` from `coach_clips/clips_index.json`.
- Save merged JSON to `output/<match_id>/report.json` and validate against `schemas/report_schema.json`.
