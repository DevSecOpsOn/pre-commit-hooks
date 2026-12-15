#!/usr/bin/env python3
"""Signed HTTP intake + single-worker SQLite queue for autonomous repairs."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from inngest_emit import emit
from repair_common import fingerprint, redact
from repair_controller import RepairController, RepairRequest


class RepairDaemon:
    def __init__(self, database: str):
        Path(database).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(database, check_same_thread=False)
        self.lock = threading.Lock()
        with self.db:
            self.db.execute("""CREATE TABLE IF NOT EXISTS jobs(
                repair_id TEXT PRIMARY KEY, fingerprint TEXT UNIQUE, status TEXT,
                payload TEXT, created_at REAL, updated_at REAL, result TEXT)""")
            self.db.execute("UPDATE jobs SET status='blocked', result=? WHERE status='running'",
                            (json.dumps({"reason": "interrupted by daemon restart"}),))
        os.chmod(database, 0o600)
        threading.Thread(target=self._worker, daemon=True).start()

    def submit(self, payload: dict, execute: bool) -> tuple[int, dict]:
        request = RepairRequest.load(payload)
        request.log = redact(request.log)
        mark = fingerprint(request.repository, request.commit, request.log)
        now = time.time()
        dispatch = not execute and os.getenv("INNGEST_REPAIR_MODE", "direct") == "dispatch"
        with self.lock, self.db:
            try:
                self.db.execute("INSERT INTO jobs VALUES (?,?,?,?,?,?,?)",
                                (request.repair_id, mark, "dispatching" if dispatch else "queued",
                                 json.dumps(request.__dict__), now, now, None))
            except sqlite3.IntegrityError:
                return 409, {"status": "duplicate", "fingerprint": mark}
        if dispatch:
            self._status(request.repair_id, "dispatched")
            ok, detail = emit("build.repair.requested", {
                "repair_id": request.repair_id, "repository": request.repository,
                "commit": request.commit, "profile": request.profile, "fingerprint": mark,
                "log": request.log, "source": request.source,
                "base_branch": request.base_branch, "pr_number": request.pr_number,
                "execute_url": os.getenv("REPAIR_PUBLIC_EXECUTE_URL", "")})
            if not ok:
                self._status(request.repair_id, "blocked", {"reason": detail})
                return 502, {"status": "blocked", "reason": "Inngest dispatch failed"}
            return 202, {"status": "dispatched", "repair_id": request.repair_id}
        return 202, {"status": "queued", "repair_id": request.repair_id}

    def _status(self, repair_id: str, status: str, result: dict | None = None) -> None:
        with self.lock, self.db:
            self.db.execute("UPDATE jobs SET status=?, updated_at=?, result=? WHERE repair_id=?",
                            (status, time.time(), json.dumps(result) if result else None, repair_id))

    def _worker(self) -> None:
        while True:
            with self.lock:
                row = self.db.execute("SELECT repair_id,payload FROM jobs WHERE status='queued' ORDER BY created_at LIMIT 1").fetchone()
                if row:
                    self.db.execute("UPDATE jobs SET status='running',updated_at=? WHERE repair_id=?", (time.time(), row[0]))
                    self.db.commit()
            if not row:
                time.sleep(1)
                continue
            try:
                result = RepairController().execute(RepairRequest.load(json.loads(row[1])))
                self._status(row[0], "completed" if result["status"].startswith("COMPLETED") else "blocked", result)
            except Exception as exc:
                self._status(row[0], "blocked", {"reason": redact(str(exc))})


def authorized(raw: bytes, headers) -> bool:
    secret = os.getenv("REPAIR_WEBHOOK_SECRET", "").encode()
    timestamp = headers.get("X-Orunassa-Timestamp", "")
    signature = headers.get("X-Orunassa-Signature", "")
    if not secret or not timestamp.isdigit() or abs(time.time() - int(timestamp)) > 300:
        return False
    expected = hmac.new(secret, timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def serve() -> None:
    daemon = RepairDaemon(os.getenv("REPAIR_DATABASE", "/var/lib/orunassa/repairs.db"))

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                self._json(200, {"status": "ok"})
            else:
                self._json(404, {"error": "not found"})

        def do_POST(self):
            if self.path not in {"/v1/repairs", "/v1/repairs/execute"}:
                return self._json(404, {"error": "not found"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > 256_000:
                    return self._json(413, {"error": "invalid body size"})
                raw = self.rfile.read(length)
                if not authorized(raw, self.headers):
                    return self._json(401, {"error": "unauthorized"})
                code, body = daemon.submit(json.loads(raw), self.path.endswith("/execute"))
                self._json(code, body)
            except (ValueError, json.JSONDecodeError) as exc:
                self._json(400, {"error": str(exc)})
            except Exception:
                self._json(500, {"error": "internal error"})

        def _json(self, code: int, body: dict) -> None:
            raw = json.dumps(body).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def log_message(self, fmt, *args):
            print(f"repaird {self.client_address[0]} {fmt % args}")

    ThreadingHTTPServer(("0.0.0.0", 8787), Handler).serve_forever()


if __name__ == "__main__":
    serve()
