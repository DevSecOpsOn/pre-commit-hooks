#!/usr/bin/env python3
"""Host-side Docker container error watcher for Orunassa OpenHands Repair.

Watches local Docker containers for non-zero exits (`docker events --filter event=die`)
and submits HMAC-signed repair requests to repaird (`http://127.0.0.1:8787/v1/repairs/intake`)
without manual copy/paste.
"""

import hashlib
import hmac
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent / ".env"
COOLDOWN_SECONDS = 300
_LAST_SEEN: dict[str, float] = {}


def load_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text().splitlines():
        line = raw.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            values[k.strip()] = v.strip()
    return values


def post_intake(webhook_url: str, secret: str, repo_path: str, commit: str, failure_log: str) -> None:
    payload = json.dumps({
        "repository": repo_path,
        "commit": commit,
        "branch": "main",
        "failure_log": failure_log[-8000:],
    }).encode("utf-8")
    ts = str(int(time.time()))
    sig = hmac.new(secret.encode("utf-8"), f"{ts}.".encode("utf-8") + payload, hashlib.sha256).hexdigest()
    req = urllib.request.Request(
        webhook_url.rstrip("/") + "/v1/repairs/intake",
        data=payload,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Orunassa-Timestamp": ts,
            "X-Orunassa-Signature": f"sha256={sig}",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        print(f"[watcher] intake response ({resp.status}): {resp.read().decode('utf-8', 'replace')}")


def main() -> int:
    env = load_env(ENV_PATH)
    trigger_mode = env.get("REPAIR_TRIGGER_MODE", os.getenv("REPAIR_TRIGGER_MODE", "both")).strip().lower()
    if trigger_mode == "gha":
        print("[watcher] REPAIR_TRIGGER_MODE=gha; local Docker watcher disabled.")
        return 0
    secret = env.get("REPAIR_WEBHOOK_SECRET", os.getenv("REPAIR_WEBHOOK_SECRET", ""))
    repo_path = env.get("REPO_HOST_PATH", os.getenv("REPO_HOST_PATH", ""))
    webhook_url = os.getenv("REPAIR_LOCAL_URL", "http://127.0.0.1:8787")

    if not secret or not repo_path:
        print("ERROR: REPAIR_WEBHOOK_SECRET and REPO_HOST_PATH must be set in .env", file=sys.stderr)
        return 1

    commit = subprocess.check_output(["git", "-C", repo_path, "rev-parse", "HEAD"], text=True).strip()
    print(f"[watcher] watching Docker container exits for repo={repo_path} -> {webhook_url}")

    proc = subprocess.Popen(
        ["docker", "events", "--filter", "type=container", "--filter", "event=die", "--format", "{{json .}}"],
        stdout=subprocess.PIPE,
        text=True,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
            attrs = event.get("Actor", {}).get("Attributes", {})
            exit_code = int(attrs.get("exitCode", "0"))
            name = attrs.get("name", event.get("id", "unknown"))
            if exit_code == 0 or name.startswith("orunassa-repair-"):
                continue
            now = time.time()
            if now - _LAST_SEEN.get(name, 0) < COOLDOWN_SECONDS:
                continue
            _LAST_SEEN[name] = now
            logs = subprocess.run(
                ["docker", "logs", "--tail", "80", name],
                capture_output=True,
                text=True,
                timeout=10,
            )
            failure_log = f"Container {name} exited with code {exit_code}\n{logs.stdout}\n{logs.stderr}"
            print(f"[watcher] detected failure in {name} (exit={exit_code}); dispatching to repaird...")
            post_intake(webhook_url, secret, repo_path, commit, failure_log)
        except Exception as exc:
            print(f"[watcher] error handling event: {exc}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
