#!/usr/bin/env python3
"""
Phase P2: Deterministic VOD Ingestion & Livestream Active-Match Slicer (`tools/ingest_vod.py`)

Supports:
1. YouTube VODs & Multi-Hour Livestreams (surgical `--start-sec` / `--duration-sec` via `yt-dlp --download-sections`)
2. Automated livestream probing (`--probe-stream` extracts candidate frames across a stream so an active Valorant match window can be verified without downloading a 3-hour VOD)
3. Google Drive links (`drive.google.com/...`) via `gdown`
4. Local MP4/MKV/MOV video files
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import cv2
import numpy as np

from _media_utils import (
    FFMPEG_DIR,
    ROOT,
    ensure_ffmpeg_on_path,
    format_mmss,
    get_bin,
    get_yt_dlp_cmd,
    probe_video,
)


def run_yt_dlp(args: List[str], timeout: int = 300) -> subprocess.CompletedProcess:
    ensure_ffmpeg_on_path()
    base = get_yt_dlp_cmd()
    ff_args = ["--ffmpeg-location", str(FFMPEG_DIR)] if FFMPEG_DIR else []
    cmd = base + ["--no-warnings"] + ff_args + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def get_youtube_metadata(url: str, flat: bool = False) -> List[Dict[str, Any]]:
    args = ["--skip-download"]
    if flat:
        args += ["--flat-playlist", "--playlist-end", "12", "--dump-json", url]
    else:
        args += ["--no-playlist", "--dump-single-json", url]
    res = run_yt_dlp(args, timeout=90)
    if res.returncode != 0:
        raise RuntimeError(f"yt-dlp metadata failed for {url}: {(res.stderr or '')[-300:]}")
    items: List[Dict[str, Any]] = []
    for ln in res.stdout.splitlines():
        s = ln.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                items.append(json.loads(s))
            except Exception:
                continue
    return items


def score_valorant_gameplay_frame(img_bgr: np.ndarray) -> Dict[str, Any]:
    """
    Lightweight deterministic heuristic scoring whether a frame looks like active
    Valorant 1st-person match gameplay vs lobby/agent-select/BRB screen.
    """
    h, w = img_bgr.shape[:2]
    hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # 1. Minimap region (top-left) usually has medium contrast + distinct map geometry + HUD ring
    mm = gray[int(0.02 * h) : int(0.32 * h), int(0.01 * w) : int(0.20 * w)]
    mm_edges = cv2.Canny(mm, 50, 150)
    mm_edge_density = float(np.mean(mm_edges > 0))

    # 2. Top-center timer / score box
    top_hud = gray[int(0.008 * h) : int(0.08 * h), int(0.42 * w) : int(0.58 * w)]
    top_bright_ratio = float(np.mean(top_hud > 180))

    # 3. Bottom HUD (HP digits / ability icons / ammo)
    bot_hud = gray[int(0.88 * h) : int(0.98 * h), int(0.28 * w) : int(0.88 * w)]
    bot_bright_ratio = float(np.mean(bot_hud > 185))

    # 4. 3D world variance across center view (not a flat static banner or pure black screen)
    center = gray[int(0.20 * h) : int(0.80 * h), int(0.20 * w) : int(0.80 * w)]
    center_std = float(np.std(center))

    # 5. Penalize lobby blue/teal menu background uniformity
    sat_mean = float(np.mean(hsv[:, :, 1]))

    score = 0.0
    if 0.02 <= mm_edge_density <= 0.25:
        score += 2.5
    if 0.01 <= top_bright_ratio <= 0.35:
        score += 2.5
    if 0.01 <= bot_bright_ratio <= 0.30:
        score += 2.5
    if center_std >= 28.0:
        score += 2.5

    return {
        "gameplay_score": round(score, 2),
        "mm_edge_density": round(mm_edge_density, 4),
        "top_bright_ratio": round(top_bright_ratio, 4),
        "bot_bright_ratio": round(bot_bright_ratio, 4),
        "center_std": round(center_std, 2),
        "sat_mean": round(sat_mean, 2),
    }


def extract_probe_frame(url: str, timestamp_sec: float, out_jpg: Path) -> bool:
    """Download a tiny 2-second HLS section at timestamp_sec and extract 1 JPEG frame."""
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = get_bin("ffmpeg")
    with tempfile.TemporaryDirectory(prefix="vod_probe_") as tmpdir:
        tmp = Path(tmpdir)
        raw_tpl = str(tmp / "probe.%(ext)s")
        # Prefer m3u8 HLS format so yt-dlp's native HLS fragment downloader fetches 1 segment in <2s
        fmt = "best[protocol*=m3u8][height<=720]/bestvideo[protocol*=m3u8][height<=720]/best[height<=480]/best"
        args = [
            "--no-playlist",
            "--concurrent-fragments",
            "4",
            "--sleep-interval",
            "1",
            "--max-sleep-interval",
            "2",
            "-f",
            fmt,
            "--download-sections",
            f"*{timestamp_sec:.1f}-{timestamp_sec + 4.0:.1f}",
            "-o",
            raw_tpl,
            url,
        ]
        res = run_yt_dlp(args, timeout=90)
        vids = [p for p in tmp.glob("probe.*") if p.stat().st_size > 5_000]
        if res.returncode != 0 or not vids:
            return False
        cmd = [
            ffmpeg_bin,
            "-y",
            "-i",
            str(vids[0]),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(out_jpg),
        ]
        fres = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return fres.returncode == 0 and out_jpg.is_file() and out_jpg.stat().st_size > 5_000


def probe_stream_for_active_match(
    url: str,
    probe_dir: Path,
    fractions: Tuple[float, ...] = (0.18, 0.32, 0.46, 0.60, 0.74),
) -> Dict[str, Any]:
    """
    Probe a livestream VOD at several timestamps, save JPEG frames for agent visual
    verification, and compute heuristic gameplay scores.
    """
    probe_dir.mkdir(parents=True, exist_ok=True)
    items = get_youtube_metadata(url, flat=False)
    if not items:
        raise RuntimeError(f"No metadata returned for {url}")
    info = items[0]
    duration = float(info.get("duration") or 0.0)
    title = info.get("title") or ""
    vid_id = info.get("id") or "stream"

    if duration < 360.0:
        raise RuntimeError(f"Video {url} is only {duration:.1f}s (< 6 min).")

    probes: List[Dict[str, Any]] = []
    for idx, frac in enumerate(fractions, start=1):
        ts = round(max(60.0, min(duration - 960.0, duration * frac)), 1)
        if any(abs(ts - p["timestamp_sec"]) < 90.0 for p in probes):
            continue
        jpg_name = f"probe_{vid_id}_{idx:02d}_{int(frac*100)}pct_{int(ts)}s.jpg"
        jpg_path = probe_dir / jpg_name
        print(f"[PROBE] {vid_id} @ {format_mmss(ts)} ({ts:.0f}s / {duration:.0f}s) -> {jpg_name}")
        ok = extract_probe_frame(url, ts, jpg_path)
        if not ok:
            continue
        img = cv2.imread(str(jpg_path))
        if img is None:
            continue
        metrics = score_valorant_gameplay_frame(img)
        probes.append(
            {
                "timestamp_sec": ts,
                "timestamp_hms": format_mmss(ts),
                "fraction": frac,
                "frame_path": str(jpg_path.resolve().relative_to(ROOT)).replace("\\", "/"),
                **metrics,
            }
        )

    probes.sort(key=lambda x: x["gameplay_score"], reverse=True)
    best = probes[0] if probes else None
    recommended_start = None
    if best:
        # Back up ~45s from verified mid-round timestamp while keeping inside bounds
        recommended_start = max(30.0, min(duration - 900.0, best["timestamp_sec"] - 45.0))

    summary = {
        "video_id": vid_id,
        "url": url,
        "title": title,
        "uploader": info.get("uploader") or info.get("channel") or "",
        "duration_sec": duration,
        "fps": info.get("fps"),
        "width": info.get("width"),
        "height": info.get("height"),
        "recommended_start_sec": recommended_start,
        "recommended_duration_sec": min(900.0, max(360.0, duration - (recommended_start or 0.0))),
        "probes": probes,
    }
    (probe_dir / f"probe_summary_{vid_id}.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary


def list_candidate_valorant_streams(channel_url: str, fallback_json: Optional[Path] = None) -> List[Dict[str, Any]]:
    candidates: List[Dict[str, Any]] = []
    seen_urls: set = set()

    try:
        items = get_youtube_metadata(channel_url, flat=True)
        for it in items:
            vid = it.get("id")
            title = str(it.get("title") or "")
            dur = float(it.get("duration") or 0.0)
            if not vid:
                continue
            u = f"https://www.youtube.com/watch?v={vid}"
            is_val = "valorant" in title.lower() or "valo" in title.lower()
            if u not in seen_urls and (dur == 0.0 or dur >= 600.0):
                seen_urls.add(u)
                candidates.append(
                    {
                        "url": u,
                        "title": title,
                        "duration": dur,
                        "valorant_title_match": is_val,
                        "source": "channel_live_tab",
                    }
                )
    except Exception as exc:
        print(f"[WARN] Could not list channel streams from {channel_url}: {exc}")

    # Sort Valorant title matches first, preferring clean desktop stream if multiple exist
    candidates.sort(key=lambda c: (0 if c["valorant_title_match"] else 1))

    if fallback_json and fallback_json.is_file():
        fb = json.loads(fallback_json.read_text(encoding="utf-8"))
        for item in fb.get("verified_fallback_streams", []):
            u = item["url"]
            if u not in seen_urls:
                seen_urls.add(u)
                candidates.append(
                    {
                        "url": u,
                        "title": item.get("title", ""),
                        "duration": 0.0,
                        "valorant_title_match": True,
                        "notes": item.get("notes", ""),
                        "source": "verified_fallback",
                    }
                )
    return candidates


def parse_clip_window(window_str: str) -> Tuple[float, float]:
    """
    Parse 'MM:SS-MM:SS' or 'HH:MM:SS-HH:MM:SS' into (start_sec, duration_sec).
    """
    m = re.match(
        r"^\s*((?:\d{1,2}:)?\d{1,2}:\d{2}(?:\.\d+)?)\s*-\s*((?:\d{1,2}:)?\d{1,2}:\d{2}(?:\.\d+)?)\s*$",
        window_str,
    )
    if not m:
        raise ValueError(f"Invalid --clip-window '{window_str}'. Expected MM:SS-MM:SS or HH:MM:SS-HH:MM:SS.")

    def to_sec(tok: str) -> float:
        parts = tok.split(":")
        if len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
        return int(parts[0]) * 60 + float(parts[1])

    s = to_sec(m.group(1))
    e = to_sec(m.group(2))
    if e <= s:
        raise ValueError(f"--clip-window end ({e}s) must be greater than start ({s}s).")
    return s, round(e - s, 2)


def download_youtube_vod(
    url: str,
    output_mp4: Path,
    start_sec: Optional[float] = None,
    duration_sec: Optional[float] = None,
    max_height: int = 720,
    max_duration_sec: float = 1500.0,
) -> Dict[str, Any]:
    """Download full YouTube VOD or surgical [start_sec, start_sec + duration_sec] slice."""
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    items = get_youtube_metadata(url, flat=False)
    info = items[0] if items else {}
    total_dur = float(info.get("duration") or 0.0)

    # Enforce safety cap (default 25 min = 1500s) so multi-hour livestreams never hang a worker
    if duration_sec is not None and max_duration_sec > 0 and duration_sec > max_duration_sec:
        print(f"[GUARDRAIL] Clamping requested slice duration {duration_sec:.0f}s -> {max_duration_sec:.0f}s cap.")
        duration_sec = max_duration_sec
    elif total_dur > max(1800.0, max_duration_sec) and duration_sec is None:
        start_sec = start_sec if start_sec is not None else min(600.0, total_dur * 0.25)
        duration_sec = min(900.0, max_duration_sec)
        print(
            f"[GUARDRAIL] Source is {total_dur/60:.1f} min livestream; clamping to {duration_sec/60:.1f}-min slice starting at {start_sec:.0f}s."
        )

    is_section_slice = start_sec is not None and duration_sec is not None
    if is_section_slice:
        fmt = (
            f"bestvideo[protocol*=m3u8][height<={max_height}]+bestaudio[protocol*=m3u8]/"
            f"best[protocol*=m3u8][height<={max_height}]/"
            f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/"
            f"best[height<={max_height}]/best"
        )
    else:
        fmt = (
            f"bestvideo[height<={max_height}][ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo[height<={max_height}]+bestaudio/"
            f"best[height<={max_height}][ext=mp4]/best[height<={max_height}]/best"
        )

    with tempfile.TemporaryDirectory(prefix="ingest_yt_") as tmpdir:
        tmp = Path(tmpdir)
        raw_tpl = str(tmp / "vod_raw.%(ext)s")
        args = [
            "--no-playlist",
            "--concurrent-fragments",
            "8",
            "--sleep-interval",
            "1",
            "--max-sleep-interval",
            "3",
            "-f",
            fmt,
            "--merge-output-format",
            "mp4",
            "-o",
            raw_tpl,
        ]
        end_sec: Optional[float] = None
        if start_sec is not None and duration_sec is not None:
            end_sec = min(total_dur, start_sec + duration_sec) if total_dur > 0 else (start_sec + duration_sec)
            args += ["--download-sections", f"*{start_sec:.1f}-{end_sec:.1f}"]
            print(f"[DOWNLOAD] {url} slice {format_mmss(start_sec)} -> {format_mmss(end_sec)} ({end_sec - start_sec:.0f}s)")
        else:
            print(f"[DOWNLOAD] {url} (full video, {total_dur:.0f}s)")

        args.append(url)
        res = run_yt_dlp(args, timeout=900)
        candidates = [
            p for p in tmp.glob("vod_raw.*")
            if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"} and p.stat().st_size > 100_000
        ]
        if res.returncode != 0 or not candidates:
            raise RuntimeError(f"yt-dlp download failed: {(res.stderr or res.stdout)[-400:]}")

        raw_file = candidates[0]
        ok_raw, rmeta, _ = probe_video(raw_file, min_dur=5.0)
        ffmpeg_bin = get_bin("ffmpeg")

        # Normalize container to H.264/AAC MP4 +faststart if codec isn't h264 or container isn't mp4
        if ok_raw and rmeta.get("codec_name") == "h264" and raw_file.suffix.lower() == ".mp4":
            cmd = [
                ffmpeg_bin,
                "-y",
                "-i",
                str(raw_file),
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-movflags",
                "+faststart",
                str(output_mp4),
            ]
        else:
            cmd = [
                ffmpeg_bin,
                "-y",
                "-i",
                str(raw_file),
                "-vf",
                "pad=ceil(iw/2)*2:ceil(ih/2)*2",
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
                str(output_mp4),
            ]
        fres = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        if fres.returncode != 0:
            raise RuntimeError(f"ffmpeg remux/encode failed: {fres.stderr[-400:]}")

    ok, vmeta, msg = probe_video(output_mp4, min_dur=10.0)
    if not ok:
        raise RuntimeError(f"Ingested VOD failed ffprobe check: {msg}")

    return {
        "source_type": "youtube",
        "source_url": url,
        "video_id": info.get("id"),
        "title": info.get("title") or output_mp4.stem,
        "uploader": info.get("uploader") or info.get("channel") or "",
        "stream_total_duration_sec": total_dur,
        "slice_start_sec": round(start_sec or 0.0, 2),
        "slice_end_sec": round(end_sec or vmeta["duration_sec"], 2),
        "ingested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        **vmeta,
    }


def download_gdrive_vod(url: str, output_mp4: Path) -> Dict[str, Any]:
    import gdown

    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="ingest_gdrive_") as tmpdir:
        raw_out = Path(tmpdir) / "gdrive_download.mp4"
        out_path = gdown.download(url=url, output=str(raw_out), quiet=False, fuzzy=True)
        if not out_path or not Path(out_path).is_file():
            raise RuntimeError(f"gdown failed to download Google Drive URL: {url}")
        shutil.move(str(out_path), str(output_mp4))

    ok, vmeta, msg = probe_video(output_mp4, min_dur=10.0)
    if not ok:
        raise RuntimeError(f"Google Drive VOD invalid: {msg}")
    return {
        "source_type": "google_drive",
        "source_url": url,
        "title": output_mp4.stem,
        "slice_start_sec": 0.0,
        "slice_end_sec": vmeta["duration_sec"],
        "ingested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        **vmeta,
    }


def ingest_local_vod(src_path: Path, output_mp4: Path) -> Dict[str, Any]:
    if not src_path.is_file():
        raise FileNotFoundError(f"Local VOD not found: {src_path}")
    ok, vmeta, msg = probe_video(src_path, min_dur=5.0)
    if not ok:
        raise RuntimeError(f"Local VOD invalid: {msg}")
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    if src_path.resolve() != output_mp4.resolve():
        shutil.copy2(src_path, output_mp4)
    return {
        "source_type": "local_file",
        "source_url": str(src_path.resolve()),
        "title": src_path.stem,
        "slice_start_sec": 0.0,
        "slice_end_sec": vmeta["duration_sec"],
        "ingested_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        **vmeta,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Ingest YouTube / Livestream slice / Google Drive / Local Valorant VOD.")
    ap.add_argument("--url", help="YouTube video URL, channel streams URL, Google Drive URL, or local file path.")
    ap.add_argument("--list-streams", action="store_true", help="List candidate Valorant streams from channel/fallbacks.")
    ap.add_argument("--fallback-json", help="Optional JSON file with verified_fallback_streams.")
    ap.add_argument("--probe-stream", action="store_true", help="Probe timestamps across a stream and save JPEG frames.")
    ap.add_argument("--probe-dir", default=str(ROOT / "test_data" / "probes"), help="Output directory for probe JPEGs.")
    ap.add_argument("--start-sec", type=float, default=None, help="Start timestamp in seconds for surgical slice.")
    ap.add_argument("--duration-sec", type=float, default=None, help="Slice duration in seconds (e.g. 840 for 14 min).")
    ap.add_argument("--clip-window", default=None, help="Optional MM:SS-MM:SS or HH:MM:SS-HH:MM:SS slice window.")
    ap.add_argument("--max-duration-sec", type=float, default=1500.0, help="Hard max duration cap in seconds (default 1500 = 25m).")
    ap.add_argument("--max-height", type=int, default=720, help="Max video height for YouTube downloads (default 720).")
    ap.add_argument("--output", help="Destination MP4 path.")
    ap.add_argument("--meta-out", help="Optional JSON path to save source & ffprobe metadata.")
    args = ap.parse_args()

    ensure_ffmpeg_on_path()

    if args.list_streams:
        fb = Path(args.fallback_json) if args.fallback_json else None
        ch = args.url or "https://www.youtube.com/@leoplayz2817/streams"
        cands = list_candidate_valorant_streams(ch, fb)
        print(json.dumps({"candidates": cands}, indent=2, ensure_ascii=False))
        return

    if not args.url:
        ap.error("--url is required.")

    if args.probe_stream:
        summary = probe_stream_for_active_match(args.url, Path(args.probe_dir))
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return

    if not args.output:
        ap.error("--output is required when downloading/ingesting a VOD.")

    out_mp4 = Path(args.output)
    src = args.url.strip()

    start_sec = args.start_sec
    duration_sec = args.duration_sec
    if args.clip_window:
        start_sec, duration_sec = parse_clip_window(args.clip_window)

    if Path(src).is_file():
        meta = ingest_local_vod(Path(src), out_mp4)
    elif "drive.google.com" in src:
        meta = download_gdrive_vod(src, out_mp4)
    elif "youtube.com" in src or "youtu.be" in src:
        meta = download_youtube_vod(
            url=src,
            output_mp4=out_mp4,
            start_sec=start_sec,
            duration_sec=duration_sec,
            max_height=args.max_height,
            max_duration_sec=args.max_duration_sec,
        )
    else:
        raise ValueError(f"Unrecognized URL or missing local file: {src}")

    meta_path = Path(args.meta_out) if args.meta_out else out_mp4.with_suffix(".meta.json")
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Ingested VOD -> {out_mp4} ({meta['duration_sec']:.1f}s, {meta['width']}x{meta['height']} @ {meta['fps']}fps)")


if __name__ == "__main__":
    main()
