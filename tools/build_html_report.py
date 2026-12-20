#!/usr/bin/env python3
"""
Phase P3: Self-Contained Offline HTML5 Coaching Report Builder (`tools/build_html_report.py`)

Validates `report.json`, copies all referenced player MP4 clips, 0.5x slow-mo clips,
telestrator annotated PNGs, round HUD/minimap JPEGs, and matched local coach MP4 clips
into `<output_dir>/assets/`, generates the inline SVG 6-pillar radar chart, and renders
`<output_dir>/report.html` via `templates/report.html.j2` with zero external CDN dependencies.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

import jinja2
import jsonschema

from _media_utils import ROOT, format_mmss


def build_radar_svg(scores: Dict[str, float]) -> str:
    axes = [
        ("aim_hygiene", "Aim"),
        ("movement_peeking", "Move"),
        ("positioning_angles", "Angles"),
        ("utility_usage", "Utility"),
        ("teamplay_macro", "Macro"),
        ("economy_decisions", "Econ"),
    ]
    size = 204
    cx, cy = size / 2.0, size / 2.0
    r_max = 68.0

    def polar(idx: int, val_0_10: float) -> tuple[float, float]:
        ang = -math.pi / 2.0 + idx * (2.0 * math.pi / len(axes))
        rad = r_max * max(0.05, min(1.0, val_0_10 / 10.0))
        return cx + rad * math.cos(ang), cy + rad * math.sin(ang)

    parts = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" xmlns="http://www.w3.org/2000/svg">']
    # Concentric hex rings (2.5, 5.0, 7.5, 10.0)
    for ring_v in (2.5, 5.0, 7.5, 10.0):
        pts = " ".join(f"{polar(i, ring_v)[0]:.1f},{polar(i, ring_v)[1]:.1f}" for i in range(len(axes)))
        parts.append(f'<polygon points="{pts}" fill="none" stroke="#25324A" stroke-width="1" />')

    # Axis spokes + labels
    for i, (_, label) in enumerate(axes):
        ex, ey = polar(i, 10.0)
        lx, ly = polar(i, 12.6)
        parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#25324A" stroke-width="1" />')
        parts.append(
            f'<text x="{lx:.1f}" y="{ly + 4:.1f}" fill="#94A3B8" font-size="11" font-weight="600" text-anchor="middle">{label}</text>'
        )

    # Data polygon
    data_pts = [polar(i, float(scores.get(k, 5.0))) for i, (k, _) in enumerate(axes)]
    pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in data_pts)
    parts.append(
        f'<polygon points="{pts_str}" fill="rgba(56, 189, 248, 0.24)" stroke="#38BDF8" stroke-width="2.2" />'
    )
    for x, y in data_pts:
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="#10B981" stroke="#0B0F17" stroke-width="1.2" />')

    parts.append("</svg>")
    return "\n".join(parts)


def copy_into_assets(src_path_str: str, dest_dir: Path, prefix_rel: str) -> Optional[str]:
    if not src_path_str:
        return None
    sp = Path(src_path_str)
    if not sp.is_absolute():
        sp = ROOT / sp
    if not sp.is_file():
        raise FileNotFoundError(f"Referenced asset does not exist: {sp}")
    dest_dir.mkdir(parents=True, exist_ok=True)
    target = dest_dir / sp.name
    if sp.resolve() != target.resolve():
        shutil.copy2(sp, target)
    return f"./assets/{prefix_rel}/{target.name}"


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile self-contained offline HTML5 coaching dashboard.")
    ap.add_argument("--report", required=True, help="Path to validated report.json.")
    ap.add_argument("--output-dir", required=True, help="Target report directory (e.g. output/leoplayz_test).")
    ap.add_argument("--clips-index", default=str(ROOT / "coach_clips" / "clips_index.json"), help="Path to clips_index.json.")
    ap.add_argument("--timeline", default="", help="Optional path to work/<match_id>/match_timeline.json.")
    args = ap.parse_args()

    rep_path = Path(args.report)
    raw_report = json.loads(rep_path.read_text(encoding="utf-8"))
    report_schema = json.loads((ROOT / "schemas" / "report_schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(raw_report, report_schema)

    clips_idx_data = json.loads(Path(args.clips_index).read_text(encoding="utf-8"))
    clips_by_id: Dict[str, Dict[str, Any]] = {c["clip_id"]: c for c in clips_idx_data.get("clips", [])}

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    assets_player = out_dir / "assets" / "player_clips"
    assets_annot = out_dir / "assets" / "annotated"
    assets_coach = out_dir / "assets" / "coach_clips"
    assets_rounds = out_dir / "assets" / "round_hud"

    rep = copy.deepcopy(raw_report)
    match_id = rep["match_meta"]["match_id"]

    # Optional timeline lookup for Buy HUD & Minimap lightbox links
    tl_path = Path(args.timeline) if args.timeline else (ROOT / "work" / match_id / "match_timeline.json")
    tl_rounds_by_num: Dict[int, Dict[str, Any]] = {}
    if tl_path.is_file():
        try:
            tl_obj = json.loads(tl_path.read_text(encoding="utf-8"))
            for tr in tl_obj.get("rounds", []):
                tl_rounds_by_num[int(tr["round_number"])] = tr
        except Exception:
            pass

    bundled_coach_map: Dict[str, Dict[str, Any]] = {}

    def bundle_coach_clip(clip_id: Optional[str]) -> Optional[Dict[str, Any]]:
        if not clip_id:
            return None
        if clip_id in bundled_coach_map:
            return bundled_coach_map[clip_id]
        if clip_id not in clips_by_id:
            raise KeyError(f"report.json references unknown coach_clip_id: {clip_id}")
        c_entry = copy.deepcopy(clips_by_id[clip_id])
        c_entry["asset_rel"] = copy_into_assets(c_entry["local_path"], assets_coach, "coach_clips")
        bundled_coach_map[clip_id] = c_entry
        return c_entry

    # 1. Bundle Top Leaks coach clips
    for leak in rep["executive_summary"].get("top_leaks", []):
        leak["coach_clip"] = bundle_coach_clip(leak.get("coach_clip_id"))

    # 2. Bundle Rounds, Moments, Player Clips, Slow-Mo, Annotated Frames & Coach Clips
    for rd in rep.get("rounds", []):
        rnum = int(rd["round_number"])
        tr = tl_rounds_by_num.get(rnum)
        if tr and "evidence" in tr:
            ev = tr["evidence"]
            bf_p = ROOT / ev.get("buy_frame", "")
            mm_p = ROOT / ev.get("minimap_strip", "")
            if bf_p.is_file():
                assets_rounds.mkdir(parents=True, exist_ok=True)
                bf_dest = assets_rounds / f"r{rnum:02d}_buy_phase.jpg"
                shutil.copy2(bf_p, bf_dest)
                rd["buy_frame_rel"] = f"./assets/round_hud/{bf_dest.name}"
            if mm_p.is_file():
                assets_rounds.mkdir(parents=True, exist_ok=True)
                mm_dest = assets_rounds / f"r{rnum:02d}_minimap_strip.jpg"
                shutil.copy2(mm_p, mm_dest)
                rd["minimap_strip_rel"] = f"./assets/round_hud/{mm_dest.name}"

        for m in rd.get("moments", []):
            m["timestamp_mmss"] = format_mmss(float(m["timestamp_sec"]))
            m["player_asset_rel"] = copy_into_assets(m["player_clip_path"], assets_player, "player_clips")
            m["slowmo_asset_rel"] = (
                copy_into_assets(m["slowmo_clip_path"], assets_player, "player_clips")
                if m.get("slowmo_clip_path")
                else None
            )
            m["annotated_asset_rel"] = (
                copy_into_assets(m["annotated_frame_path"], assets_annot, "annotated")
                if m.get("annotated_frame_path")
                else None
            )
            m["coach_clip"] = bundle_coach_clip(m.get("coach_clip_id"))

    # 3. Bundle Practice Plan Drill Coach Clips
    for d in rep["practice_plan"].get("drills", []):
        d["coach_clip"] = bundle_coach_clip(d.get("coach_clip_id"))

    # 4. Prepare 6-pillar scorecard view model
    cat_scores = rep["executive_summary"]["category_scores"]
    pillar_defs = [
        ("aim_hygiene", "Aim & Gunfight Hygiene"),
        ("movement_peeking", "Movement & Peeking"),
        ("positioning_angles", "Positioning & Angle Geometry"),
        ("utility_usage", "Utility & Status Timing"),
        ("teamplay_macro", "Teamplay, Trades & Macro"),
        ("economy_decisions", "2026 Economy & Buy Audits"),
    ]
    score_pillars: List[Dict[str, Any]] = []
    for key, lbl in pillar_defs:
        sc = float(cat_scores.get(key, 5.0))
        t_cls = "" if sc >= 7.0 else ("warn" if sc >= 5.0 else "low")
        score_pillars.append({"key": key, "label": lbl, "score": sc, "tier_class": t_cls})

    radar_svg = build_radar_svg(cat_scores)
    bundled_list = sorted(bundled_coach_map.values(), key=lambda x: (x["coach"].lower(), x["clip_id"]))
    vault_coaches = sorted({c["coach"] for c in bundled_list})
    gen_date = str(rep["match_meta"].get("generated_at", ""))[:10]

    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(str(ROOT / "templates")),
        autoescape=jinja2.select_autoescape(["html", "xml"]),
    )
    tpl = env.get_template("report.html.j2")
    rendered_html = tpl.render(
        report=rep,
        score_pillars=score_pillars,
        radar_svg=radar_svg,
        bundled_coach_clips=bundled_list,
        vault_coaches=vault_coaches,
        generated_date=gen_date,
    )

    html_out = out_dir / "report.html"
    html_out.write_text(rendered_html, encoding="utf-8")

    # Ensure report.json also lives inside output_dir
    dest_json = out_dir / "report.json"
    if rep_path.resolve() != dest_json.resolve():
        shutil.copy2(rep_path, dest_json)

    print(
        f"[OK] Built offline HTML5 report -> {html_out} "
        f"({len(rep.get('rounds', []))} rounds, {len(bundled_list)} bundled local coach clips)"
    )


if __name__ == "__main__":
    main()
