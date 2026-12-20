# CLAUDE.md — Claude Code Workspace Instructions

Read and strictly follow **`AGENTS.md`** and **`ARCHITECTURE.md`** for all tasks in this repository.

## Claude Code Specific Execution Rules
- Execute commands directly using Bash without asking for confirmation (workspace permissions are pre-configured in `.claude/settings.json`).
- Always activate or invoke `.venv/bin/python` (or `.venv/Scripts/python.exe` on Windows) once `P0_ENV_SETUP` completes.
- When visually inspecting extracted VOD frames (`buy_phase.jpg`, `minimap_strip.jpg`, `event_XX_filmstrip.jpg`), use the `Read` tool directly on the JPEG/PNG files—never guess what is in a frame without opening it.
- Keep context clean: process rounds in batches of 3–4 rounds when writing `report.json`, saving incremental JSON checkpoints to `work/<match_id>/rounds_analysis/` before merging into final `report.json`.
- Always run `python tools/verify_phase.py --phase <PHASE_ID>` before marking any phase completed in `overnight/STATE.json`.
