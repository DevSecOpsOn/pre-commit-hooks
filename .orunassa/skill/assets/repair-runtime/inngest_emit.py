#!/usr/bin/env python3
"""Emit registered events to an existing Inngest server; never provision one."""
from __future__ import annotations

import json
import os
import urllib.request


def emit(name: str, data: dict) -> tuple[bool, str]:
    if name not in {"build.repair.requested", "repair.started", "repair.completed", "repair.blocked"}:
        raise ValueError("unregistered repair event")
    key = os.getenv("INNGEST_EVENT_KEY", "")
    if not key:
        return False, "NOT-RUN: INNGEST_EVENT_KEY unset"
    base = os.getenv("INNGEST_EVENT_URL")
    if not base:
        root = os.getenv("INNGEST_BASE_URL")
        if not root:
            return False, "NOT-RUN: Inngest endpoint unset"
        base = root.rstrip("/") + "/e/" + key
    body = json.dumps({"name": name, "data": data}).encode()
    try:
        request = urllib.request.Request(base, data=body, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(request, timeout=10) as response:
            return 200 <= response.status < 300, f"HTTP {response.status}"
    except Exception as exc:
        return False, f"{type(exc).__name__}: {exc}"
