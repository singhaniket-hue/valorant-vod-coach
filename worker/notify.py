#!/usr/bin/env python3
"""
Transactional user completion emails (Resend API) & admin operational alerts (Discord Webhook).
Both channels gracefully no-op if their respective API keys/URLs are unset.
"""
from __future__ import annotations

import html
import os
from typing import Any, Dict, Optional

import requests


def send_completion_email(
    to_email: Optional[str],
    submission_id: str,
    report: Dict[str, Any],
    app_url: Optional[str] = None,
) -> bool:
    api_key = os.environ.get("RESEND_API_KEY", "").strip()
    from_email = (
        os.environ.get("RESEND_FROM_EMAIL", "").strip()
        or "Valorant VOD Coach <coach@valorantvod.duvera.app>"
    )
    base_url = (
        app_url
        or os.environ.get("APP_URL", "").strip()
        or os.environ.get("NEXT_PUBLIC_APP_URL", "").strip()
        or "https://valorantvod.duvera.app"
    ).rstrip("/")

    if not api_key or not to_email:
        print("[NOTIFY] RESEND_API_KEY or recipient email unset — skipping completion email.")
        return False

    meta = report.get("match_meta", {})
    summary = report.get("executive_summary", {})
    map_name = html.escape(str(meta.get("map_name", "Valorant Match")))
    agent_name = html.escape(str(meta.get("agent_name", "Agent")))
    assessed_rank = html.escape(str(meta.get("assessed_rank", "")))
    rounds_count = int(meta.get("rounds_analyzed", 0) or 0)
    report_url = f"{base_url}/reports/{submission_id}"

    leaks_html = "".join(
        f"<li style='margin-bottom:6px;'><strong>{html.escape(str(lk.get('title', '')))}</strong> "
        f"({int(lk.get('occurrences', 1))}x across Rounds {', '.join(map(str, lk.get('rounds_affected', [])))})</li>"
        for lk in summary.get("top_leaks", [])[:3]
    )

    email_html = f"""
    <div style="background:#0B0F17;color:#F1F5F9;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;padding:32px 20px;">
      <div style="max-width:600px;margin:0 auto;background:#131A26;border:1px solid #25324A;border-radius:12px;padding:28px;">
        <span style="background:#FF4655;color:#fff;font-size:11px;font-weight:800;letter-spacing:0.08em;padding:4px 9px;border-radius:4px;text-transform:uppercase;">
          VOD Review Ready
        </span>
        <h1 style="font-size:22px;margin:14px 0 6px 0;color:#ffffff;">
          Your {map_name} ({agent_name}) Coaching Dashboard Is Live
        </h1>
        <p style="font-size:13px;color:#94A3B8;margin:0 0 18px 0;">
          {rounds_count} rounds analyzed · Rank Lens: {assessed_rank}
        </p>
        <div style="background:#1A2436;border-left:4px solid #38BDF8;border-radius:6px;padding:14px;font-size:14px;line-height:1.55;color:#E2E8F0;margin-bottom:18px;">
          {html.escape(str(summary.get("overall_verdict", ""))[:360])}...
        </div>
        <h3 style="font-size:13px;text-transform:uppercase;letter-spacing:0.05em;color:#FF7A85;margin:0 0 8px 0;">
          Top Priority Leaks Identified:
        </h3>
        <ul style="font-size:13px;color:#CBD5E1;padding-left:18px;margin:0 0 24px 0;">
          {leaks_html}
        </ul>
        <a href="{report_url}" style="display:inline-block;background:#FF4655;color:#ffffff;font-weight:800;font-size:14px;text-decoration:none;padding:12px 22px;border-radius:8px;">
          Open Interactive VOD Dashboard →
        </a>
        <p style="font-size:11px;color:#64748B;margin:22px 0 0 0;">
          Direct link: <a href="{report_url}" style="color:#38BDF8;">{report_url}</a>
        </p>
      </div>
    </div>
    """

    try:
        resp = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "from": from_email,
                "to": [to_email],
                "subject": f"Your Valorant VOD Review Is Ready — {map_name} ({agent_name})",
                "html": email_html,
            },
            timeout=15,
        )
        if 200 <= resp.status_code < 300:
            print(f"[NOTIFY] Sent completion email via Resend to {to_email}")
            return True
        print(f"[WARN] Resend API returned HTTP {resp.status_code}: {resp.text[:200]}")
        return False
    except Exception as exc:
        print(f"[WARN] Resend email exception: {exc}")
        return False


def send_discord_admin_alert(title: str, message: str, level: str = "info") -> bool:
    webhook_url = os.environ.get("DISCORD_ADMIN_WEBHOOK_URL", "").strip()
    if not webhook_url:
        return False

    colors = {
        "info": 0x38BDF8,
        "success": 0x10B981,
        "warn": 0xF59E0B,
        "error": 0xFF4655,
    }
    payload = {
        "embeds": [
            {
                "title": f"[Valorant VOD Worker] {title}",
                "description": message[:1900],
                "color": colors.get(level, 0x38BDF8),
            }
        ]
    }
    try:
        resp = requests.post(webhook_url, json=payload, timeout=10)
        return 200 <= resp.status_code < 300
    except Exception as exc:
        print(f"[WARN] Discord webhook exception: {exc}")
        return False
