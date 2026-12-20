#!/usr/bin/env python3
"""
Phase P2: Deterministic Round & Combat-Event Segmentation (`tools/segment_rounds.py`)

Scans a Valorant VOD using calibrated HUD ROIs (`hud_roi_calibrated.json` or
`tools/hud_roi_default.json`), combining:
  - HUD visual state signals (buy menu grid, respawn scene cuts, center round-start/end
    banners, bottom weapon/HP HUD presence vs death/spectator state, killfeed spikes,
    damage red-vignette flashes, Attack/Defense top-scoreboard color cues)
  - Audio RMS transient envelope (gunfire / spike / announcer peaks)
  - Optional RapidOCR pass on `top_scoreboard_and_clock` & `center_banner` when available
    (graceful fallback to pure OpenCV + audio signals if absent)

Outputs `work/<match_id>/match_timeline.json` validated against `schemas/match_timeline_schema.json`.
"""
from __future__ import annotations

import argparse
import json
import math
import re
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
    return frame[y1:y2, x1:x2]


def extract_audio_rms_1hz(video_path: Path, total_secs: int) -> np.ndarray:
    """Extract 1-Hz audio RMS energy vector via ffmpeg mono PCM pipe."""
    ffmpeg_bin = get_bin("ffmpeg")
    sr = 4000
    cmd = [
        ffmpeg_bin,
        "-v",
        "error",
        "-i",
        str(video_path),
        "-vn",
        "-ac",
        "1",
        "-ar",
        str(sr),
        "-f",
        "s16le",
        "-",
    ]
    rms = np.zeros(max(1, total_secs), dtype=np.float32)
    try:
        res = subprocess.run(cmd, capture_output=True, timeout=120)
        if res.returncode != 0 or not res.stdout:
            return rms
        samples = np.frombuffer(res.stdout, dtype=np.int16).astype(np.float32) / 32768.0
        for sec in range(min(total_secs, len(samples) // sr)):
            chunk = samples[sec * sr : (sec + 1) * sr]
            rms[sec] = float(np.sqrt(np.mean(chunk * chunk) + 1e-9))
    except Exception:
        pass
    p95 = float(np.percentile(rms, 95)) if np.any(rms > 0) else 1.0
    if p95 > 1e-6:
        rms = np.clip(rms / p95, 0.0, 2.0)
    return rms


def try_init_ocr():
    try:
        from rapidocr_onnxruntime import RapidOCR  # type: ignore

        return RapidOCR()
    except Exception:
        return None


def parse_clock_str(txt: str) -> Optional[int]:
    """Parse M:SS round clock like '1:39' or '0:28' into seconds [0..115]."""
    m = re.search(r"\b([01])\s*[:\.]\s*([0-5]\d)\b", txt)
    if not m:
        return None
    mins = int(m.group(1))
    secs = int(m.group(2))
    val = mins * 60 + secs
    return val if 0 <= val <= 110 else None


def detect_buy_menu_grid(frame: np.ndarray) -> float:
    """
    Detect Valorant Buy Menu ('B') screen: dark semi-transparent central grid
    with strong horizontal/vertical UI borders and desaturated interior.
    """
    h, w = frame.shape[:2]
    shop = frame[int(0.16 * h) : int(0.84 * h), int(0.20 * w) : int(0.80 * w)]
    hsv = cv2.cvtColor(shop, cv2.COLOR_BGR2HSV)
    mean_sat = float(np.mean(hsv[:, :, 1]))
    mean_val = float(np.mean(hsv[:, :, 2]))
    if mean_sat > 72 or not (25 <= mean_val <= 130):
        return 0.0
    edges = cv2.Canny(shop[:, :, 1], 45, 130)
    # Strong axis-aligned box structure
    horiz = float(np.mean(np.mean(edges > 0, axis=1) > 0.22))
    vert = float(np.mean(np.mean(edges > 0, axis=0) > 0.20))
    if horiz > 0.03 and vert > 0.03:
        return min(1.0, (horiz + vert) * 4.5)
    return 0.0


def detect_side_from_scoreboard(top_roi: np.ndarray) -> str:
    """
    Infer Attack vs Defense from left-team (ally) vs right-team (enemy) HUD tint
    around the score boxes, or Spike icon presence. Returns 'Attack', 'Defense', or 'Unknown'.
    """
    # Valorant allies are always teal/green on left score box, enemies coral/red on right;
    # Attack vs Defense is best confirmed visually by the agent in P6, so return Unknown
    # unless distinct spike-carrier gold badge is clear. Keep 'Unknown' when uncertain per QUALITY_BAR.md.
    return "Unknown"


def scan_vod_1hz(
    video_path: Path,
    rois: Dict[str, List[float]],
    duration_sec: float,
    fps: float,
) -> Tuple[List[Dict[str, Any]], Optional[Any]]:
    """Sample VOD at 1 Hz and compute time-series HUD & combat features."""
    total_secs = max(1, int(math.floor(duration_sec)))
    audio_rms = extract_audio_rms_1hz(video_path, total_secs + 2)
    ocr_engine = try_init_ocr()

    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Failed to open video: {video_path}")

    records: List[Dict[str, Any]] = []
    prev_small: Optional[np.ndarray] = None
    prev_kf: Optional[np.ndarray] = None
    prev_hp: Optional[np.ndarray] = None

    step_frames = max(1, int(round(fps)))
    frame_idx = 0
    sec_idx = 0

    while sec_idx < total_secs:
        ok, frame = cap.read()
        if not ok or frame is None:
            break

        t_sec = round(frame_idx / max(fps, 1.0), 2)

        # Global downsampled luma for scene/respawn cut detection
        small = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (160, 90))
        scene_diff = 0.0
        if prev_small is not None:
            scene_diff = float(np.mean(np.abs(small.astype(np.float32) - prev_small.astype(np.float32)))) / 255.0
        prev_small = small

        # Minimap edge activity (confirms in-match HUD vs non-game screen)
        mm_crop = crop_norm(frame, rois["minimap"])
        mm_gray = cv2.cvtColor(mm_crop, cv2.COLOR_BGR2GRAY)
        mm_edges = float(np.mean(cv2.Canny(mm_gray, 50, 150) > 0))

        # Top scoreboard & clock crop
        top_crop = crop_norm(frame, rois["top_scoreboard_and_clock"])
        top_gray = cv2.cvtColor(top_crop, cv2.COLOR_BGR2GRAY)
        top_bright = float(np.mean(top_gray > 185))

        # Center banner ("BUY PHASE" / "ROUND WON" / "DEFEAT" / "CLUTCH")
        banner_crop = crop_norm(frame, rois["center_banner"])
        banner_gray = cv2.cvtColor(banner_crop, cv2.COLOR_BGR2GRAY)
        banner_edges = float(np.mean(cv2.Canny(banner_gray, 70, 180) > 0))
        banner_bright = float(np.mean(banner_gray > 210))

        # Killfeed change score
        kf_crop = crop_norm(frame, rois["killfeed"])
        kf_gray = cv2.cvtColor(kf_crop, cv2.COLOR_BGR2GRAY)
        kf_diff = 0.0
        if prev_kf is not None and prev_kf.shape == kf_gray.shape:
            kf_diff = float(np.mean(np.abs(kf_gray.astype(np.float32) - prev_kf.astype(np.float32)))) / 255.0
        # Self-kill/death gold/red highlight pixels in killfeed
        kf_hsv = cv2.cvtColor(kf_crop, cv2.COLOR_BGR2HSV)
        kf_red_gold = float(
            np.mean(((kf_hsv[:, :, 0] <= 28) | (kf_hsv[:, :, 0] >= 165)) & (kf_hsv[:, :, 1] > 120) & (kf_hsv[:, :, 2] > 140))
        )
        prev_kf = kf_gray

        # HP & shield bar + weapon HUD alive check
        hp_crop = crop_norm(frame, rois["hp_and_shield"])
        hp_gray = cv2.cvtColor(hp_crop, cv2.COLOR_BGR2GRAY)
        hp_bright = float(np.mean(hp_gray > 195))
        hp_diff = 0.0
        if prev_hp is not None and prev_hp.shape == hp_gray.shape:
            hp_diff = float(np.mean(np.abs(hp_gray.astype(np.float32) - prev_hp.astype(np.float32)))) / 255.0
        prev_hp = hp_gray

        wpn_crop = crop_norm(frame, rois["ammo_and_weapon"])
        wpn_bright = float(np.mean(cv2.cvtColor(wpn_crop, cv2.COLOR_BGR2GRAY) > 190))

        # Red screen-border damage vignette (require R > G + 55 AND R > B + 45 so Astra/Omen purple UI doesn't false-trigger)
        h_f, w_f = frame.shape[:2]
        top_strip = frame[0 : max(4, int(0.04 * h_f)), :, :]
        r_ch = top_strip[:, :, 2].astype(np.int16)
        g_ch = top_strip[:, :, 1].astype(np.int16)
        b_ch = top_strip[:, :, 0].astype(np.int16)
        red_vignette = float(np.mean(((r_ch - g_ch) > 55) & ((r_ch - b_ch) > 45)))

        buy_grid = detect_buy_menu_grid(frame)

        # Optional lightweight OCR every 4 seconds on top clock + banner if banner/top is active
        clock_sec: Optional[int] = None
        banner_text = ""
        score_text = ""
        if ocr_engine is not None and (sec_idx % 4 == 0 or banner_bright > 0.035 or scene_diff > 0.18):
            try:
                up_top = cv2.resize(top_crop, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC)
                ocr_res, _ = ocr_engine(up_top)
                if ocr_res:
                    toks = [ str(item[1]).strip() for item in ocr_res if float(item[2]) >= 0.45 ]
                    joined_top = " ".join(toks)
                    clock_sec = parse_clock_str(joined_top)
                    nums = re.findall(r"\b\d{1,2}\b", re.sub(r"[01]\s*[:\.]\s*[0-5]\d", " ", joined_top))
                    if len(nums) >= 2:
                        a_sc, b_sc = int(nums[0]), int(nums[-1])
                        if a_sc <= 15 and b_sc <= 15:
                            score_text = f"{a_sc}-{b_sc}"
            except Exception:
                pass

            if banner_bright > 0.025 and banner_edges > 0.02:
                try:
                    ocr_b, _ = ocr_engine(banner_crop)
                    if ocr_b:
                        banner_text = " ".join(str(x[1]).upper() for x in ocr_b if float(x[2]) >= 0.5)
                except Exception:
                    pass

        in_game = (0.012 <= mm_edges <= 0.30) and (top_bright >= 0.005 or buy_grid > 0.25)

        records.append(
            {
                "sec": sec_idx,
                "t_sec": t_sec,
                "in_game": in_game,
                "scene_diff": round(scene_diff, 4),
                "mm_edges": round(mm_edges, 4),
                "top_bright": round(top_bright, 4),
                "banner_bright": round(banner_bright, 4),
                "banner_edges": round(banner_edges, 4),
                "banner_text": banner_text,
                "buy_grid": round(buy_grid, 3),
                "kf_diff": round(kf_diff, 4),
                "kf_red_gold": round(kf_red_gold, 4),
                "hp_bright": round(hp_bright, 4),
                "hp_diff": round(hp_diff, 4),
                "wpn_bright": round(wpn_bright, 4),
                "red_vignette": round(red_vignette, 4),
                "audio_rms": round(float(audio_rms[min(sec_idx, len(audio_rms) - 1)]), 4),
                "clock_sec": clock_sec,
                "score_text": score_text,
            }
        )

        # Advance ~1 second using grab() to avoid decoding every intermediate frame
        for _ in range(step_frames - 1):
            if not cap.grab():
                break
        frame_idx += step_frames
        sec_idx += 1

    cap.release()
    return records, ocr_engine


def detect_round_boundaries(records: List[Dict[str, Any]], duration_sec: float) -> List[Dict[str, Any]]:
    """
    Detect exact playable Valorant rounds using:
      1. Primary OCR Barrier-Drop Clock Invariant: whenever the round timer enters [90..100]s
         (1:30..1:40 right after barriers drop), BarrierDropSec = t_sec - (100 - clk)? Wait:
         as round clock counts DOWN from 100 at barrier drop, at time t_sec when clock reads clk,
         BarrierDropSec = t_sec - (100 - clk)! Buy phase started 45s earlier on halftime/pistol
         (if buy clock > 30 was observed) or 30s earlier on standard rounds.
      2. Fallback heuristic peak-picker (buy-menu onset + scene cuts + banners) when OCR is absent.
    """
    n = len(records)
    if n < 30:
        return [
            {
                "round_number": 1,
                "start_sec": 0.0,
                "end_sec": round(duration_sec, 2),
                "buy_phase_sec": min(5.0, duration_sec * 0.1),
                "barrier_drop_sec": min(15.0, duration_sec * 0.25),
                "score_display": "",
                "side": "Unknown",
            }
        ]

    # 1. Try OCR Barrier-Drop Invariant first
    barrier_estimates: List[float] = []
    for r in records:
        clk = r.get("clock_sec")
        if clk is not None and 88 <= clk <= 100 and r.get("in_game", True):
            b_drop = float(r["t_sec"]) - float(100 - clk)
            if 0.0 <= b_drop <= duration_sec:
                barrier_estimates.append(b_drop)

    # Cluster barrier-drop estimates within 25s windows
    barrier_clusters: List[List[float]] = []
    for est in sorted(barrier_estimates):
        if not barrier_clusters or abs(est - float(np.median(barrier_clusters[-1]))) > 35.0:
            barrier_clusters.append([est])
        else:
            barrier_clusters[-1].append(est)

    # Require at least 2 consistent clock readings per barrier cluster when multiple rounds exist
    valid_barriers = [float(np.median(cl)) for cl in barrier_clusters if len(cl) >= 2]

    if len(valid_barriers) >= 3:
        # Derive exact round start & end from verified barrier drops
        round_spans: List[Tuple[int, int, int]] = []  # (start_idx, barrier_idx, end_idx)
        for k, b_sec in enumerate(valid_barriers):
            b_idx = max(0, min(n - 1, int(round(b_sec))))
            # Check if 45s pistol/halftime buy clock (>31s) appeared in the 48s prior to b_idx
            prev_limit = valid_barriers[k - 1] + 15.0 if k > 0 else 0.0
            lookback_lo = max(int(round(prev_limit)), max(0, b_idx - 48))
            has_long_buy = any(
                (records[j].get("clock_sec") or 0) >= 31 and (records[j].get("clock_sec") or 0) <= 46
                for j in range(lookback_lo, b_idx)
            )
            buy_len = 45 if has_long_buy else 30
            s_idx = max(0, b_idx - buy_len)
            round_spans.append((s_idx, b_idx, n - 1))

        # Set each round's end_idx to the next round's start_idx (or end of round before trailing incomplete buy phase)
        finalized: List[Tuple[int, int, int]] = []
        for k, (s_idx, b_idx, _) in enumerate(round_spans):
            if k + 1 < len(round_spans):
                e_idx = max(b_idx + 10, round_spans[k + 1][0] - 1)
            else:
                # Trim any trailing next-round buy phase that started near end of VOD without reaching barrier drop
                e_idx = n - 1
                for tail_i in range(b_idx + 25, n):
                    tc = records[tail_i].get("clock_sec")
                    prev_c = next(
                        (records[p].get("clock_sec") for p in range(tail_i - 1, max(b_idx, tail_i - 8), -1) if records[p].get("clock_sec") is not None),
                        None,
                    )
                    if tc is not None and 25 <= tc <= 30 and prev_c is not None and prev_c <= 8:
                        e_idx = tail_i - 1
                        break
            finalized.append((s_idx, b_idx, e_idx))

        rounds_ocr: List[Dict[str, Any]] = []
        for s_idx, b_idx, e_idx in finalized:
            span_recs = records[s_idx : e_idx + 1]
            buy_window = records[s_idx : min(b_idx + 1, e_idx + 1)]
            # Pick best buy-phase frame: prefer open shop ('B') if player opened it, else ~8s before barrier drop
            best_buy = records[max(s_idx, b_idx - 10)]["t_sec"]
            best_buy_grid = -1.0
            for br in buy_window:
                if br["buy_grid"] > best_buy_grid and br["buy_grid"] >= 0.25:
                    best_buy_grid = br["buy_grid"]
                    best_buy = br["t_sec"]

            # Detect Attack vs Defense from OCR banner text ("ATTACKERS" vs "DEFENDERS")
            banner_blob = " ".join(r["banner_text"] for r in buy_window if r["banner_text"])
            side = "Unknown"
            if "ATTACK" in banner_blob or "TACKERS" in banner_blob or "ACKERS" in banner_blob:
                side = "Attack"
            elif "DEFEND" in banner_blob or "FENDERS" in banner_blob:
                side = "Defense"

            scores_seen = [r["score_text"] for r in span_recs[:35] if r["score_text"]]
            score_disp = max(set(scores_seen), key=scores_seen.count) if scores_seen else ""

            rounds_ocr.append(
                {
                    "round_number": len(rounds_ocr) + 1,
                    "score_display": score_disp,
                    "side": side,
                    "start_sec": round(float(records[s_idx]["t_sec"]), 2),
                    "end_sec": round(float(records[e_idx]["t_sec"]), 2),
                    "buy_phase_sec": round(float(best_buy), 2),
                    "barrier_drop_sec": round(float(records[b_idx]["t_sec"]), 2),
                }
            )
        return rounds_ocr[:12]

    # 2. Fallback non-OCR heuristic boundary detector
    start_scores = np.zeros(n, dtype=np.float32)
    for i, r in enumerate(records):
        s = 0.0
        btxt = r["banner_text"]
        if any(kw in btxt for kw in ("BUY PHASE", "MATCH POINT", "FIRST TO", "SWITCHING SIDES")):
            # Only reward onset (first appearance after >=20s without buy banner)
            had_recent = any(
                any(kw in records[j]["banner_text"] for kw in ("BUY PHASE", "MATCH POINT"))
                for j in range(max(0, i - 25), i)
            )
            if not had_recent:
                s += 5.0
        if r["buy_grid"] > 0.30:
            prev_buy = max((records[j]["buy_grid"] for j in range(max(0, i - 18), i)), default=0.0)
            if prev_buy < 0.15:
                s += 3.2
        if r["scene_diff"] > 0.20 and r["in_game"]:
            s += 1.8
        start_scores[i] += s

    kernel = np.array([0.25, 0.5, 1.0, 0.5, 0.25], dtype=np.float32)
    smoothed = np.convolve(start_scores, kernel, mode="same")

    candidate_starts: List[int] = [0]
    min_round_gap = 45
    threshold = max(2.2, float(np.percentile(smoothed, 88)))
    for idx in np.argsort(smoothed)[::-1]:
        idx_i = int(idx)
        if idx_i < 35 or idx_i > n - 35:
            continue
        if smoothed[idx_i] < threshold:
            break
        if all(abs(idx_i - cs) >= min_round_gap for cs in candidate_starts):
            candidate_starts.append(idx_i)
    candidate_starts.sort()

    rounds: List[Dict[str, Any]] = []
    for idx, s_idx in enumerate(candidate_starts):
        e_idx = candidate_starts[idx + 1] - 1 if idx + 1 < len(candidate_starts) else n - 1
        if e_idx - s_idx < 28:
            continue
        span_recs = records[s_idx : e_idx + 1]
        buy_window = span_recs[: min(28, len(span_recs))]
        best_buy = buy_window[min(8, len(buy_window) - 1)]["t_sec"]
        for br in buy_window[2:]:
            if br["buy_grid"] >= 0.25:
                best_buy = br["t_sec"]
                break
        rounds.append(
            {
                "round_number": len(rounds) + 1,
                "score_display": "",
                "side": "Unknown",
                "start_sec": round(float(records[s_idx]["t_sec"]), 2),
                "end_sec": round(float(records[min(e_idx, n - 1)]["t_sec"]), 2),
                "buy_phase_sec": round(float(best_buy), 2),
            }
        )
    return rounds[:12]


def detect_events_for_round(
    rd: Dict[str, Any],
    records: List[Dict[str, Any]],
    max_events: int = 3,
) -> List[Dict[str, Any]]:
    """Find top 2-3 combat/gunfight/death/highlight timestamps inside [start_sec, end_sec]."""
    s_sec = int(round(rd["start_sec"]))
    e_sec = int(round(rd["end_sec"]))
    if rd.get("barrier_drop_sec") is not None:
        combat_start = min(e_sec - 4, int(round(float(rd["barrier_drop_sec"]))))
    else:
        combat_start = min(e_sec - 6, s_sec + min(24, max(5, (e_sec - s_sec) // 3)))
    # Exclude final 5s post-round countdown if round is long enough
    combat_end = max(combat_start + 2, e_sec - 5)
    span = [r for r in records if combat_start <= r["sec"] <= combat_end]
    if not span:
        mid = round(0.5 * (rd["start_sec"] + rd["end_sec"]), 2)
        return [{"timestamp_sec": mid, "event_type": "engagement"}]

    scored: List[Tuple[float, Dict[str, Any], str]] = []
    for i, r in enumerate(span):
        # Combat composite score: audio spike + killfeed delta + damage flash + HP drop
        prev_hp_b = span[i - 1]["hp_bright"] if i > 0 else r["hp_bright"]
        prev_wpn_b = span[i - 1]["wpn_bright"] if i > 0 else r["wpn_bright"]

        hp_drop = max(0.0, prev_hp_b - r["hp_bright"])
        wpn_vanish = max(0.0, prev_wpn_b - r["wpn_bright"])
        # Filter out full-border purple Astral Form (>0.28) if reading older cached scan
        rv = r["red_vignette"] if r["red_vignette"] <= 0.28 else 0.0

        c_score = (
            r["audio_rms"] * 2.2
            + r["kf_diff"] * 20.0
            + r["kf_red_gold"] * 26.0
            + rv * 14.0
            + r["hp_diff"] * 12.0
            + hp_drop * 20.0
            + wpn_vanish * 18.0
        )

        ev_type = "gunfight"
        if (hp_drop > 0.022 and wpn_vanish > 0.018) or rv > 0.08:
            ev_type = "death_or_damage"
        elif r["kf_red_gold"] > 0.012 or r["kf_diff"] > 0.040:
            ev_type = "killfeed_contact"
        elif r["sec"] - s_sec > 55:
            ev_type = "late_round_action"

        scored.append((c_score, r, ev_type))

    scored.sort(key=lambda x: x[0], reverse=True)
    chosen: List[Tuple[float, str]] = []
    min_event_gap = 8.0

    for sc, rec, etype in scored:
        ts = float(rec["t_sec"])
        if all(abs(ts - prev_ts) >= min_event_gap for prev_ts, _ in chosen):
            chosen.append((ts, etype))
        if len(chosen) >= max_events:
            break

    if not chosen:
        chosen.append((round(0.6 * rd["start_sec"] + 0.4 * rd["end_sec"], 2), "gunfight"))

    chosen.sort(key=lambda x: x[0])
    rnum = rd["round_number"]
    events_out: List[Dict[str, Any]] = []
    for k, (ts, etype) in enumerate(chosen, start=1):
        ev_id = f"R{rnum:02d}_E{k:02d}"
        events_out.append(
            {
                "event_id": ev_id,
                "timestamp_sec": round(ts, 2),
                "event_type": etype,
            }
        )
    return events_out


def main() -> None:
    ap = argparse.ArgumentParser(description="Segment Valorant VOD into rounds and combat events.")
    ap.add_argument("--video", required=True, help="Path to input VOD MP4.")
    ap.add_argument("--match-id", required=True, help="Match identifier (e.g. leoplayz_test).")
    ap.add_argument("--source-url", default="", help="Original source URL for provenance.")
    ap.add_argument(
        "--roi-config",
        default="",
        help="Path to calibrated HUD ROI JSON (defaults to work/<match_id>/hud_roi_calibrated.json or tools/hud_roi_default.json).",
    )
    ap.add_argument("--max-events-per-round", type=int, default=3, help="Max combat events extracted per round.")
    ap.add_argument("--reuse-scan", action="store_true", help="Reuse cached scan_1hz_debug.json if present.")
    ap.add_argument("--output", default="", help="Output match_timeline.json path.")
    args = ap.parse_args()

    ensure_ffmpeg_on_path()
    video_path = Path(args.video)
    ok, vmeta, msg = probe_video(video_path, min_dur=10.0)
    if not ok:
        raise RuntimeError(f"Cannot segment invalid video: {msg}")

    work_dir = ROOT / "work" / args.match_id
    work_dir.mkdir(parents=True, exist_ok=True)

    roi_path = Path(args.roi_config) if args.roi_config else (work_dir / "hud_roi_calibrated.json")
    if not roi_path.is_file():
        roi_path = ROOT / "tools" / "hud_roi_default.json"
    roi_cfg = json.loads(roi_path.read_text(encoding="utf-8"))
    rois = roi_cfg["rois"]

    cached_scan = work_dir / "scan_1hz_debug.json"
    if args.reuse_scan and cached_scan.is_file():
        records = json.loads(cached_scan.read_text(encoding="utf-8"))
        print(f"[SEGMENT] Loaded cached {len(records)} 1-Hz samples from {cached_scan.name}.")
    else:
        print(
            f"[SEGMENT] Scanning {video_path.name} ({vmeta['duration_sec']:.1f}s, {vmeta['width']}x{vmeta['height']} @ {vmeta['fps']}fps) using {roi_path.name}..."
        )
        records, ocr_engine = scan_vod_1hz(
            video_path=video_path,
            rois=rois,
            duration_sec=vmeta["duration_sec"],
            fps=vmeta["fps"],
        )
        print(f"[SEGMENT] Scanned {len(records)} 1-Hz samples (RapidOCR={'enabled' if ocr_engine else 'fallback'}).")

    rounds = detect_round_boundaries(records, vmeta["duration_sec"])

    # Populate deterministic evidence relative paths for extract_evidence.py
    for rd in rounds:
        rnum = rd["round_number"]
        r_rel = f"work/{args.match_id}/rounds/round_{rnum:02d}"
        raw_events = detect_events_for_round(rd, records, max_events=args.max_events_per_round)
        ev_list: List[Dict[str, Any]] = []
        for ev in raw_events:
            eid = ev["event_id"].lower()
            ev_list.append(
                {
                    "event_id": ev["event_id"],
                    "timestamp_sec": ev["timestamp_sec"],
                    "event_type": ev["event_type"],
                    "filmstrip_jpg": f"{r_rel}/{eid}_filmstrip.jpg",
                    "keyframe_jpg": f"{r_rel}/{eid}_keyframe.jpg",
                    "clip_mp4": f"{r_rel}/{eid}_clip.mp4",
                    "slowmo_clip_mp4": f"{r_rel}/{eid}_slowmo.mp4",
                }
            )
        rd["evidence"] = {
            "buy_frame": f"{r_rel}/buy_phase.jpg",
            "minimap_strip": f"{r_rel}/minimap_strip.jpg",
            "events": ev_list,
        }
        print(
            f"  Round {rnum:02d}: {format_mmss(rd['start_sec'])} -> {format_mmss(rd['end_sec'])} "
            f"(buy @ {format_mmss(rd['buy_phase_sec'])}, {len(ev_list)} events)"
        )

    try:
        rel_video = str(video_path.resolve().relative_to(ROOT)).replace("\\", "/")
    except ValueError:
        rel_video = str(video_path.resolve()).replace("\\", "/")

    source_url = args.source_url
    if not source_url:
        meta_candidate = video_path.parent / "test_vod_meta.json"
        if meta_candidate.is_file():
            try:
                source_url = json.loads(meta_candidate.read_text(encoding="utf-8")).get("source_url", "")
            except Exception:
                pass

    timeline = {
        "match_id": args.match_id,
        "source_video": rel_video,
        "source_url": source_url,
        "resolution": [int(vmeta["width"]), int(vmeta["height"])],
        "fps": float(vmeta["fps"]),
        "duration_sec": float(vmeta["duration_sec"]),
        "rounds": rounds,
    }

    schema = json.loads((ROOT / "schemas" / "match_timeline_schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(timeline, schema)

    out_path = Path(args.output) if args.output else (work_dir / "match_timeline.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(timeline, indent=2, ensure_ascii=False), encoding="utf-8")
    (work_dir / "scan_1hz_debug.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"[OK] Wrote {len(rounds)} rounds -> {out_path}")


if __name__ == "__main__":
    main()
