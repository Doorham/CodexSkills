"""Fallback Douyin fetch through the public dtk API (/api/v1).

Used when scripts/download_douyin.py fails on the share page and the demo
endpoint: the v1 API exposes tasks plus explicit error codes, so the failure
can be told apart (rate limited / circuit open / risk control) instead of a
bare HTTP 503.

Flow: demo login -> POST /api/v1/douyin/video?url=... -> poll /api/v1/tasks/{id}
-> pick the playable URL out of the completed payload -> download with curl.

Run:  py -3 douyin_api_fallback.py '<share text or link>' --output-dir <dir>
The API host can be overridden with --api.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time

DEFAULT_API = "https://api.douyin.wtf"
DEMO_USER = "demo"
DEMO_PASS = "kelp-kelp-delta-3690"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
URL_RE = re.compile(r"^https?://[^\s\"']+$")


def curl(args, timeout=40):
    cmd = ["curl.exe", "--silent", "--show-error", "--compressed",
           "--connect-timeout", "10", "--max-time", str(timeout), *args]
    r = subprocess.run(cmd, capture_output=True, timeout=timeout + 10)
    return r.returncode, r.stdout.decode("utf-8", "ignore")


def find_play_url(obj):
    """First URL that looks like a playable mp4 / CDN video address."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, str) and URL_RE.match(o):
            low = o.lower()
            if low.endswith(".mp4") or "douyinvod" in low or "/play/" in low:
                found.append(o)

    walk(obj)
    return found[0] if found else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="share text or link")
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--api", default=DEFAULT_API)
    ap.add_argument("--demo-user", default=DEMO_USER)
    ap.add_argument("--demo-pass", default=DEMO_PASS)
    ap.add_argument("--timeout", type=int, default=90)
    args = ap.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    jar = os.path.join(args.output_dir, ".dtk-cookies.txt")

    link = re.search(r"https?://[^\s，,]+", args.target)
    if not link:
        print("no link found in input", file=sys.stderr)
        return 2

    code, body = curl(["-c", jar, "-X", "POST",
                       "-H", "Content-Type: application/json",
                       "--data", json.dumps({"username": args.demo_user,
                                             "password": args.demo_pass}),
                       f"{args.api}/api/v1/auth/login"])
    if code or '"success":true' not in body:
        print(f"login failed: curl={code} {body[:200]}", file=sys.stderr)
        return 3

    from urllib.parse import quote
    code, body = curl(["-b", jar,
                       f"{args.api}/api/v1/douyin/video?url={quote(link.group(0), safe='')}"])
    try:
        created = json.loads(body)
    except Exception:
        print(f"submit failed: {body[:200]}", file=sys.stderr)
        return 4
    task_id = (created.get("data") or {}).get("task_id")
    if not task_id:
        print(f"no task id: {body[:300]}", file=sys.stderr)
        return 4

    deadline = time.time() + args.timeout
    payload = None
    while time.time() < deadline:
        time.sleep(5)
        code, body = curl(["-b", jar, f"{args.api}/api/v1/tasks/{task_id}"])
        try:
            data = (json.loads(body).get("data") or {})
        except Exception:
            continue
        state = data.get("state")
        if state == "completed":
            payload = data
            break
        if state == "failed":
            err = data.get("error") or {}
            print(f"task failed: {err.get('code')} {err.get('message')} "
                  f"retry_after={err.get('retry_after')}", file=sys.stderr)
            return 5
    if payload is None:
        print("timed out waiting for the task", file=sys.stderr)
        return 6

    url = find_play_url(payload)
    if not url:
        print("completed but no playable url found", file=sys.stderr)
        return 7

    name = (payload.get("title") or payload.get("desc") or "douyin_video")
    name = re.sub(r"[\\/:*?\"<>|\r\n]+", " ", str(name)).strip()[:60] or "douyin_video"
    out = os.path.join(args.output_dir, name + ".mp4")
    code, _ = curl(["-L", "-A", UA, "-o", out, url], timeout=120)
    if code:
        print(f"download failed: curl={code}", file=sys.stderr)
        return 8
    print(json.dumps({"path": out, "resolver": "dtk-api-v1", "task_id": task_id},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
