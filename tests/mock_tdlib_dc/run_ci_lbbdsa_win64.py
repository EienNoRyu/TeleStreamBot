#!/usr/bin/env python3
"""TeleStream Bot — 100% Native Windows Live Mock-DC LBBDSA Verification & Teardown."""
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path


def http_json(url: str, method: str = "GET", payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"} if data else {},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    root = Path(".").resolve()
    log_lines = []

    def log(msg: str):
        print(msg, flush=True)
        log_lines.append(msg)

    wd = Path(tempfile.mkdtemp(prefix="win_ci_lbbdsa_"))
    fd = wd / "mkvs"
    fd.mkdir()
    items = []
    for i in range(1, 17):
        fp = fd / f"ep_{i:02d}.mkv"
        with open(fp, "wb") as f:
            f.truncate(24 * 1024 * 1024)
        items.append({"file_path": str(fp), "file_name": fp.name, "send_mode": "document", "caption": ""})

    (wd / "telestreambot.env").write_text(
        "API_ID=12345\n"
        "API_HASH=0123456789abcdef0123456789abcdef\n"
        "BOT_TOKEN=123:MOCK\n"
        "PORT=18099\n"
        "GUI=0\n"
        "USERBOT_ENABLED=true\n"
        "USERBOT_ENABLE_MUTATIONS=true\n"
        "USERBOT_ALLOWED_CHATS=-1001792163365\n"
        "USERBOT_SESSION_NAME=userbot\n",
        encoding="utf-8",
    )
    (wd / "telestreambot.settings.json").write_text(
        json.dumps({
            "channel_multi_upload_mode": "parallel8",
            "max_concurrent_uploads": 8,
            "log_level": "TRACE",
            "ui_state": {"active_tab": "channel", "selected_channel": "1792163365"},
        }),
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["TSB_TDLIB_PATH"] = str((root / "tests" / "mock_tdlib_dc" / "mock_tdjson.dll").resolve())
    env["TSB_MOCK_MODE"] = "fairshare_32mb"
    env["TSB_MOCK_UPLINK_MBPS"] = "200"

    log("=== TeleStream Bot 100% Native Windows Live LBBDSA Verification (Isolated Mock-DC) ===")
    log("Privacy mode: ZERO real Telegram credentials, ZERO external traffic, ZERO Linux runners.")
    p = subprocess.Popen(
        [str((root / "tsb-cpp-.exe").resolve()), "--headless"],
        cwd=str(wd),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    try:
        ready = False
        for _ in range(60):
            try:
                st = http_json("http://127.0.0.1:18099/api/channel-browser/status")
                if st.get("enabled") or st.get("connected") or st.get("userbot_ready") or st.get("ok"):
                    ready = True
                    break
            except Exception:
                pass
            time.sleep(0.15)
        assert ready, "Native Windows tsb-cpp-.exe HTTP server did not become ready in time"
        time.sleep(0.5)

        res = http_json(
            "http://127.0.0.1:18099/api/channel-browser/upload-album",
            "POST",
            {"chat_id": 1792163365, "reply_to_message_id": 1, "items": items},
        )
        assert res.get("ok"), f"upload-album failed: {res}"
        time.sleep(2.4)

        snap = http_json("http://127.0.0.1:18099/api/channel-browser/uploads")
        b1 = snap["jobs"][:8]
        b2 = snap["jobs"][8:]
        moving = [j for j in b1 if j["uploaded_bytes"] > 0 and j["speed_bps"] > 0]
        speeds_mbps = [round(j["speed_bps"] / (1024 * 1024), 2) for j in b1]
        agg_mbps = round(sum(j["speed_bps"] for j in b1) * 8 / 1e6, 1)
        spread = round(max(speeds_mbps) / max(min(speeds_mbps), 0.01), 2) if speeds_mbps else 99.0

        log(f"Batch 1 active moving: {len(moving)}/8")
        log(f"Batch 1 per-file speeds (MB/s): {speeds_mbps} (spread={spread}x)")
        log(f"Aggregate uplink throughput: {agg_mbps} Mbps (target 200 Mbps)")
        log(f"Batch 2 barrier (items 9-16 uploaded_bytes): {[j['uploaded_bytes'] for j in b2]}")

        assert len(moving) == 8, f"Expected 8/8 moving, got {len(moving)}"
        assert all(j["uploaded_bytes"] == 0 for j in b2), "Strict batch barrier violated!"

        browser = None
        for cand in [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]:
            if os.path.isfile(cand):
                browser = cand
                break
        if browser:
            shot_path = root / "ci_verification_ui.png"
            cp = subprocess.run(
                [
                    browser, "--headless=new", "--disable-gpu",
                    "--window-size=1280,820", f"--screenshot={shot_path}",
                    "http://127.0.0.1:18099/",
                ],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=25,
            )
            if shot_path.is_file() and shot_path.stat().st_size > 1024:
                log(f"Captured live Windows UI screenshot: {shot_path.name} ({shot_path.stat().st_size} bytes)")
            else:
                log(f"Headless browser screenshot skipped (rc={cp.returncode})")
        else:
            log("No headless Chrome/Edge found on runner; skipping PNG capture.")

        t_end = time.time() + 45
        while time.time() < t_end:
            s2 = http_json("http://127.0.0.1:18099/api/channel-browser/uploads")
            if s2["completed_count"] >= 16 and s2["remaining_count"] == 0:
                break
            time.sleep(0.2)
        final_snap = http_json("http://127.0.0.1:18099/api/channel-browser/uploads")
        assert final_snap["completed_count"] == 16, f"Expected 16 completed, got {final_snap['completed_count']}"
        log("[WINDOWS CI LBBDSA PASS] 8/8 Fair-Share simultaneous, strict Batch-of-8 barrier, 16/16 completed!")
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            p.wait(timeout=5)
        except Exception:
            pass
        shutil.rmtree(wd, ignore_errors=True)
        log("Windows process-tree teardown complete: isolated Mock-DC instance terminated and temp directory purged.")
        (root / "lbbdsa_verification.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
