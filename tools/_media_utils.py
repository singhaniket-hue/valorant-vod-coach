#!/usr/bin/env python3
"""
Shared cross-platform media & subprocess utilities for Valorant AI VOD Coach.
Ensures Windows .exe resolution for ffmpeg/ffprobe/yt-dlp even when shimmed via .cmd.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent


def ensure_ffmpeg_on_path() -> Optional[Path]:
    """
    Ensure real ffmpeg/ffprobe executables are discoverable by subprocess.run
    (especially on Windows where npm/cmd shims are not resolved by CreateProcess).
    Returns the directory containing ffmpeg(.exe) if found.
    """
    exe_name = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"

    # 1. Check existing PATH entries for actual binary first
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        if not entry:
            continue
        candidate = Path(entry) / exe_name
        if candidate.is_file():
            return candidate.parent

    # 2. If shutil.which finds a .cmd/.bat wrapper on Windows, parse or check standard locations
    which_ff = shutil.which("ffmpeg")
    candidate_dirs: List[Path] = []
    if which_ff:
        wpath = Path(which_ff)
        if wpath.suffix.lower() in {".cmd", ".bat"} and wpath.is_file():
            try:
                txt = wpath.read_text(encoding="utf-8", errors="ignore")
                for m in re.findall(r'"([^"]+ffmpeg\.exe)"', txt, flags=re.IGNORECASE):
                    mp = Path(m)
                    if mp.is_file():
                        candidate_dirs.append(mp.parent)
            except Exception:
                pass
        elif wpath.is_file():
            candidate_dirs.append(wpath.parent)

    if os.name == "nt":
        local_app = os.environ.get("LOCALAPPDATA", "")
        user_prof = os.environ.get("USERPROFILE", "")
        for extra in [
            Path(local_app) / "Programs" / "ffmpeg" / "bin",
            Path(user_prof) / "AppData" / "Local" / "Programs" / "ffmpeg" / "bin",
            Path("C:/ffmpeg/bin"),
            ROOT / ".venv" / "Scripts",
        ]:
            if (extra / "ffmpeg.exe").is_file():
                candidate_dirs.append(extra)

    for d in candidate_dirs:
        if d.is_dir():
            os.environ["PATH"] = str(d) + os.pathsep + os.environ.get("PATH", "")
            return d

    return None


FFMPEG_DIR = ensure_ffmpeg_on_path()


def get_bin(name: str) -> str:
    """Resolve binary path suitable for subprocess.run list invocation."""
    ensure_ffmpeg_on_path()
    if os.name == "nt":
        # Prefer .exe over .cmd
        for entry in os.environ.get("PATH", "").split(os.pathsep):
            if not entry:
                continue
            exe = Path(entry) / f"{name}.exe"
            if exe.is_file():
                return str(exe)
    resolved = shutil.which(name)
    return resolved if resolved else name


def get_yt_dlp_cmd() -> List[str]:
    """Return base command list to invoke yt-dlp inside the active Python environment."""
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    cmd = [str(venv_py), "-m", "yt_dlp"] if venv_py.is_file() else [sys.executable, "-m", "yt_dlp"]
    node_bin = shutil.which("node")
    if not node_bin and os.name == "nt":
        pf_node = Path("C:/Program Files/nodejs/node.exe")
        if pf_node.is_file():
            node_bin = str(pf_node)
    if node_bin:
        cmd += ["--js-runtimes", f"node:{node_bin}"]
    return cmd


def probe_video(path: Path, min_dur: float = 1.0) -> Tuple[bool, Dict[str, Any], str]:
    """
    Run ffprobe on a media file and return (ok, metadata_dict, message).
    metadata_dict contains width, height, fps, codec_name, audio_codec, duration_sec, size_bytes.
    """
    path = Path(path)
    if not path.is_file():
        return False, {}, f"File does not exist: {path}"
    size_bytes = path.stat().st_size
    if size_bytes < 10_000:
        return False, {}, f"File too small ({size_bytes} bytes): {path}"

    ffprobe_bin = get_bin("ffprobe")
    try:
        res = subprocess.run(
            [
                ffprobe_bin,
                "-v",
                "error",
                "-show_entries",
                "stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate:format=duration,size",
                "-of",
                "json",
                str(path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if res.returncode != 0:
            return False, {}, f"ffprobe error: {res.stderr.strip()}"
        raw = json.loads(res.stdout)
    except Exception as exc:
        return False, {}, f"ffprobe exception: {exc}"

    streams = raw.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream:
        return False, {}, f"No video stream in {path}"

    dur = float(raw.get("format", {}).get("duration", 0) or 0.0)
    if dur < min_dur:
        return False, {}, f"Duration {dur:.2f}s < min_dur {min_dur:.2f}s for {path}"

    fps_str = v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "30/1"
    fps = 30.0
    if "/" in fps_str:
        num, den = fps_str.split("/", 1)
        try:
            if float(den) > 0:
                fps = float(num) / float(den)
        except ValueError:
            fps = 30.0
    else:
        try:
            fps = float(fps_str)
        except ValueError:
            fps = 30.0
    if fps <= 0 or fps > 240:
        fps = 30.0

    meta = {
        "width": int(v_stream.get("width", 0) or 0),
        "height": int(v_stream.get("height", 0) or 0),
        "fps": round(fps, 3),
        "codec_name": v_stream.get("codec_name", ""),
        "audio_codec": a_stream.get("codec_name", "") if a_stream else None,
        "duration_sec": round(dur, 3),
        "size_bytes": size_bytes,
    }
    return True, meta, f"ok ({dur:.1f}s, {meta['width']}x{meta['height']} @ {meta['fps']:.1f}fps)"


def format_mmss(seconds: float) -> str:
    seconds = max(0.0, float(seconds))
    total = int(round(seconds))
    hrs = total // 3600
    mins = (total % 3600) // 60
    secs = total % 60
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"
