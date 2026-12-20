#!/usr/bin/env python3
"""
Phase P2: Multimodal Evidence Pack Extractor (`tools/extract_evidence.py`)

Reads `work/<match_id>/match_timeline.json` and calibrated HUD ROIs, and generates
compact, high-clarity visual & video evidence packs for every round and event:
  - `buy_phase.jpg`          (full frame + zoomed Buy-Window & Barrier-Drop HUD audit strip)
  - `minimap_strip.jpg`      (labeled 4x3 trajectory grid across the round)
  - `rXX_eYY_filmstrip.jpg`  (labeled 3x4 high-FPS gunfight sheet with 2x crosshair zoom inset)
  - `rXX_eYY_keyframe.jpg`   (clean full-res freeze-frame ready for telestrator annotation)
  - `rXX_eYY_clip.mp4`       (playable H.264/AAC clip: 4.0s pre-roll + 2.5s post-roll)
  - `rXX_eYY_slowmo.mp4`     (playable 0.5x slow-motion H.264 tactical replay)
  - `round_XX_meta.json`     (structured round metadata for AI agent review)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import jsonschema
import numpy as np

from _media_utils import ROOT, ensure_ffmpeg_on_path, format_mmss, get_bin, probe_video


def crop_norm(frame: np.ndarray, box: List[float]) -> np.ndarray:
    h, w = frame.shape[:2]
    x1 = max(0, min(w - 1, int(round(box[0] * w))))
    y1 = max(0, min(h - 1, int(round(box[1] * h))))
    x2 = max(x1 + 1, min(w, int(round(box[2] * w))))
    y2 = max(y1 + 1, min(h, int(round(box[3] * h))))
    return frame[y1:y2, x1:x2].copy()


def draw_label_pill(
    img: np.ndarray,
    text: str,
    pos: Tuple[int, int] = (8, 8),
    bg_bgr: Tuple[int, int, int] = (18, 24, 38),
    fg_bgr: Tuple[int, int, int] = (245, 248, 255),
    border_bgr: Tuple[int, int, int] = (85, 70, 255),
    scale: float = 0.52,
) -> None:
    font = cv2.FONT_HERSHEY_SIMPLEX
    thickness = 1
    (tw, th), baseline = cv2.getTextSize(text, font, scale, thickness)
    x, y = pos
    pad_x, pad_y = 8, 6
    x2 = min(img.shape[1] - 2, x + tw + pad_x * 2)
    y2 = min(img.shape[0] - 2, y + th + baseline + pad_y * 2)
    cv2.rectangle(img, (x, y), (x2, y2), bg_bgr, -1)
    cv2.rectangle(img, (x, y), (x2, y2), border_bgr, 1)
    cv2.putText(img, text, (x + pad_x, y + pad_y + th), font, scale, fg_bgr, thickness, cv2.LINE_AA)


def read_frame_at(cap: cv2.VideoCapture, timestamp_sec: float, duration_sec: float) -> np.ndarray:
    t = max(0.0, min(max(0.0, duration_sec - 0.1), float(timestamp_sec)))
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000.0)
    ok, frame = cap.read()
    if not ok or frame is None:
        # Fallback to slightly earlier frame
        cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, (t - 0.25) * 1000.0))
        ok, frame = cap.read()
    if not ok or frame is None:
        return np.zeros((720, 1280, 3), dtype=np.uint8)
    return frame


def build_buy_phase_image(
    cap: cv2.VideoCapture,
    rd: Dict[str, Any],
    rois: Dict[str, List[float]],
    duration_sec: float,
    out_path: Path,
) -> None:
    """
    Render full buy-phase frame + bottom 2x HUD magnification strip showing both
    initial Buy Phase and post-buy Barrier-Drop loadout (HP/Shield, Abilities, Weapon/Credits, Score).
    """
    t_buy = float(rd.get("buy_phase_sec", rd["start_sec"] + 6.0))
    if rd.get("barrier_drop_sec") is not None:
        t_post = min(float(rd["end_sec"]) - 2.0, float(rd["barrier_drop_sec"]) + 1.0)
    else:
        t_post = min(float(rd["end_sec"]) - 2.0, float(rd["start_sec"]) + min(28.0, 0.35 * (rd["end_sec"] - rd["start_sec"])))

    f_buy = read_frame_at(cap, t_buy, duration_sec)
    f_post = read_frame_at(cap, t_post, duration_sec)

    base_w, base_h = 1280, 720
    top_canvas = cv2.resize(f_buy, (base_w, base_h), interpolation=cv2.INTER_AREA)
    draw_label_pill(
        top_canvas,
        f"ROUND {rd['round_number']:02d} BUY SNAPSHOT @ {format_mmss(t_buy)} ({t_buy:.1f}s)",
        pos=(14, 14),
        border_bgr=(248, 189, 56),
        scale=0.62,
    )

    # Bottom HUD audit strip (height 200px) comparing post-buy equipped HUD crops
    strip_h = 200
    strip = np.full((strip_h, base_w, 3), (15, 20, 30), dtype=np.uint8)
    cv2.line(strip, (0, 0), (base_w, 0), (74, 92, 122), 2)

    crops_spec = [
        ("SCORE & CLOCK", crop_norm(f_post, rois["top_scoreboard_and_clock"]), 290),
        ("HP & SHIELD", crop_norm(f_post, rois["hp_and_shield"]), 280),
        ("ABILITIES", crop_norm(f_post, rois["abilities_bar"]), 290),
        ("WEAPON / AMMO / CREDITS", crop_norm(f_post, rois["ammo_and_weapon"]), 380),
    ]
    x_cursor = 12
    for label, crop_img, slot_w in crops_spec:
        target_h = 135
        ch, cw = crop_img.shape[:2]
        scale = min((slot_w - 12) / max(cw, 1), target_h / max(ch, 1))
        nw = max(20, int(round(cw * scale)))
        nh = max(20, int(round(ch * scale)))
        resized = cv2.resize(crop_img, (nw, nh), interpolation=cv2.INTER_CUBIC)
        y_off = 46 + (target_h - nh) // 2
        strip[y_off : y_off + nh, x_cursor : x_cursor + nw] = resized
        cv2.rectangle(strip, (x_cursor - 2, 44), (x_cursor + slot_w - 10, 46 + target_h), (48, 64, 92), 1)
        draw_label_pill(
            strip,
            f"{label} (@{format_mmss(t_post)})",
            pos=(x_cursor, 10),
            border_bgr=(129, 185, 16),
            scale=0.44,
        )
        x_cursor += slot_w

    combined = np.vstack([top_canvas, strip])
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), combined, [cv2.IMWRITE_JPEG_QUALITY, 90])


def build_minimap_strip(
    cap: cv2.VideoCapture,
    rd: Dict[str, Any],
    rois: Dict[str, List[float]],
    duration_sec: float,
    out_path: Path,
) -> None:
    """Render a 4x3 (12-tile) timestamped minimap trajectory contact sheet across the round."""
    s_t = float(rd["start_sec"])
    e_t = float(rd["end_sec"])
    span = max(8.0, e_t - s_t)
    # Start minimap trajectory right around barrier drop so all 12 tiles capture active round movement
    if rd.get("barrier_drop_sec") is not None:
        t0 = max(s_t, float(rd["barrier_drop_sec"]) - 2.0)
    else:
        t0 = s_t + min(18.0, span * 0.22)
    t1 = max(t0 + 4.0, e_t - 3.0)
    sample_times = np.linspace(t0, t1, 12)

    cols, rows = 4, 3
    tile_w, tile_h = 340, 320
    header_h = 54
    canvas = np.full((header_h + rows * tile_h, cols * tile_w, 3), (11, 15, 23), dtype=np.uint8)

    draw_label_pill(
        canvas,
        f"ROUND {rd['round_number']:02d} MINIMAP TRAJECTORY ({format_mmss(s_t)} -> {format_mmss(e_t)})",
        pos=(14, 10),
        border_bgr=(248, 189, 56),
        scale=0.62,
    )

    for idx, ts in enumerate(sample_times):
        r_i = idx // cols
        c_i = idx % cols
        frame = read_frame_at(cap, float(ts), duration_sec)
        mm = crop_norm(frame, rois["minimap"])
        top_sb = crop_norm(frame, rois["top_scoreboard_and_clock"])

        tile = np.full((tile_h, tile_w, 3), (18, 24, 36), dtype=np.uint8)
        # Fit minimap into upper 256px
        mh, mw = mm.shape[:2]
        sc = min((tile_w - 16) / max(mw, 1), 246.0 / max(mh, 1))
        nw, nh = max(20, int(mw * sc)), max(20, int(mh * sc))
        mm_res = cv2.resize(mm, (nw, nh), interpolation=cv2.INTER_CUBIC)
        ox = (tile_w - nw) // 2
        tile[38 : 38 + nh, ox : ox + nw] = mm_res

        # Fit top scoreboard snippet at bottom 34px for alive/clock context
        sh, sw = top_sb.shape[:2]
        sb_res = cv2.resize(top_sb, (tile_w - 16, 30), interpolation=cv2.INTER_AREA)
        tile[tile_h - 34 : tile_h - 4, 8 : tile_w - 8] = sb_res

        cv2.rectangle(tile, (2, 2), (tile_w - 3, tile_h - 3), (42, 56, 82), 1)
        rel_s = ts - s_t
        draw_label_pill(
            tile,
            f"M{idx+1:02d} | {format_mmss(float(ts))} (+{rel_s:.0f}s)",
            pos=(8, 6),
            border_bgr=(248, 189, 56),
            scale=0.46,
        )

        y0 = header_h + r_i * tile_h
        x0 = c_i * tile_w
        canvas[y0 : y0 + tile_h, x0 : x0 + tile_w] = tile

    out_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_path), canvas, [cv2.IMWRITE_JPEG_QUALITY, 90])


def build_event_filmstrip_and_keyframe(
    cap: cv2.VideoCapture,
    ev: Dict[str, Any],
    rois: Dict[str, List[float]],
    vod_fps: float,
    duration_sec: float,
    filmstrip_path: Path,
    keyframe_path: Path,
) -> None:
    """
    Build a 3x4 (12-frame) timestamped gunfight filmstrip sampled at adaptive FPS
    (`min(4, max(2, vod_fps/10))`) with 2x crosshair zoom inset, plus a clean full-res keyframe.
    """
    t_center = float(ev["timestamp_sec"])
    sample_fps = min(4.0, max(2.0, round(vod_fps / 10.0, 1)))
    dt_step = 1.0 / sample_fps
    # 9 frames leading up to t_center + 3 frames after
    times = [max(0.0, min(duration_sec - 0.05, t_center + (i - 8) * dt_step)) for i in range(12)]

    cols, rows = 3, 4
    cell_w, cell_h = 640, 360
    header_h = 54
    canvas = np.full((header_h + rows * cell_h, cols * cell_w, 3), (11, 15, 23), dtype=np.uint8)
    draw_label_pill(
        canvas,
        f"EVENT {ev['event_id']} ({ev['event_type'].upper()}) @ {format_mmss(t_center)} ({t_center:.2f}s) | {sample_fps:.1f} FPS STRIP",
        pos=(14, 10),
        border_bgr=(85, 70, 255),
        scale=0.65,
    )

    keyframe_saved = False
    for idx, ts in enumerate(times):
        frame = read_frame_at(cap, ts, duration_sec)
        # Save clean unmodified keyframe slightly before or at peak contact (panel 8 of 12, t_center - dt_step)
        if idx == 7 or (idx == len(times) - 1 and not keyframe_saved):
            keyframe_path.parent.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(keyframe_path), frame, [cv2.IMWRITE_JPEG_QUALITY, 93])
            keyframe_saved = True

        panel = cv2.resize(frame, (cell_w, cell_h), interpolation=cv2.INTER_AREA)

        # Add 2x crosshair zoom inset in bottom-left corner
        xh_crop = crop_norm(frame, rois["crosshair_center_zoom"])
        inset_w, inset_h = 156, 108
        inset = cv2.resize(xh_crop, (inset_w, inset_h), interpolation=cv2.INTER_CUBIC)
        # Subtle center crosshair tick marks on inset border
        cx_i, cy_i = inset_w // 2, inset_h // 2
        cv2.line(inset, (cx_i - 10, cy_i), (cx_i - 4, cy_i), (248, 189, 56), 1)
        cv2.line(inset, (cx_i + 4, cy_i), (cx_i + 10, cy_i), (248, 189, 56), 1)
        cv2.line(inset, (cx_i, cy_i - 10), (cx_i, cy_i - 4), (248, 189, 56), 1)
        cv2.line(inset, (cx_i, cy_i + 4), (cx_i, cy_i + 10), (248, 189, 56), 1)

        iy1 = cell_h - inset_h - 8
        ix1 = 8
        panel[iy1 : iy1 + inset_h, ix1 : ix1 + inset_w] = inset
        cv2.rectangle(panel, (ix1, iy1), (ix1 + inset_w, iy1 + inset_h), (248, 189, 56), 1)

        # Also magnify Shooting Error Graph ROI next to crosshair inset if configured
        if "shooting_error_graph" in rois:
            se_crop = crop_norm(frame, rois["shooting_error_graph"])
            se_w, se_h = 118, 68
            se_inset = cv2.resize(se_crop, (se_w, se_h), interpolation=cv2.INTER_CUBIC)
            sy1 = cell_h - se_h - 8
            sx1 = ix1 + inset_w + 6
            panel[sy1 : sy1 + se_h, sx1 : sx1 + se_w] = se_inset
            cv2.rectangle(panel, (sx1, sy1), (sx1 + se_w, sy1 + se_h), (85, 70, 255), 1)

        rel_dt = ts - t_center
        is_contact = idx in (7, 8)
        draw_label_pill(
            panel,
            f"F{idx+1:02d} | {ts:.2f}s ({rel_dt:+.2f}s)",
            pos=(8, 8),
            border_bgr=(85, 70, 255) if is_contact else (90, 110, 140),
            scale=0.50,
        )
        cv2.rectangle(panel, (0, 0), (cell_w - 1, cell_h - 1), (85, 70, 255) if is_contact else (38, 50, 74), 2 if is_contact else 1)

        r_i = idx // cols
        c_i = idx % cols
        y0 = header_h + r_i * cell_h
        x0 = c_i * cell_w
        canvas[y0 : y0 + cell_h, x0 : x0 + cell_w] = panel

    filmstrip_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(filmstrip_path), canvas, [cv2.IMWRITE_JPEG_QUALITY, 89])


def slice_event_clips(
    video_path: Path,
    timestamp_sec: float,
    duration_sec: float,
    clip_path: Path,
    slowmo_path: Path,
) -> None:
    """Slice playable H.264/AAC normal-speed clip and 0.5x tactical slow-motion MP4."""
    ffmpeg_bin = get_bin("ffmpeg")
    clip_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Normal speed clip: [t - 4.0s .. t + 2.5s]
    s_norm = max(0.0, timestamp_sec - 4.0)
    e_norm = min(duration_sec, max(s_norm + 2.5, timestamp_sec + 2.5))
    dur_norm = max(2.2, e_norm - s_norm)
    vf_even = "scale='min(1280,iw)':'min(720,ih)':force_original_aspect_ratio=decrease,pad=ceil(iw/2)*2:ceil(ih/2)*2"

    if not (clip_path.is_file() and probe_video(clip_path, min_dur=1.8)[0]):
        cmd_norm = [
            ffmpeg_bin,
            "-y",
            "-ss",
            f"{s_norm:.2f}",
            "-i",
            str(video_path),
            "-t",
            f"{dur_norm:.2f}",
            "-vf",
            vf_even,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(clip_path),
        ]
        res = subprocess.run(cmd_norm, capture_output=True, text=True, timeout=120)
        if res.returncode != 0:
            raise RuntimeError(f"Failed slicing event clip {clip_path}: {res.stderr[-300:]}")

    # 2. 0.5x Slow-Mo replay: [t - 2.2s .. t + 1.0s] stretched 2x -> ~6.4s
    s_slow = max(0.0, timestamp_sec - 2.2)
    e_slow = min(duration_sec, max(s_slow + 1.6, timestamp_sec + 1.0))
    dur_slow = max(1.6, e_slow - s_slow)

    if not (slowmo_path.is_file() and probe_video(slowmo_path, min_dur=2.0)[0]):
        cmd_slow = [
            ffmpeg_bin,
            "-y",
            "-ss",
            f"{s_slow:.2f}",
            "-i",
            str(video_path),
            "-t",
            f"{dur_slow:.2f}",
            "-vf",
            f"{vf_even},setpts=2.0*PTS",
            "-an",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            str(slowmo_path),
        ]
        res_s = subprocess.run(cmd_slow, capture_output=True, text=True, timeout=120)
        if res_s.returncode != 0:
            raise RuntimeError(f"Failed slicing slowmo clip {slowmo_path}: {res_s.stderr[-300:]}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Extract multimodal evidence packs for every round and event.")
    ap.add_argument("--timeline", required=True, help="Path to work/<match_id>/match_timeline.json.")
    ap.add_argument("--roi-config", default="", help="Optional path to calibrated HUD ROI JSON.")
    ap.add_argument("--force", action="store_true", help="Regenerate images/clips even if they exist.")
    args = ap.parse_args()

    ensure_ffmpeg_on_path()
    tl_path = Path(args.timeline)
    timeline = json.loads(tl_path.read_text(encoding="utf-8"))
    match_id = timeline["match_id"]
    work_dir = ROOT / "work" / match_id

    src_vid = Path(timeline["source_video"])
    if not src_vid.is_absolute():
        src_vid = ROOT / src_vid
    ok, vmeta, msg = probe_video(src_vid, min_dur=10.0)
    if not ok:
        raise RuntimeError(f"Source video unavailable: {msg}")

    roi_path = Path(args.roi_config) if args.roi_config else (work_dir / "hud_roi_calibrated.json")
    if not roi_path.is_file():
        roi_path = ROOT / "tools" / "hud_roi_default.json"
    rois = json.loads(roi_path.read_text(encoding="utf-8"))["rois"]

    cap = cv2.VideoCapture(str(src_vid))
    if not cap.isOpened():
        raise RuntimeError(f"OpenCV failed to open {src_vid}")

    rounds = timeline.get("rounds", [])
    print(f"[EXTRACT] Building evidence packs for {len(rounds)} rounds ({src_vid.name})...")

    for rd in rounds:
        rnum = rd["round_number"]
        ev_pack = rd["evidence"]
        buy_jpg = ROOT / ev_pack["buy_frame"]
        mm_jpg = ROOT / ev_pack["minimap_strip"]
        round_dir = buy_jpg.parent
        round_dir.mkdir(parents=True, exist_ok=True)

        if args.force or not buy_jpg.is_file() or buy_jpg.stat().st_size < 5_000:
            build_buy_phase_image(cap, rd, rois, vmeta["duration_sec"], buy_jpg)
        if args.force or not mm_jpg.is_file() or mm_jpg.stat().st_size < 5_000:
            build_minimap_strip(cap, rd, rois, vmeta["duration_sec"], mm_jpg)

        for ev in ev_pack.get("events", []):
            fs_jpg = ROOT / ev["filmstrip_jpg"]
            kf_jpg = ROOT / ev.get("keyframe_jpg", ev["filmstrip_jpg"].replace("_filmstrip.jpg", "_keyframe.jpg"))
            ev["keyframe_jpg"] = str(kf_jpg.relative_to(ROOT)).replace("\\", "/")
            clip_mp4 = ROOT / ev["clip_mp4"]
            slow_mp4 = ROOT / ev.get("slowmo_clip_mp4", ev["clip_mp4"].replace("_clip.mp4", "_slowmo.mp4"))
            ev["slowmo_clip_mp4"] = str(slow_mp4.relative_to(ROOT)).replace("\\", "/")

            if args.force or not fs_jpg.is_file() or not kf_jpg.is_file():
                build_event_filmstrip_and_keyframe(
                    cap=cap,
                    ev=ev,
                    rois=rois,
                    vod_fps=vmeta["fps"],
                    duration_sec=vmeta["duration_sec"],
                    filmstrip_path=fs_jpg,
                    keyframe_path=kf_jpg,
                )
            if args.force or not clip_mp4.is_file() or not slow_mp4.is_file():
                slice_event_clips(
                    video_path=src_vid,
                    timestamp_sec=float(ev["timestamp_sec"]),
                    duration_sec=vmeta["duration_sec"],
                    clip_path=clip_mp4,
                    slowmo_path=slow_mp4,
                )

        round_meta = {
            "match_id": match_id,
            "round_number": rnum,
            "score_display": rd.get("score_display", ""),
            "side": rd.get("side", "Unknown"),
            "start_sec": rd["start_sec"],
            "end_sec": rd["end_sec"],
            "buy_phase_sec": rd.get("buy_phase_sec"),
            "evidence": ev_pack,
        }
        (round_dir / f"round_{rnum:02d}_meta.json").write_text(
            json.dumps(round_meta, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(f"  [OK] Round {rnum:02d}: buy_phase.jpg, minimap_strip.jpg, {len(ev_pack.get('events', []))} event filmstrips + MP4s")

    cap.release()

    # Validate & persist updated timeline paths
    schema = json.loads((ROOT / "schemas" / "match_timeline_schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(timeline, schema)
    tl_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Evidence extraction complete for {match_id}.")


if __name__ == "__main__":
    main()
