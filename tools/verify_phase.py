#!/usr/bin/env python3
"""
Deterministic phase-gate verifier for the overnight autonomous runner.
Usage: python tools/verify_phase.py --phase P0_ENV_SETUP
Exits 0 ONLY when all hard requirements for that phase are genuinely satisfied.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def check_cmd(cmd):
    return shutil.which(cmd) is not None

def ffprobe_ok(path: Path, min_dur=1.0):
    if not path.exists() or path.stat().st_size < 10_000:
        return False, f"Missing or too small: {path}"
    try:
        res = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=codec_name,width,height:format=duration",
             "-of", "json", str(path)],
            capture_output=True, text=True, timeout=20
        )
        if res.returncode != 0:
            return False, f"ffprobe failed on {path}: {res.stderr.strip()}"
        info = json.loads(res.stdout)
        streams = info.get("streams", [])
        dur = float(info.get("format", {}).get("duration", 0) or 0)
        if not streams or dur < min_dur:
            return False, f"Invalid stream or duration ({dur:.1f}s) for {path}"
        return True, f"ok ({dur:.1f}s)"
    except Exception as e:
        return False, f"ffprobe exception on {path}: {e}"

def fail(msg):
    print(f"[FAIL] {msg}", file=sys.stderr)
    sys.exit(1)

def ok(msg):
    print(f"[PASS] {msg}")

def verify_p0():
    for bin_name in ["ffmpeg", "ffprobe"]:
        if not check_cmd(bin_name):
            fail(f"Required binary not found in PATH: {bin_name}")
    venv_py = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    py_exe = str(venv_py) if venv_py.exists() else sys.executable
    res = subprocess.run(
        [py_exe, "-c", "import cv2, PIL, numpy, jsonschema, jinja2, yt_dlp; print('IMPORTS_OK')"],
        capture_output=True, text=True
    )
    if res.returncode != 0 or "IMPORTS_OK" not in res.stdout:
        fail(f"Python dependency check failed: {res.stderr.strip()}")
    ok("P0_ENV_SETUP verified: ffmpeg, ffprobe, yt-dlp, cv2, PIL, numpy, jsonschema, jinja2 ready.")

def verify_p1():
    idx_path = ROOT / "coach_clips" / "clips_index.json"
    schema_path = ROOT / "schemas" / "clips_index_schema.json"
    if not idx_path.exists():
        fail("coach_clips/clips_index.json does not exist.")
    import jsonschema
    data = json.loads(idx_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.validate(data, schema)
    clips = data.get("clips", [])
    if len(clips) < 12:
        fail(f"Need at least 12 verified local coach clips, found {len(clips)}.")
    coaches = set()
    valid_count = 0
    for c in clips:
        p = ROOT / c["local_path"]
        passed, msg = ffprobe_ok(p, min_dur=5.0)
        if not passed:
            fail(f"Clip {c['clip_id']} invalid: {msg}")
        coaches.add(c["coach"])
        valid_count += 1
    if len(coaches) < 4:
        fail(f"Need clips from at least 4 distinct coaches, found {len(coaches)}: {sorted(coaches)}")
    ok(f"P1_COACH_CLIP_VAULT verified: {valid_count} playable MP4 clips across {len(coaches)} coaches.")

def verify_p2():
    required = [
        "tools/ingest_vod.py",
        "tools/segment_rounds.py",
        "tools/extract_evidence.py",
        "tools/annotate_frame.py",
        "tools/harvest_coach_clips.py",
    ]
    for r in required:
        p = ROOT / r
        if not p.exists():
            fail(f"Missing required script: {r}")
        res = subprocess.run([sys.executable, "-m", "py_compile", str(p)], capture_output=True, text=True)
        if res.returncode != 0:
            fail(f"Syntax error in {r}: {res.stderr.strip()}")
    ok("P2_CORE_TOOLKIT verified: all core media/extraction scripts exist and compile cleanly.")

def verify_p3():
    required = [
        "tools/build_html_report.py",
        "tools/verify_pipeline.py",
        "templates/report.html.j2",
    ]
    for r in required:
        p = ROOT / r
        if not p.exists() or p.stat().st_size < 200:
            fail(f"Missing or empty file: {r}")
    for r in ["tools/build_html_report.py", "tools/verify_pipeline.py"]:
        res = subprocess.run([sys.executable, "-m", "py_compile", str(ROOT / r)], capture_output=True, text=True)
        if res.returncode != 0:
            fail(f"Syntax error in {r}: {res.stderr.strip()}")
    ok("P3_REPORT_AND_VERIFY verified: HTML builder, template, and pipeline validator ready.")

def verify_p4():
    vod = ROOT / "test_data" / "leoplayz_test_vod.mp4"
    meta = ROOT / "test_data" / "test_vod_meta.json"
    passed, msg = ffprobe_ok(vod, min_dur=300.0)
    if not passed:
        fail(f"Test VOD invalid (must be >=5 min active match slice): {msg}")
    if not meta.exists():
        fail("Missing test_data/test_vod_meta.json recording source stream URL and offset.")
    ok(f"P4_TEST_VOD_DOWNLOAD verified: {vod.name} ({msg}).")

def verify_p5():
    tl_path = ROOT / "work" / "leoplayz_test" / "match_timeline.json"
    schema_path = ROOT / "schemas" / "match_timeline_schema.json"
    if not tl_path.exists():
        fail("Missing work/leoplayz_test/match_timeline.json")
    import jsonschema
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    jsonschema.validate(tl, json.loads(schema_path.read_text(encoding="utf-8")))
    rounds = tl.get("rounds", [])
    if len(rounds) < 4:
        fail(f"Expected >=4 detected playable rounds in test VOD, found {len(rounds)}.")
    for rd in rounds:
        ev = rd["evidence"]
        for img_key in ["buy_frame", "minimap_strip"]:
            p = ROOT / ev[img_key]
            if not p.exists() or p.stat().st_size < 5_000:
                fail(f"Round {rd['round_number']} missing/corrupt {img_key}: {p}")
    ok(f"P5_EXTRACT_AND_CALIBRATE verified: {len(rounds)} rounds extracted with valid evidence packs.")

def verify_p6():
    rep_path = ROOT / "output" / "leoplayz_test" / "report.json"
    schema_path = ROOT / "schemas" / "report_schema.json"
    if not rep_path.exists():
        fail("Missing output/leoplayz_test/report.json")
    import jsonschema
    rep = json.loads(rep_path.read_text(encoding="utf-8"))
    jsonschema.validate(rep, json.loads(schema_path.read_text(encoding="utf-8")))
    clips_idx = json.loads((ROOT / "coach_clips" / "clips_index.json").read_text(encoding="utf-8"))
    valid_clip_ids = {c["clip_id"] for c in clips_idx["clips"]}
    if len(rep["rounds"]) < 4:
        fail(f"Expected >=4 rounds analyzed in report.json, found {len(rep['rounds'])}.")
    total_moments = 0
    for rd in rep["rounds"]:
        for m in rd.get("moments", []):
            total_moments += 1
            p_clip = ROOT / m["player_clip_path"]
            passed, msg = ffprobe_ok(p_clip, min_dur=1.5)
            if not passed:
                fail(f"Moment {m['moment_id']} player clip invalid: {msg}")
            if m.get("coach_clip_id") and m["coach_clip_id"] not in valid_clip_ids:
                fail(f"Moment {m['moment_id']} references unknown coach_clip_id: {m['coach_clip_id']}")
    if total_moments < 4:
        fail(f"Too few analyzed moments ({total_moments}); need thorough round breakdowns.")
    for d in rep["practice_plan"]["drills"]:
        if d["coach_clip_id"] not in valid_clip_ids:
            fail(f"Drill {d['drill_id']} references unknown coach_clip_id: {d['coach_clip_id']}")
    ok(f"P6_FULL_AGENT_COACHING verified: {len(rep['rounds'])} rounds, {total_moments} verified moments, valid drill & coach-clip links.")

def verify_p7():
    html_path = ROOT / "output" / "leoplayz_test" / "report.html"
    morning_path = ROOT / "MORNING_REPORT.md"
    if not html_path.exists() or html_path.stat().st_size < 5_000:
        fail("Missing or empty output/leoplayz_test/report.html")
    if not morning_path.exists() or morning_path.stat().st_size < 300:
        fail("Missing or empty MORNING_REPORT.md")
    res = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "verify_pipeline.py"), "--report-dir", str(ROOT / "output" / "leoplayz_test")],
        capture_output=True, text=True
    )
    if res.returncode != 0:
        fail(f"verify_pipeline.py failed:\n{res.stdout}\n{res.stderr}")
    ok("P7_BUILD_VERIFY_REPORT verified: HTML dashboard, all assets, and MORNING_REPORT.md passed.")

HANDLERS = {
    "P0_ENV_SETUP": verify_p0,
    "P1_COACH_CLIP_VAULT": verify_p1,
    "P2_CORE_TOOLKIT": verify_p2,
    "P3_REPORT_AND_VERIFY": verify_p3,
    "P4_TEST_VOD_DOWNLOAD": verify_p4,
    "P5_EXTRACT_AND_CALIBRATE": verify_p5,
    "P6_FULL_AGENT_COACHING": verify_p6,
    "P7_BUILD_VERIFY_REPORT": verify_p7,
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=sorted(HANDLERS.keys()))
    args = ap.parse_args()
    HANDLERS[args.phase]()
