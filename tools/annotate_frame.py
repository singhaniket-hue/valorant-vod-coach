#!/usr/bin/env python3
"""
Phase P2: Broadcast-Grade Esports Telestrator Annotator (`tools/annotate_frame.py`)

Renders clean tactical coaching overlays ("ACTUAL" vs. "EXPECTED HIGH-ELO") onto
Valorant freeze-frames using normalized [0.0 - 1.0] coordinates.

Supported `annotation_spec` fields (all optional & composable):
  - `source_image`: workspace-relative or absolute image path (optional if `--video` + `timestamp_sec` used)
  - `timestamp_sec`: exact video timestamp to grab if `source_image` omitted
  - `headline`: top tactical badge text
  - `caption`: bottom summary strip explaining Actual vs. Expected
  - `actual_point`: [x, y] normalized point (drawn in Valorant Coral Red #FF4655)
  - `label_actual`: text callout attached to `actual_point` or `actual_box`
  - `expected_point`: [x, y] normalized point (drawn in Emerald Green #10B981)
  - `label_expected`: text callout attached to `expected_point` or `expected_box`
  - `arrow`: [x1, y1, x2, y2] primary correction vector (or `arrows`: list of `{from, to, color, label}`)
  - `box` or `boxes`: `[x1, y1, x2, y2]` or list of `{rect: [x1,y1,x2,y2], color, label}`
  - `sightlines`: list of `[x1, y1, x2, y2]` dashed lines (e.g., 188cm head-height reference line)

Modes:
  1. Single frame:
     `python tools/annotate_frame.py --input keyframe.jpg --output out.png --spec '{"actual_point":[0.48,0.56],...}'`
  2. Batch from `report.json`:
     `python tools/annotate_frame.py --report output/leoplayz_test/report.json --video test_data/leoplayz_test_vod.mp4`
"""
from __future__ import annotations

import argparse
import json
import math
import textwrap
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from _media_utils import ROOT, format_mmss

