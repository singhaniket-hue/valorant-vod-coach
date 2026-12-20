#!/usr/bin/env python3
"""
Cloudflare R2 S3-compatible storage client for the local Valorant VOD Coach worker.
"""
from __future__ import annotations

import mimetypes
import os
from pathlib import Path
from typing import Optional

import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

CONTENT_TYPES = {
    ".mp4": "video/mp4",
    ".mkv": "video/x-matroska",
    ".mov": "video/quicktime",
    ".webm": "video/webm",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
}


def guess_content_type(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in CONTENT_TYPES:
        return CONTENT_TYPES[ext]
    guessed, _ = mimetypes.guess_type(str(path))
    return guessed or "application/octet-stream"


class R2Storage:
    def __init__(
        self,
        account_id: Optional[str] = None,
        access_key_id: Optional[str] = None,
        secret_access_key: Optional[str] = None,
        bucket_name: Optional[str] = None,
    ) -> None:
        self.account_id = account_id or os.environ.get("R2_ACCOUNT_ID", "").strip()
        self.access_key_id = access_key_id or os.environ.get("R2_ACCESS_KEY_ID", "").strip()
        self.secret_access_key = (
            secret_access_key or os.environ.get("R2_SECRET_ACCESS_KEY", "").strip()
        )
        self.bucket_name = bucket_name or os.environ.get("R2_BUCKET_NAME", "").strip()

        missing = [
            name
            for name, val in [
                ("R2_ACCOUNT_ID", self.account_id),
                ("R2_ACCESS_KEY_ID", self.access_key_id),
                ("R2_SECRET_ACCESS_KEY", self.secret_access_key),
                ("R2_BUCKET_NAME", self.bucket_name),
            ]
            if not val
        ]
        if missing:
            raise RuntimeError(f"Missing required Cloudflare R2 settings: {', '.join(missing)}")

        self.client = boto3.client(
            "s3",
            endpoint_url=f"https://{self.account_id}.r2.cloudflarestorage.com",
            aws_access_key_id=self.access_key_id,
            aws_secret_access_key=self.secret_access_key,
            region_name="auto",
            config=Config(
                signature_version="s3v4",
                retries={"max_attempts": 3, "mode": "standard"},
            ),
        )

    def object_matches_size(self, object_key: str, expected_bytes: int) -> bool:
        try:
            resp = self.client.head_object(Bucket=self.bucket_name, Key=object_key)
            return int(resp.get("ContentLength", -1)) == int(expected_bytes)
        except ClientError as exc:
            code = str(exc.response.get("Error", {}).get("Code", ""))
            if code in ("404", "NoSuchKey", "NotFound"):
                return False
            raise

    def upload_file(
        self,
        local_path: Path,
        object_key: str,
        cache_control: str = "private, max-age=86400",
    ) -> str:
        local_path = Path(local_path)
        if not local_path.is_file():
            raise FileNotFoundError(f"Cannot upload missing file to R2: {local_path}")

        extra_args = {
            "ContentType": guess_content_type(local_path),
            "CacheControl": cache_control,
        }
        self.client.upload_file(
            str(local_path),
            self.bucket_name,
            object_key,
            ExtraArgs=extra_args,
        )
        return object_key

    def download_file(self, object_key: str, dest_path: Path) -> Path:
        dest_path = Path(dest_path)
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        self.client.download_file(self.bucket_name, object_key, str(dest_path))
        return dest_path

    def delete_object(self, object_key: str) -> None:
        if not object_key:
            return
        self.client.delete_object(Bucket=self.bucket_name, Key=object_key)
