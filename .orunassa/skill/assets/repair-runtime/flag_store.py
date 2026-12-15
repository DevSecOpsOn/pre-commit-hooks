#!/usr/bin/env python3
"""Flagsmith runtime gate with last-known cache and fail-closed defaults."""
from __future__ import annotations

import json
import os
import time
import urllib.request
from pathlib import Path

FLAGS = {
    "python": "openhands_python_repair",
    "go": "openhands_go_repair",
    "flutter": "openhands_flutter_repair",
    "react_native": "openhands_react_native_repair",
}
DEFAULTS = {name: False for name in [
    "openhands_repair_enabled", "openhands_auto_pr", *FLAGS.values()]}


class FlagStore:
    def __init__(self, cache_path: str | Path):
        self.cache_path = Path(cache_path)
        self.values = dict(DEFAULTS)
        self.source = "safe-default"

    def refresh(self) -> None:
        env_key = os.getenv("FLAGSMITH_ENV_KEY", "")
        if not env_key:
            self._load_cache()
            return
        base = os.getenv("FLAGSMITH_API_URL", "https://edge.api.flagsmith.com/api/v1").rstrip("/")
        request = urllib.request.Request(base + "/flags/", headers={"X-Environment-Key": env_key})
        try:
            with urllib.request.urlopen(request, timeout=8) as response:
                payload = json.load(response)
            values = {item["feature"]["name"]: bool(item["enabled"]) for item in payload}
            self.values.update({name: values.get(name, False) for name in DEFAULTS})
            self.source = "flagsmith"
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            temporary = self.cache_path.with_suffix(".tmp")
            temporary.write_text(json.dumps({"values": self.values, "saved_at": time.time()}))
            os.chmod(temporary, 0o600)
            temporary.replace(self.cache_path)
        except Exception:
            self._load_cache()

    def _load_cache(self) -> None:
        try:
            cached = json.loads(self.cache_path.read_text())["values"]
            self.values.update({name: bool(cached.get(name, False)) for name in DEFAULTS})
            self.source = "last-known-cache"
        except Exception:
            self.source = "safe-default"

    def allowed(self, profiles: list[str]) -> tuple[bool, str]:
        if not self.values["openhands_repair_enabled"]:
            return False, "openhands_repair_enabled is off"
        selected = profiles or ["unknown"]
        missing = [FLAGS.get(p, "unknown") for p in selected]
        if "unknown" in missing:
            return False, "unknown repair profile"
        disabled = [name for name in missing if not self.values[name]]
        return (False, f"profile flags off: {', '.join(disabled)}") if disabled else (True, self.source)
