#!/usr/bin/env python3
"""
Phase P1: Surgical Coach Clip Harvester (`tools/harvest_coach_clips.py`)
Reads `knowledge/coach_video_seeds.json`, mines WebVTT subtitles & YouTube chapters
to find the highest-signal 35-75s teaching/drill segment per seed, downloads only
that window via `yt-dlp --download-sections`, normalizes to browser-compatible
H.264/AAC (+faststart) MP4, verifies via `ffprobe`, and writes
`coach_clips/clips_index.json` + `coach_clips/skipped_videos.json`.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import jsonschema

from _media_utils import (
    FFMPEG_DIR,
    ROOT,
    ensure_ffmpeg_on_path,
    get_bin,
    get_yt_dlp_cmd,
    probe_video,
)

SPONSOR_WORDS = {
    "sponsor",
    "patreon",
    "nordvpn",
    "surfshark",
    "raid shadow",
    "manscaped",
    "subscribe",
    "smash that like",
    "merch",
    "discount code",
    "link in the description",
}


def slugify_coach(name: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return s or "general"


def parse_vtt_timestamp(ts: str) -> float:
    ts = ts.strip()
    parts = ts.split(":")
    if len(parts) == 3:
        h, m, s = parts
        return int(h) * 3600 + int(m) * 60 + float(s.replace(",", "."))
    if len(parts) == 2:
        m, s = parts
        return int(m) * 60 + float(s.replace(",", "."))
    return float(ts)


def clean_vtt_line(text: str) -> str:
    # Strip WebVTT inline timing & formatting tags like <00:00:12.340><c>word</c>
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_vtt_file(vtt_path: Path) -> List[Tuple[float, float, str]]:
    """Parse WebVTT into deduplicated [(start_sec, end_sec, text)] cues."""
    raw = vtt_path.read_text(encoding="utf-8", errors="ignore")
    lines = raw.splitlines()
    cues: List[Tuple[float, float, str]] = []
    i = 0
    ts_re = re.compile(
        r"((?:\d+:)?\d{2}:\d{2}[\.,]\d{3})\s*-->\s*((?:\d+:)?\d{2}:\d{2}[\.,]\d{3})"
    )
    prev_lines_seen: List[str] = []

    while i < len(lines):
        m = ts_re.search(lines[i])
        if not m:
            i += 1
            continue
        start_s = parse_vtt_timestamp(m.group(1))
        end_s = parse_vtt_timestamp(m.group(2))
        i += 1
        text_lines: List[str] = []
        while i < len(lines) and lines[i].strip() != "" and not ts_re.search(lines[i]):
            cleaned = clean_vtt_line(lines[i])
            if cleaned and not cleaned.startswith("Kind:") and not cleaned.startswith("Language:"):
                text_lines.append(cleaned)
            i += 1
        # Deduplicate rolling YouTube auto-caption lines
        novel_parts: List[str] = []
        for tl in text_lines:
            if tl not in prev_lines_seen:
                novel_parts.append(tl)
        prev_lines_seen = text_lines[-3:]
        joined = " ".join(novel_parts).strip()
        if joined and end_s > start_s:
            cues.append((start_s, end_s, joined))
    return cues


def select_best_window(
    duration: float,
    cues: List[Tuple[float, float, str]],
    chapters: Optional[List[Dict[str, Any]]],
    keywords: List[str],
    tags: List[str],
    target_len: float = 54.0,
    min_len: float = 34.0,
    max_len: float = 72.0,
) -> Tuple[float, float, str]:
    """
    Pick the highest-scoring [start_sec, end_sec] surgical teaching segment and return
    (start_sec, end_sec, transcript_excerpt).
    """
    if duration <= 85.0:
        excerpt = " ".join(c[2] for c in cues)[:420].strip()
        return 0.0, round(max(8.0, duration), 2), excerpt

    kw_terms = [k.lower().strip() for k in (keywords or []) if k.strip()]
    tag_terms = [t.lower().replace("_", " ").strip() for t in (tags or []) if t.strip()]
    all_terms = list(dict.fromkeys(kw_terms + tag_terms))

    intro_skip = min(25.0, duration * 0.12)
    outro_cutoff = max(intro_skip + min_len + 5.0, duration - min(15.0, duration * 0.06))

    # Build chapter bonus intervals
    chap_bonuses: List[Tuple[float, float, float, str]] = []
    if chapters:
        for ch in chapters:
            cs = float(ch.get("start_time", 0) or 0)
            ce = float(ch.get("end_time", duration) or duration)
            ctitle = str(ch.get("title", "") or "").lower()
            if any(bad in ctitle for bad in ("intro", "outro", "sponsor", "conclusion")):
                chap_bonuses.append((cs, ce, -4.0, ctitle))
                continue
            hits = sum(2.5 for term in all_terms if term and term in ctitle)
            if hits > 0:
                chap_bonuses.append((cs, ce, hits + 2.0, ctitle))

    if cues:
        best_score = -1e9
        best_window = (intro_skip, min(duration, intro_skip + target_len), "")

        for idx, (c_start, _, _) in enumerate(cues):
            if c_start < intro_skip * 0.6 or c_start > outro_cutoff - min_len:
                continue

            # Gather cues up to target_len (bounded by [min_len, max_len])
            end_s = c_start
            texts: List[str] = []
            for j in range(idx, len(cues)):
                js, je, jt = cues[j]
                if js - c_start > max_len:
                    break
                texts.append(jt)
                end_s = max(je, js + 1.5)
                if end_s - c_start >= target_len:
                    break

            win_len = end_s - c_start
            if win_len < min_len:
                end_s = min(duration, c_start + target_len)
                win_len = end_s - c_start
            if win_len < 18.0:
                continue

            blob = " ".join(texts)
            blob_low = blob.lower()

            distinct_hits = 0
            total_hits = 0
            for term in kw_terms:
                cnt = blob_low.count(term)
                if cnt > 0:
                    distinct_hits += 1
                    total_hits += min(cnt, 4)
            for term in tag_terms:
                if term in blob_low:
                    distinct_hits += 1
                    total_hits += 1

            score = distinct_hits * 4.0 + total_hits * 1.5

            # Prefer skipping first 25s intro slightly
            if c_start >= intro_skip:
                score += 1.5

            # Chapter alignment bonus
            mid = 0.5 * (c_start + end_s)
            for cs, ce, cbonus, _ in chap_bonuses:
                if cs <= mid <= ce:
                    score += cbonus
                    if abs(c_start - cs) <= 6.0 and cbonus > 0:
                        score += 2.0

            # Sponsor/fluff penalty
            for sw in SPONSOR_WORDS:
                if sw in blob_low:
                    score -= 8.0

            # Reward dense speech (actual teaching rather than silent B-roll)
            word_count = len(blob.split())
            if 60 <= word_count <= 260:
                score += 1.5

            if score > best_score:
                best_score = score
                best_window = (round(c_start, 2), round(min(duration, end_s), 2), blob[:420].strip())

        return best_window

    # Fallback when no VTT subtitles exist: use best matching chapter or post-intro window
    if chap_bonuses:
        pos_chaps = [cb for cb in chap_bonuses if cb[2] > 0]
        if pos_chaps:
            pos_chaps.sort(key=lambda x: x[2], reverse=True)
            cs, ce, _, ctitle = pos_chaps[0]
            end_s = min(duration, cs + min(max(ce - cs, min_len), max_len))
            return round(cs, 2), round(end_s, 2), f"Chapter: {ctitle}"

    start_fb = round(min(40.0, duration * 0.15), 2)
    end_fb = round(min(duration, start_fb + target_len), 2)
    return start_fb, end_fb, ""


def interleave_seeds_by_coach(seeds: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Interleave seeds round-robin across coaches so every coach gets early coverage."""
    by_coach: Dict[str, List[Dict[str, Any]]] = {}
    coach_order: List[str] = []
    for s in seeds:
        c = s["coach"]
        if c not in by_coach:
            by_coach[c] = []
            coach_order.append(c)
        by_coach[c].append(s)

    # Put named coaches ahead of General_Seed
    coach_order.sort(key=lambda x: (1 if x == "General_Seed" else 0))

    ordered: List[Dict[str, Any]] = []
    round_idx = 0
    while True:
        added = False
        for c in coach_order:
            if round_idx < len(by_coach[c]):
                ordered.append(by_coach[c][round_idx])
                added = True
        if not added:
            break
        round_idx += 1
    return ordered


