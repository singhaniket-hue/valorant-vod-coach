#!/usr/bin/env python3
"""
Phase P3: End-to-End Pipeline & Offline HTML Asset Validator (`tools/verify_pipeline.py`)

Usage:
  python tools/verify_pipeline.py --report-dir output/leoplayz_test

Checks:
  1. `report.json` conforms strictly to `schemas/report_schema.json`
  2. Every round in `work/<match_id>/match_timeline.json` (if present) is covered in `report.json`
  3. Anti-fluff quality bar (`agent/QUALITY_BAR.md`): rejects generic banned filler or raw placeholders
  4. `report.html` contains ZERO external CDN `<script>`, `<link>`, `<video>`, or `<img>` URLs
  5. Every local relative `src="./assets/..."` in `report.html` exists on disk:
     - MP4 assets pass `ffprobe` (`codec_name == h264`, duration >= 1.5s)
     - PNG/JPG assets pass Pillow image decode verification
"""
from __future__ import annotations

import argparse
import html.parser
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

import jsonschema
from PIL import Image

from _media_utils import ROOT, ensure_ffmpeg_on_path, probe_video

BANNED_PHRASES = [
    "work on your aim",
    "communicate better",
    "play smarter",
    "lorem ipsum",
    "placeholder text",
    "todo:",
]


class AssetHTMLParser(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.media_srcs: List[Tuple[str, str, str]] = []  # (tag, id, src)
        self.external_deps: List[Tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        el_id = attr_map.get("id", "")
        if tag in ("script", "img", "video", "source"):
            src = attr_map.get("src", "").strip()
            if not src and el_id == "lightbox-img":
                return
            if src.startswith("http://") or src.startswith("https://") or src.startswith("//"):
                self.external_deps.append((tag, src))
            elif src:
                self.media_srcs.append((tag, el_id, src))
        elif tag == "link":
            rel = attr_map.get("rel", "").lower()
            href = attr_map.get("href", "").strip()
            if "stylesheet" in rel and (href.startswith("http://") or href.startswith("https://") or href.startswith("//")):
                self.external_deps.append((tag, href))


def fail(msg: str) -> None:
    print(f"[PIPELINE-FAIL] {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify compiled Valorant AI VOD Coach report bundle.")
    ap.add_argument("--report-dir", required=True, help="Path to output/<match_id> directory.")
    args = ap.parse_args()

    ensure_ffmpeg_on_path()
    rep_dir = Path(args.report_dir)
    rep_json_path = rep_dir / "report.json"
    rep_html_path = rep_dir / "report.html"

    if not rep_json_path.is_file():
        fail(f"Missing report.json in {rep_dir}")
    if not rep_html_path.is_file() or rep_html_path.stat().st_size < 5_000:
        fail(f"Missing or too small report.html in {rep_dir}")

    # 1. JSON Schema validation
    rep = json.loads(rep_json_path.read_text(encoding="utf-8"))
    schema = json.loads((ROOT / "schemas" / "report_schema.json").read_text(encoding="utf-8"))
    try:
        jsonschema.validate(rep, schema)
    except Exception as exc:
        fail(f"report.json failed schema validation: {exc}")

    # 2. Match timeline round coverage check
    match_id = rep["match_meta"]["match_id"]
    tl_path = ROOT / "work" / match_id / "match_timeline.json"
    if tl_path.is_file():
        tl = json.loads(tl_path.read_text(encoding="utf-8"))
        tl_rnums = {int(r["round_number"]) for r in tl.get("rounds", [])}
        rep_rnums = {int(r["round_number"]) for r in rep.get("rounds", [])}
        missing = sorted(tl_rnums - rep_rnums)
        if missing:
            fail(f"QUALITY_BAR violation: rounds {missing} from match_timeline.json missing in report.json")

    # 3. Anti-fluff & coach_clip_id integrity check
    clips_idx_path = ROOT / "coach_clips" / "clips_index.json"
    if not clips_idx_path.is_file():
        fail("Missing coach_clips/clips_index.json")
    valid_clip_ids = {
        c["clip_id"] for c in json.loads(clips_idx_path.read_text(encoding="utf-8")).get("clips", [])
    }

    raw_text_low = json.dumps(rep, ensure_ascii=False).lower()
    for bp in BANNED_PHRASES:
        if bp in raw_text_low:
            fail(f"QUALITY_BAR violation: banned generic/placeholder phrase '{bp}' detected in report.json")

    # Check raw citation artifacts like [cite: ...] or 【...】
    if re.search(r"【\d+.*?】|\[cite:", raw_text_low):
        fail("Raw citation token detected in report.json")

    good_count = sum(len(r.get("what_was_good", [])) for r in rep.get("rounds", []))
    if good_count == 0:
        fail("QUALITY_BAR violation: zero 'what_was_good' entries across all analyzed rounds.")

    for lk in rep["executive_summary"].get("top_leaks", []):
        if lk["coach_clip_id"] not in valid_clip_ids:
            fail(f"Top leak references unknown coach_clip_id: {lk['coach_clip_id']}")

    for d in rep["practice_plan"].get("drills", []):
        if d["coach_clip_id"] not in valid_clip_ids:
            fail(f"Drill {d['drill_id']} references unknown coach_clip_id: {d['coach_clip_id']}")

    # 4. Offline HTML & Media Asset Verification
    html_text = rep_html_path.read_text(encoding="utf-8")
    parser = AssetHTMLParser()
    parser.feed(html_text)

    if parser.external_deps:
        fail(f"Offline constraint violated! External CDN/media dependencies found in report.html: {parser.external_deps}")

    if not parser.media_srcs:
        fail("No embedded <video> or <img> media assets found in report.html")

    checked_videos = set()
    checked_images = set()

    for tag, el_id, src in parser.media_srcs:
        asset_path = (rep_dir / src).resolve()
        if not asset_path.is_file():
            fail(f"Broken HTML asset path in <{tag} id='{el_id}' src='{src}'> -> missing {asset_path}")

        ext = asset_path.suffix.lower()
        if ext == ".mp4":
            if asset_path not in checked_videos:
                ok_v, vmeta, vmsg = probe_video(asset_path, min_dur=1.5)
                if not ok_v:
                    fail(f"Bundled MP4 failed ffprobe ({src}): {vmsg}")
                if vmeta.get("codec_name") != "h264":
                    fail(f"Bundled MP4 is not browser-safe H.264 ({src}): codec={vmeta.get('codec_name')}")
                checked_videos.add(asset_path)
        elif ext in (".png", ".jpg", ".jpeg", ".webp"):
            if asset_path not in checked_images:
                try:
                    with Image.open(asset_path) as im:
                        im.verify()
                except Exception as exc:
                    fail(f"Bundled image corrupt ({src}): {exc}")
                checked_images.add(asset_path)

    # Also inspect every lightbox openLightbox('./assets/...') link in HTML
    for m_lb in re.findall(r"openLightbox\('([^']+)'", html_text):
        lb_path = (rep_dir / m_lb).resolve()
        if not lb_path.is_file():
            fail(f"Broken lightbox image path '{m_lb}' -> {lb_path}")
        if lb_path not in checked_images:
            try:
                with Image.open(lb_path) as im:
                    im.verify()
            except Exception as exc:
                fail(f"Corrupt lightbox image '{m_lb}': {exc}")
            checked_images.add(lb_path)

    print(
        f"[PASS] Pipeline verified for {rep_dir}: schema OK, {len(rep['rounds'])} rounds, "
        f"{len(checked_videos)} verified H.264 MP4s, {len(checked_images)} verified PNG/JPG images, 100% offline."
    )


if __name__ == "__main__":
    main()
