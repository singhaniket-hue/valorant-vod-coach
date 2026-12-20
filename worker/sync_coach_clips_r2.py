#!/usr/bin/env python3
"""
Idempotent Coach Clip Vault Uploader (`worker/sync_coach_clips_r2.py`)
Reads `coach_clips/clips_index.json` and syncs every verified local coach MP4
to Cloudflare R2 under `coach-clips/<clip_id>.mp4` (skipping identical sizes).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

from r2_storage import R2Storage

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    ap = argparse.ArgumentParser(description="Sync local coach_clips vault to Cloudflare R2.")
    ap.add_argument(
        "--clips-index",
        default=str(ROOT / "coach_clips" / "clips_index.json"),
        help="Path to coach_clips/clips_index.json",
    )
    ap.add_argument("--force", action="store_true", help="Re-upload even if size matches in R2.")
    ap.add_argument("--dry-run", action="store_true", help="Validate clips and print target R2 keys without uploading.")
    args = ap.parse_args()

    load_dotenv(ROOT / "worker" / ".env")
    load_dotenv(ROOT / "web" / ".env.local")

    idx_path = Path(args.clips_index)
    if not idx_path.is_file():
        print(f"[ERROR] Missing clips index: {idx_path}", file=sys.stderr)
        sys.exit(1)

    data = json.loads(idx_path.read_text(encoding="utf-8"))
    clips = data.get("clips", [])
    if not clips:
        print("[WARN] Zero clips in clips_index.json.")
        return

    r2 = None if args.dry_run else R2Storage()
    uploaded = 0
    skipped = 0

    for c in clips:
        clip_id = c["clip_id"]
        local_file = ROOT / c["local_path"]
        if not local_file.is_file():
            print(f"[ERROR] Missing local clip file for {clip_id}: {local_file}", file=sys.stderr)
            sys.exit(1)

        size_bytes = local_file.stat().st_size
        r2_key = f"coach-clips/{clip_id}.mp4"

        if args.dry_run:
            print(f"[DRY-RUN] {local_file.relative_to(ROOT)} ({size_bytes // 1024} KB) -> r2://{r2_key}")
            uploaded += 1
            continue

        assert r2 is not None
        if not args.force and r2.object_matches_size(r2_key, size_bytes):
            print(f"[SKIP] {r2_key} already present ({size_bytes // 1024} KB)")
            skipped += 1
            continue

        print(f"[UPLOAD] {clip_id} ({c['coach']}, {size_bytes // 1024} KB) -> {r2_key}")
        r2.upload_file(local_file, r2_key, cache_control="public, max-age=604800")
        uploaded += 1

    print(f"[DONE] Coach clip R2 sync finished: {uploaded} uploaded, {skipped} skipped.")


if __name__ == "__main__":
    main()