def run_yt_dlp(args: List[str], timeout: int = 180) -> subprocess.CompletedProcess:
    ensure_ffmpeg_on_path()
    base = get_yt_dlp_cmd()
    ff_args = ["--ffmpeg-location", str(FFMPEG_DIR)] if FFMPEG_DIR else []
    cmd = base + ["--no-warnings", "--no-playlist"] + ff_args + args
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def normalize_mp4(
    raw_path: Path,
    out_path: Path,
    start_offset: float = 0.0,
    max_dur: float = 85.0,
) -> Tuple[bool, str]:
    """Slice from start_offset and re-encode to H.264 yuv420p + AAC +faststart <=720p with even dimensions."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg_bin = get_bin("ffmpeg")
    vf = (
        "scale='min(1280,iw)':'min(720,ih)':force_original_aspect_ratio=decrease,"
        "pad=ceil(iw/2)*2:ceil(ih/2)*2"
    )
    cmd = [ffmpeg_bin, "-y"]
    if start_offset > 0.05:
        cmd += ["-ss", f"{start_offset:.2f}"]
    cmd += [
        "-i",
        str(raw_path),
        "-t",
        f"{max_dur:.2f}",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "24",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-ac",
        "2",
        "-movflags",
        "+faststart",
        str(out_path),
    ]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if res.returncode != 0:
            return False, f"ffmpeg failed: {res.stderr[-400:]}"
        return True, "ok"
    except Exception as exc:
        return False, f"ffmpeg exception: {exc}"


def harvest_single_seed(
    seed: Dict[str, Any],
    clips_root: Path,
    polite_sleep: Tuple[float, float] = (1.0, 2.0),
) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
    """
    Attempt to harvest one seed video.
    Returns (clip_entry, None) on success or (None, skip_entry) on failure.
    """
    seed_id = seed["seed_id"]
    coach = seed["coach"]
    url = seed["url"]
    coach_slug = slugify_coach(coach)
    clip_id = f"CLIP_{seed_id}"
    rel_path = f"coach_clips/{coach_slug}/{clip_id}.mp4"
    final_path = ROOT / rel_path

    # Reuse if already harvested & valid
    if final_path.is_file() and final_path.stat().st_size >= 50_000:
        ok_probe, meta, _ = probe_video(final_path, min_dur=8.0)
        if ok_probe and 8.0 <= meta["duration_sec"] <= 120.0:
            print(f"[REUSE] {clip_id} ({coach}) -> {meta['duration_sec']:.1f}s")
            meta_sidecar = final_path.with_suffix(".meta.json")
            saved_meta = {}
            if meta_sidecar.is_file():
                try:
                    saved_meta = json.loads(meta_sidecar.read_text(encoding="utf-8"))
                except Exception:
                    saved_meta = {}
            start_s = float(saved_meta.get("start_sec", 0.0))
            dur_s = float(meta["duration_sec"])
            entry = {
                "clip_id": clip_id,
                "coach": coach,
                "title": saved_meta.get("title", seed["title"]),
                "source_url": url,
                "start_sec": round(start_s, 2),
                "end_sec": round(start_s + dur_s, 2),
                "duration_sec": round(dur_s, 2),
                "local_path": rel_path,
                "clip_type": seed.get("clip_type", "concept_explanation"),
                "mistakes": seed.get("mistakes", []),
                "drills": seed.get("drills", []),
                "tags": seed.get("tags", []),
                "transcript_excerpt": saved_meta.get("transcript_excerpt", ""),
                "verified_ffprobe": True,
            }
            return entry, None

    with tempfile.TemporaryDirectory(prefix=f"harvest_{seed_id}_") as tmpdir:
        tmp = Path(tmpdir)
        sub_tpl = str(tmp / "probe.%(ext)s")

        # 1. Probe metadata + subtitles without downloading full video
        probe_args = [
            "--skip-download",
            "--write-subs",
            "--write-auto-subs",
            "--sub-langs",
            "en.*,en",
            "--sub-format",
            "vtt",
            "--dump-single-json",
            "-o",
            sub_tpl,
            url,
        ]
        try:
            res = run_yt_dlp(probe_args, timeout=90)
        except subprocess.TimeoutExpired:
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": "metadata_probe_timeout"}

        if res.returncode != 0 or not res.stdout.strip():
            # Retry once without subtitles in case subtitle fetch alone errored
            try:
                res = run_yt_dlp(["--skip-download", "--dump-single-json", url], timeout=60)
            except Exception as exc:
                return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": f"probe_exception: {exc}"}
            if res.returncode != 0 or not res.stdout.strip():
                err_tail = (res.stderr or "").strip().splitlines()[-1:] or ["unknown yt-dlp error"]
                return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": err_tail[0][:240]}

        try:
            # yt-dlp --dump-single-json prints JSON on the last non-empty line
            json_lines = [ln for ln in res.stdout.splitlines() if ln.strip().startswith("{")]
            info = json.loads(json_lines[-1])
        except Exception as exc:
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": f"json_parse_error: {exc}"}

        duration = float(info.get("duration") or 0.0)
        if duration < 8.0:
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": f"video_too_short_or_live ({duration}s)"}

        vtt_files = sorted(tmp.glob("*.vtt"))
        cues: List[Tuple[float, float, str]] = []
        if vtt_files:
            cues = parse_vtt_file(vtt_files[0])

        start_sec, end_sec, excerpt = select_best_window(
            duration=duration,
            cues=cues,
            chapters=info.get("chapters"),
            keywords=seed.get("keywords", []),
            tags=seed.get("tags", []),
        )

        # 2. Download fast into temp directory & slice surgical [start_sec, end_sec] window
        # Note: YouTube throttles ffmpeg's single-stream HTTP range client on DASH URLs (~50 KB/s),
        # whereas yt-dlp's native chunked/HLS downloader runs at 35-50 MB/s (~4-6s per video) and temp
        # files are deleted immediately after slicing the 35-75s clip.
        raw_out_tpl = str(tmp / "raw_clip.%(ext)s")
        use_hls_section = duration > 2400.0
        if use_hls_section:
            fmt = (
                "best[protocol*=m3u8][height<=720]/"
                "bestvideo[protocol*=m3u8][height<=720]+bestaudio[protocol*=m3u8]/"
                "best[height<=720]"
            )
        else:
            fmt = (
                "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/"
                "best[height<=720][ext=mp4]/best[height<=720]/best"
            )
        dl_args = [
            "--concurrent-fragments",
            "8",
            "--sleep-interval",
            str(int(polite_sleep[0])),
            "--max-sleep-interval",
            str(int(max(polite_sleep[1], polite_sleep[0] + 1))),
            "-f",
            fmt,
            "--merge-output-format",
            "mp4",
            "-o",
            raw_out_tpl,
        ]
        is_full_short = duration <= 85.0
        if use_hls_section and not is_full_short:
            dl_args += ["--download-sections", f"*{start_sec:.2f}-{end_sec:.2f}"]
        dl_args.append(url)

        dl_ok = False
        last_dl_err = ""
        for attempt in range(1, 3):
            try:
                dres = run_yt_dlp(dl_args, timeout=180)
                candidates = [
                    p for p in tmp.glob("raw_clip.*")
                    if p.suffix.lower() in {".mp4", ".mkv", ".webm", ".mov"} and p.stat().st_size > 15_000
                ]
                if dres.returncode == 0 and candidates:
                    raw_file = candidates[0]
                    dl_ok = True
                    break
                last_dl_err = (dres.stderr or dres.stdout or "empty download")[-240:]
            except Exception as exc:
                last_dl_err = str(exc)[:240]
            time.sleep(2.0 * attempt)

        if not dl_ok:
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": f"download_failed: {last_dl_err}"}

        # 3. Slice exact [start_sec, end_sec] & normalize via local ffmpeg
        slice_offset = 0.0 if (is_full_short or use_hls_section) else start_sec
        target_dur = min(85.0, max(15.0, end_sec - start_sec)) if not is_full_short else min(85.0, duration)
        norm_ok, norm_msg = normalize_mp4(raw_file, final_path, start_offset=slice_offset, max_dur=target_dur)
        if not norm_ok:
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": norm_msg}

        # 4. Verify via ffprobe
        ok_probe, pmeta, pmsg = probe_video(final_path, min_dur=8.0)
        if not ok_probe or final_path.stat().st_size < 50_000 or pmeta["duration_sec"] > 120.0:
            if final_path.exists():
                final_path.unlink(missing_ok=True)
            return None, {"seed_id": seed_id, "coach": coach, "url": url, "reason": f"ffprobe_verify_failed: {pmsg}"}

        actual_dur = round(float(pmeta["duration_sec"]), 2)
        actual_end = round(start_sec + actual_dur, 2)
        resolved_title = seed.get("title") or info.get("title") or clip_id

        entry = {
            "clip_id": clip_id,
            "coach": coach,
            "title": resolved_title,
            "source_url": url,
            "start_sec": round(start_sec, 2),
            "end_sec": actual_end,
            "duration_sec": actual_dur,
            "local_path": rel_path,
            "clip_type": seed.get("clip_type", "concept_explanation"),
            "mistakes": seed.get("mistakes", []),
            "drills": seed.get("drills", []),
            "tags": seed.get("tags", []),
            "transcript_excerpt": excerpt,
            "verified_ffprobe": True,
        }
        final_path.with_suffix(".meta.json").write_text(
            json.dumps(entry, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(
            f"[OK] {clip_id} | {coach} | {start_sec:.0f}s-{actual_end:.0f}s ({actual_dur:.1f}s) | {final_path.stat().st_size // 1024} KB"
        )
        return entry, None


def run_fallback_discovery(queries: List[str], existing_urls: set) -> List[Dict[str, Any]]:
    """Discover extra coach seed URLs via yt-dlp ytsearch if primary seeds fall short."""
    discovered: List[Dict[str, Any]] = []
    for idx, q in enumerate(queries, start=1):
        try:
            res = run_yt_dlp(["--flat-playlist", "--dump-json", q], timeout=45)
            if res.returncode != 0:
                continue
            for ln in res.stdout.splitlines():
                if not ln.strip().startswith("{"):
                    continue
                item = json.loads(ln)
                vid = item.get("id")
                title = item.get("title") or ""
                if not vid:
                    continue
                url = f"https://www.youtube.com/watch?v={vid}"
                if url in existing_urls:
                    continue
                existing_urls.add(url)
                q_low = q.lower()
                if "od26" in q_low:
                    coach = "OD26"
                    mistakes = ["M07_SMOKE_STALL_OR_CHOKE_BAIT", "M11_UNFOCUSED_ROTATE_OR_UNSAFE_MINIMAP"]
                    drills = ["D11_SMOKE_FLUSH_CUSTOM", "D12_MINIMAP_NUMBERS_CHECK"]
                    tags = ["smokes", "minimap", "swing"]
                    keywords = ["smoke", "minimap", "swing", "flush"]
                elif "woohoojin" in q_low:
                    coach = "Woohoojin"
                    mistakes = ["M07_SMOKE_STALL_OR_CHOKE_BAIT"]
                    drills = ["D10_TRADE_SCALING_VOD_CHECK", "D11_SMOKE_FLUSH_CUSTOM"]
                    tags = ["smokes", "scaling"]
                    keywords = ["smoke", "flash", "stall", "rotate"]
                else:
                    coach = "CHARLATAN"
                    mistakes = ["M12_ECONOMY_OR_SHIELD_BLINDNESS"]
                    drills = ["D13_BUY_PHASE_CHECKLIST"]
                    tags = ["bandit", "economy", "weapons"]
                    keywords = ["bandit", "shield", "ghost", "sheriff"]

                discovered.append(
                    {
                        "seed_id": f"FB_{coach.upper().replace(' ', '')}_{idx}_{vid[:6]}",
                        "coach": coach,
                        "title": title,
                        "url": url,
                        "mistakes": mistakes,
                        "drills": drills,
                        "tags": tags,
                        "clip_type": "concept_explanation",
                        "keywords": keywords,
                    }
                )
                break
        except Exception:
            continue
    return discovered


def main() -> None:
    ap = argparse.ArgumentParser(description="Harvest surgical local Valorant coach MP4 clips.")
    ap.add_argument(
        "--seeds",
        default=str(ROOT / "knowledge" / "coach_video_seeds.json"),
        help="Path to coach_video_seeds.json",
    )
    ap.add_argument(
        "--target-clips",
        type=int,
        default=20,
        help="Stop once at least this many verified clips exist AND all 12 mistakes/drills are covered (0 = try all seeds).",
    )
    ap.add_argument(
        "--all-seeds",
        action="store_true",
        help="Attempt every seed in coach_video_seeds.json.",
    )
    args = ap.parse_args()

    ensure_ffmpeg_on_path()
    seeds_data = json.loads(Path(args.seeds).read_text(encoding="utf-8"))
    raw_seeds = seeds_data.get("seed_videos", [])
    ordered_seeds = interleave_seeds_by_coach(raw_seeds)

    clips_root = ROOT / "coach_clips"
    clips_root.mkdir(parents=True, exist_ok=True)

    harvested: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []
    covered_mistakes: set = set()
    covered_drills: set = set()
    covered_coaches: set = set()

    all_12_mistakes = {
        f"M{i:02d}" for i in range(1, 13)
    }

    print(f"Starting coach clip harvest across {len(ordered_seeds)} seeds...")
    for idx, seed in enumerate(ordered_seeds, start=1):
        # Check if we already exceeded target_clips with complete coverage
        if not args.all_seeds and args.target_clips > 0 and len(harvested) >= args.target_clips:
            m_prefixes = {m.split("_")[0] for m in covered_mistakes}
            if len(covered_coaches) >= 6 and all_12_mistakes.issubset(m_prefixes):
                # Still grab any seed that introduces an uncovered mistake/drill/coach!
                seed_m_pref = {m.split("_")[0] for m in seed.get("mistakes", [])}
                seed_drills = set(seed.get("drills", []))
                if (
                    seed["coach"] in covered_coaches
                    and seed_m_pref.issubset(m_prefixes)
                    and seed_drills.issubset(covered_drills)
                ):
                    continue

        print(f"[{idx}/{len(ordered_seeds)}] Probing {seed['seed_id']} ({seed['coach']}): {seed['url']}")
        entry, skip = harvest_single_seed(seed, clips_root)
        if entry:
            harvested.append(entry)
            covered_coaches.add(entry["coach"])
            covered_mistakes.update(entry.get("mistakes", []))
            covered_drills.update(entry.get("drills", []))
        elif skip:
            print(f"[SKIP] {seed['seed_id']}: {skip['reason']}")
            skipped.append(skip)

    # Trigger fallback queries if <14 clips or <5 distinct coaches or M07 smokes missing
    m_prefixes = {m.split("_")[0] for m in covered_mistakes}
    if len(harvested) < 14 or len(covered_coaches) < 5 or "M07" not in m_prefixes:
        fb_queries = seeds_data.get("fallback_discovery_queries", [])
        if fb_queries:
            print("Running fallback discovery queries for additional coach/topic coverage...")
            existing_urls = {s["url"] for s in raw_seeds}
            fb_seeds = run_fallback_discovery(fb_queries, existing_urls)
            for fb in fb_seeds:
                entry, skip = harvest_single_seed(fb, clips_root)
                if entry:
                    harvested.append(entry)
                    covered_coaches.add(entry["coach"])
                    covered_mistakes.update(entry.get("mistakes", []))
                    covered_drills.update(entry.get("drills", []))
                elif skip:
                    skipped.append(skip)

    index_payload = {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "clips": harvested,
    }

    schema_path = ROOT / "schemas" / "clips_index_schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.validate(index_payload, schema)

    index_path = clips_root / "clips_index.json"
    index_path.write_text(json.dumps(index_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    skipped_path = clips_root / "skipped_videos.json"
    skipped_path.write_text(json.dumps({"skipped": skipped}, indent=2, ensure_ascii=False), encoding="utf-8")

    print(
        f"\nHarvest complete: {len(harvested)} verified clips across {len(covered_coaches)} coaches "
        f"({sorted(covered_coaches)}); {len(skipped)} skipped."
    )
    if len(harvested) < 12 or len(covered_coaches) < 4:
        sys.exit(1)


if __name__ == "__main__":
    main()