PALETTE = {
    "red": (255, 70, 85, 255),        # #FF4655 Mistake / Actual
    "red_fill": (255, 70, 85, 48),
    "green": (16, 185, 129, 255),     # #10B981 Expected / High-Elo
    "green_fill": (16, 185, 129, 48),
    "cyan": (56, 189, 248, 255),      # #38BDF8 Info / Reference
    "amber": (245, 158, 11, 255),     # #F59E0B Warning / Utility
    "panel_bg": (11, 15, 23, 224),
    "border": (45, 62, 92, 255),
    "white": (248, 250, 252, 255),
    "muted": (175, 190, 215, 255),
}


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
        if bold
        else "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]
    for c in candidates:
        if Path(c).is_file():
            try:
                return ImageFont.truetype(c, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def resolve_color(name: Optional[str], default: str = "cyan") -> Tuple[int, int, int, int]:
    if not name:
        return PALETTE[default]
    key = name.lower().strip()
    if key in PALETTE:
        return PALETTE[key]
    if key in ("actual", "mistake", "danger"):
        return PALETTE["red"]
    if key in ("expected", "good", "optimal"):
        return PALETTE["green"]
    return PALETTE[default]


def draw_arrow(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    color: Tuple[int, int, int, int],
    width: int = 4,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 4:
        return
    # Dark outline for contrast against bright game walls
    draw.line([p1, p2], fill=(8, 12, 18, 210), width=width + 4)
    draw.line([p1, p2], fill=color, width=width)

    angle = math.atan2(dy, dx)
    head_len = max(14, width * 4)
    head_ang = 0.48
    lx = int(round(x2 - head_len * math.cos(angle - head_ang)))
    ly = int(round(y2 - head_len * math.sin(angle - head_ang)))
    rx = int(round(x2 - head_len * math.cos(angle + head_ang)))
    ry = int(round(y2 - head_len * math.sin(angle + head_ang)))
    draw.polygon([(x2, y2), (lx, ly), (rx, ry)], fill=color, outline=(8, 12, 18, 220))


def draw_dashed_line(
    draw: ImageDraw.ImageDraw,
    p1: Tuple[int, int],
    p2: Tuple[int, int],
    color: Tuple[int, int, int, int],
    dash_len: int = 12,
    gap_len: int = 8,
    width: int = 2,
) -> None:
    x1, y1 = p1
    x2, y2 = p2
    total = math.hypot(x2 - x1, y2 - y1)
    if total < 2:
        return
    ux, uy = (x2 - x1) / total, (y2 - y1) / total
    pos = 0.0
    while pos < total:
        end_p = min(total, pos + dash_len)
        sx, sy = int(round(x1 + ux * pos)), int(round(y1 + uy * pos))
        ex, ey = int(round(x1 + ux * end_p)), int(round(y1 + uy * end_p))
        draw.line([(sx, sy), (ex, ey)], fill=(8, 12, 18, 180), width=width + 2)
        draw.line([(sx, sy), (ex, ey)], fill=color, width=width)
        pos += dash_len + gap_len


def draw_reticle_marker(
    draw: ImageDraw.ImageDraw,
    pt: Tuple[int, int],
    color: Tuple[int, int, int, int],
    style: str = "actual",
) -> None:
    x, y = pt
    r = 16
    draw.ellipse([(x - r - 2, y - r - 2), (x + r + 2, y + r + 2)], outline=(8, 12, 18, 220), width=5)
    draw.ellipse([(x - r, y - r), (x + r, y + r)], outline=color, width=3)
    if style == "actual":
        # X marker inside circle for actual mistake point
        d = 7
        draw.line([(x - d, y - d), (x + d, y + d)], fill=color, width=3)
        draw.line([(x - d, y + d), (x + d, y - d)], fill=color, width=3)
    else:
        # Crisp target crosshair ticks for expected high-elo placement
        draw.line([(x - r - 7, y), (x - 5, y)], fill=color, width=3)
        draw.line([(x + 5, y), (x + r + 7, y)], fill=color, width=3)
        draw.line([(x, y - r - 7), (x, y - 5)], fill=color, width=3)
        draw.line([(x, y + 5), (x, y + r + 7)], fill=color, width=3)
        draw.ellipse([(x - 3, y - 3), (x + 3, y + 3)], fill=color)


def draw_callout_tag(
    draw: ImageDraw.ImageDraw,
    anchor: Tuple[int, int],
    text: str,
    accent: Tuple[int, int, int, int],
    canvas_size: Tuple[int, int],
    font: ImageFont.ImageFont,
    offset: Tuple[int, int] = (20, -34),
) -> None:
    if not text:
        return
    cw, ch = canvas_size
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 11, 7
    bw, bh = tw + pad_x * 2 + 6, th + pad_y * 2

    bx = anchor[0] + offset[0]
    by = anchor[1] + offset[1]
    if bx + bw > cw - 12:
        bx = anchor[0] - bw - 18
    bx = max(12, min(cw - bw - 12, bx))
    by = max(56, min(ch - bh - 76, by))

    draw.rounded_rectangle([(bx, by), (bx + bw, by + bh)], radius=6, fill=PALETTE["panel_bg"], outline=accent, width=2)
    draw.rectangle([(bx, by), (bx + 5, by + bh)], fill=accent)
    draw.text((bx + pad_x + 4, by + pad_y - 1), text, font=font, fill=PALETTE["white"])


def render_annotation(base_bgr: np.ndarray, spec: Dict[str, Any], out_png: Path) -> None:
    target_w, target_h = 1280, 720
    resized = cv2.resize(base_bgr, (target_w, target_h), interpolation=cv2.INTER_AREA)
    rgb = cv2.cvtColor(resized, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb).convert("RGBA")
    overlay = Image.new("RGBA", (target_w, target_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    font_hdr = load_font(17, bold=True)
    font_tag = load_font(15, bold=True)
    font_cap = load_font(15, bold=False)

    def to_px(pt: List[float]) -> Tuple[int, int]:
        return (
            max(6, min(target_w - 6, int(round(float(pt[0]) * target_w)))),
            max(6, min(target_h - 6, int(round(float(pt[1]) * target_h)))),
        )

    # 1. Dashed reference sightlines (e.g. 188cm head-height line)
    for sl in spec.get("sightlines", []):
        if isinstance(sl, (list, tuple)) and len(sl) == 4:
            draw_dashed_line(draw, to_px([sl[0], sl[1]]), to_px([sl[2], sl[3]]), PALETTE["cyan"])
        elif isinstance(sl, dict) and len(sl.get("line", [])) == 4:
            ln = sl["line"]
            col = resolve_color(sl.get("color"), "cyan")
            draw_dashed_line(draw, to_px([ln[0], ln[1]]), to_px([ln[2], ln[3]]), col)
            if sl.get("label"):
                draw_callout_tag(draw, to_px([ln[0], ln[1]]), sl["label"], col, (target_w, target_h), font_tag, (8, -28))

    # 2. Bounding boxes
    boxes: List[Dict[str, Any]] = []
    if isinstance(spec.get("box"), (list, tuple)) and len(spec["box"]) == 4:
        boxes.append({"rect": spec["box"], "color": "amber", "label": spec.get("box_label", "")})
    for b in spec.get("boxes", []):
        if isinstance(b, dict) and len(b.get("rect", [])) == 4:
            boxes.append(b)
    for b in boxes:
        r = b["rect"]
        p1, p2 = to_px([r[0], r[1]]), to_px([r[2], r[3]])
        x1, x2 = min(p1[0], p2[0]), max(p1[0], p2[0])
        y1, y2 = min(p1[1], p2[1]), max(p1[1], p2[1])
        col = resolve_color(b.get("color"), "amber")
        fill_col = (col[0], col[1], col[2], 38)
        draw.rounded_rectangle([(x1, y1), (x2, y2)], radius=6, fill=fill_col, outline=col, width=3)
        if b.get("label"):
            draw_callout_tag(draw, (x1, y1), str(b["label"]), col, (target_w, target_h), font_tag, (0, -34))

    # 3. Arrows
    arrows: List[Dict[str, Any]] = []
    if isinstance(spec.get("arrow"), (list, tuple)) and len(spec["arrow"]) == 4:
        a = spec["arrow"]
        arrows.append({"from": [a[0], a[1]], "to": [a[2], a[3]], "color": "green", "label": ""})
    elif (
        not spec.get("arrow")
        and not spec.get("arrows")
        and isinstance(spec.get("actual_point"), (list, tuple))
        and isinstance(spec.get("expected_point"), (list, tuple))
    ):
        arrows.append({"from": spec["actual_point"], "to": spec["expected_point"], "color": "green", "label": ""})

    for a in spec.get("arrows", []):
        if isinstance(a, dict) and len(a.get("from", [])) == 2 and len(a.get("to", [])) == 2:
            arrows.append(a)

    for a in arrows:
        p1, p2 = to_px(a["from"]), to_px(a["to"])
        col = resolve_color(a.get("color"), "green")
        draw_arrow(draw, p1, p2, col, width=4)
        if a.get("label"):
            mid = ((p1[0] + p2[0]) // 2, (p1[1] + p2[1]) // 2)
            draw_callout_tag(draw, mid, str(a["label"]), col, (target_w, target_h), font_tag, (10, -28))

    # 4. Actual & Expected Reticle Points + Labels
    if isinstance(spec.get("actual_point"), (list, tuple)) and len(spec["actual_point"]) == 2:
        ap_px = to_px(spec["actual_point"])
        draw_reticle_marker(draw, ap_px, PALETTE["red"], style="actual")
        lbl_a = spec.get("label_actual") or "ACTUAL"
        draw_callout_tag(draw, ap_px, f"ACTUAL: {lbl_a}" if not str(lbl_a).upper().startswith("ACTUAL") else str(lbl_a), PALETTE["red"], (target_w, target_h), font_tag, (20, 14))

    if isinstance(spec.get("expected_point"), (list, tuple)) and len(spec["expected_point"]) == 2:
        ep_px = to_px(spec["expected_point"])
        draw_reticle_marker(draw, ep_px, PALETTE["green"], style="expected")
        lbl_e = spec.get("label_expected") or "HIGH-ELO EXPECTED"
        draw_callout_tag(draw, ep_px, f"EXPECTED: {lbl_e}" if not str(lbl_e).upper().startswith("EXPECTED") else str(lbl_e), PALETTE["green"], (target_w, target_h), font_tag, (20, -44))

    # 5. Top Tactical Header Pill
    headline = spec.get("headline", "")
    ts_val = spec.get("timestamp_sec")
    hdr_parts = ["TELESTRATOR ANALYSIS"]
    if ts_val is not None:
        hdr_parts.append(f"@ {format_mmss(float(ts_val))}")
    if headline:
        hdr_parts.append(str(headline))
    hdr_text = "  |  ".join(hdr_parts)
    h_box = draw.textbbox((0, 0), hdr_text, font=font_hdr)
    hw = min(target_w - 28, (h_box[2] - h_box[0]) + 32)
    draw.rounded_rectangle([(14, 12), (14 + hw, 48)], radius=7, fill=PALETTE["panel_bg"], outline=PALETTE["cyan"], width=2)
    draw.text((28, 19), hdr_text, font=font_hdr, fill=PALETTE["white"])

    # 6. Bottom Coaching Caption Banner + Legend
    caption = str(spec.get("caption") or "").strip()
    if caption:
        wrapped = textwrap.wrap(caption, width=112)[:2]
        bar_h = 26 + len(wrapped) * 21
        y_top = target_h - bar_h - 10
        draw.rounded_rectangle(
            [(14, y_top), (target_w - 14, target_h - 10)],
            radius=8,
            fill=PALETTE["panel_bg"],
            outline=PALETTE["border"],
            width=2,
        )
        # Color legend dots on right
        draw.ellipse([(target_w - 270, y_top + 9), (target_w - 258, y_top + 21)], fill=PALETTE["red"])
        draw.text((target_w - 252, y_top + 6), "Actual", font=font_tag, fill=PALETTE["muted"])
        draw.ellipse([(target_w - 178, y_top + 9), (target_w - 166, y_top + 21)], fill=PALETTE["green"])
        draw.text((target_w - 160, y_top + 6), "High-Elo Expected", font=font_tag, fill=PALETTE["muted"])

        for idx, line in enumerate(wrapped):
            draw.text((28, y_top + 11 + idx * 21), line, font=font_cap, fill=PALETTE["white"])

    final = Image.alpha_composite(img, overlay).convert("RGB")
    out_png.parent.mkdir(parents=True, exist_ok=True)
    final.save(str(out_png), format="PNG", optimize=True)


def grab_frame_from_video(video_path: Path, timestamp_sec: float) -> np.ndarray:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video {video_path}")
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, float(timestamp_sec)) * 1000.0)
    ok, frame = cap.read()
    cap.release()
    if not ok or frame is None:
        raise RuntimeError(f"Failed reading frame at {timestamp_sec}s from {video_path}")
    return frame


def main() -> None:
    ap = argparse.ArgumentParser(description="Render tactical coaching telestrator overlays onto freeze-frames.")
    ap.add_argument("--input", help="Source image path for single-frame mode.")
    ap.add_argument("--video", help="Source video MP4 (used with --timestamp or --report).")
    ap.add_argument("--timestamp", type=float, default=None, help="Timestamp in seconds if extracting from --video.")
    ap.add_argument("--output", help="Output PNG path for single-frame mode.")
    ap.add_argument("--spec", help="Inline JSON string or path to JSON file with annotation_spec.")
    ap.add_argument("--report", help="Batch mode: path to report.json to render all moment annotation_specs.")
    args = ap.parse_args()

    if args.report:
        rep_path = Path(args.report)
        rep = json.loads(rep_path.read_text(encoding="utf-8"))
        vid_path = Path(args.video) if args.video else None
        if vid_path and not vid_path.is_absolute():
            vid_path = ROOT / vid_path

        rendered = 0
        for rd in rep.get("rounds", []):
            for m in rd.get("moments", []):
                spec = m.get("annotation_spec")
                if not spec:
                    continue
                out_rel = m.get("annotated_frame_path") or f"output/{rep['match_meta']['match_id']}/annotated/{m['moment_id'].lower()}_annotated.png"
                m["annotated_frame_path"] = out_rel
                out_png = ROOT / out_rel if not Path(out_rel).is_absolute() else Path(out_rel)

                src_img_path = spec.get("source_image")
                base_bgr: Optional[np.ndarray] = None
                if src_img_path:
                    sp = ROOT / src_img_path if not Path(src_img_path).is_absolute() else Path(src_img_path)
                    if sp.is_file():
                        base_bgr = cv2.imread(str(sp))
                if base_bgr is None:
                    if not vid_path or not vid_path.is_file():
                        raise RuntimeError(f"Moment {m['moment_id']} needs --video or valid annotation_spec.source_image")
                    ts = float(spec.get("timestamp_sec", m["timestamp_sec"]))
                    base_bgr = grab_frame_from_video(vid_path, ts)

                merged_spec = dict(spec)
                merged_spec.setdefault("headline", m.get("headline", ""))
                merged_spec.setdefault("timestamp_sec", m.get("timestamp_sec"))
                render_annotation(base_bgr, merged_spec, out_png)
                rendered += 1
                print(f"  [ANNOTATED] {m['moment_id']} -> {out_rel}")

        rep_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Rendered {rendered} telestrator frames for {rep_path.name}.")
        return

    # Single-frame mode
    if not args.output or not args.spec:
        ap.error("Single-frame mode requires --output and --spec (plus --input or --video + --timestamp).")

    spec_arg = args.spec.strip()
    if Path(spec_arg).is_file():
        spec_obj = json.loads(Path(spec_arg).read_text(encoding="utf-8"))
    else:
        spec_obj = json.loads(spec_arg)

    if args.input:
        inp = Path(args.input)
        base_bgr = cv2.imread(str(inp))
        if base_bgr is None:
            raise RuntimeError(f"Could not read input image: {inp}")
    elif args.video and args.timestamp is not None:
        base_bgr = grab_frame_from_video(Path(args.video), args.timestamp)
        spec_obj.setdefault("timestamp_sec", args.timestamp)
    else:
        ap.error("Provide --input image or (--video and --timestamp).")
        return

    render_annotation(base_bgr, spec_obj, Path(args.output))
    print(f"[OK] Rendered annotated frame -> {args.output}")


if __name__ == "__main__":
    main()
