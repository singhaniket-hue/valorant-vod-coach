# Offline Interactive HTML5 Coaching Dashboard Spec (`templates/report.html.j2`)

Build a crisp, modern, **100% offline** single-page HTML5 report (`output/<match_id>/report.html`) powered by vanilla HTML + CSS + lightweight inline JS (ZERO external CDN fonts/scripts so it works cleanly via `file://` or local HTTP).

## Visual Theme
- Dark tactical esports aesthetic inspired by Valorant & VOD-review studios:
  - Background: `#0B0F17`, Card Surface: `#131A26`, Elevated Surface: `#1A2436`, Subtle Border: `#25324A`
  - Primary Accent (Mistake / Alert): `#FF4655` (Valorant Coral Red)
  - Positive Accent (Good Play / Expected): `#10B981` (Emerald Green)
  - Info / High-Elo / Coach Accent: `#38BDF8` (Sky Cyan) & `#F59E0B` (Amber for Missed Opportunity)
  - Crisp system sans-serif + monospace timestamps (`ui-monospace, SFMono-Regular, Menlo, monospace`).

## Required Sections & Interactive Features
1. **Top Match Header Bar:**
   - Player handle, Map, Agent, Assessed Rank + Active Rank Coaching Lens, Rounds Analyzed, Source link, and Date.
   - Tab navigation: **`Overview & Top Leaks`** | **`Round-by-Round Breakdown`** | **`Personalized Practice Plan`** | **`Coach Clip Library`**.
2. **Tab 1 — Executive Summary & Top Leaks:**
   - **Overall Coach Verdict** card.
   - **6-Pillar Skill Scorecard** (clean horizontal bar chart or inline SVG radar chart for Aim Hygiene, Movement/Peeking, Positioning/Angles, Utility Usage, Teamplay/Macro, Economy Decisions).
   - **Top 2–3 Recurring Leaks** cards showing occurrence count, clickable round pills (jumping directly to those rounds), root cause, concrete fix, and an inline playable **Coach Explanation MP4** (`<video controls preload="metadata">`).
   - **Keep Doing These (Top Strengths)** highlight strip.
3. **Tab 2 — Interactive Round-by-Round Breakdown:**
   - Horizontal **Round Strip** (R1, R2, R3...) color-coded by round outcome & mistake severity; clicking any round scrolls/expands it cleanly.
   - **Filter Pills:** `All`, `Mistakes`, `Good Plays`, `Missed Opportunities`, plus category filters (`Aim`, `Movement`, `Positioning`, `Utility`, `Teamplay`, `Economy`, `Macro`).
   - Inside each Round Card:
     - Round header (Number, Side, Score, Outcome) + **Buy Phase Audit Badge** (`Optimal`/`Suboptimal`/`Critical_Error` + loadout note).
     - **What Was Good** green callout list.
     - **Moment Cards** (side-by-side layout on desktop, stacked on mobile):
       - *Left column (Visual Evidence):* Embedded **Player Gameplay MP4** (`<video controls preload="metadata">`) with toggle button for **0.5x Slow-Mo** (if available) AND toggle tab to inspect the **Annotated "Actual vs. High-Elo Expected" Freeze-Frame PNG** (click to open full-screen lightbox!).
       - *Right column (Expert Breakdown):* Polarity + Mistake ID badge, Timestamp, **What Happened**, **Why It Mattered**, **Better Choice**, **How a High-Elo Player Approaches This**, and an expandable **Watch Coach Concept Clip** inline MP4 player showing the matched local coach clip!
4. **Tab 3 — Personalized Daily Practice Plan:**
   - Daily time commitment badge + Focus Statement.
   - 2–3 **Drill Cards** mapped directly to the player's Top Leaks: Setup, numbered Step-by-Step Protocol, green **Pass/Fail Mastery Benchmark**, and an embedded **Coach Drill Demo MP4** player.
5. **Tab 4 — Local Coach Clip Vault Browser:**
   - Filterable grid of all harvested local `coach_clips/*.mp4` referenced in the report (showing Coach badge, Topic tags, Duration, Source YouTube link, and inline HTML5 video player).

## Technical Constraints
- Copy all referenced player clips, annotated frames, and referenced coach clips into `output/<match_id>/assets/` (`assets/player_clips/`, `assets/annotated/`, `assets/coach_clips/`) so the entire `output/<match_id>/` folder is self-contained and zippable/shareable!
- Pause other `<video>` players automatically via inline JS whenever the user hits play on a new clip.
