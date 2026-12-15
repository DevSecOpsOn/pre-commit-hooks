#!/usr/bin/env python3
"""Shared, stdlib-only primitives for governed repair runs."""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

MAX_LOG_CHARS = 200_000
SECRET_NAME = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|DSN|SIGNING)", re.I)


def redact(text: str) -> str:
    result = text or ""
    for name, value in os.environ.items():
        if SECRET_NAME.search(name) and value and len(value) >= 6:
            result = result.replace(value, "[REDACTED]")
    result = re.sub(r"(?i)(https?://[^\s/:]+:)[^\s/@]+@", r"\1[REDACTED]@", result)
    return result[-MAX_LOG_CHARS:]


def run(command: list[str] | str, cwd: Path | None = None, timeout: int = 2700,
        shell: bool = False, with_secrets: bool = False) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    if not with_secrets:
        environment = {name: value for name, value in environment.items() if not SECRET_NAME.search(name)}
    return subprocess.run(
        command, cwd=str(cwd) if cwd else None, shell=shell, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
        env=environment, executable=(shutil.which("bash") or "/bin/bash") if shell else None,
    )


def detect_profiles(repo: Path) -> list[str]:
    profiles: list[str] = []
    if list(repo.glob("**/go.mod")):
        profiles.append("go")
    if list(repo.glob("**/pyproject.toml")) or list(repo.glob("**/requirements*.txt")):
        profiles.append("python")
    if list(repo.glob("**/pubspec.yaml")):
        profiles.append("flutter")
    if (repo / "package.json").exists() and (
        (repo / "app.json").exists() or (repo / "app.config.js").exists()
        or list(repo.glob("**/react-native.config.js"))
        or '"react-native"' in (repo / "package.json").read_text(errors="ignore")
    ):
        profiles.append("react_native")
    return profiles


def fallback_command(profile: str) -> str:
    commands = {
        "python": "python3 -m compileall -q . && python3 -m pytest -q",
        "go": "go test ./... && go vet ./... && go build ./...",
        "flutter": "flutter pub get && flutter analyze && flutter test && flutter build apk --debug",
        "react_native": "npm ci && npx tsc --noEmit && npm test -- --runInBand",
    }
    return commands[profile]


@dataclass
class Verification:
    status: str
    command: str
    exit_code: int
    log: str
    profiles: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


def verify(repo: Path, profile: str | None = None, timeout: int = 2700) -> Verification:
    profiles = detect_profiles(repo)
    canonical = repo / "scripts" / "verify.sh"
    if canonical.is_file():
        command = "bash scripts/verify.sh"
    else:
        selected = profile or (profiles[0] if profiles else "")
        if not selected:
            return Verification("BLOCKED", "", 64, "No scripts/verify.sh or supported stack detected", [])
        if selected not in profiles:
            return Verification("BLOCKED", "", 64, f"Profile {selected} not detected", profiles)
        command = fallback_command(selected)
    try:
        result = run(command, repo, timeout, shell=True)
        log = redact(result.stdout)
        return Verification("PASS" if result.returncode == 0 else "FAIL", command,
                            result.returncode, log, profiles)
    except subprocess.TimeoutExpired as exc:
        return Verification("FAIL", command, 124, redact(str(exc)), profiles)


def normalize_failure(log: str) -> str:
    text = log.lower()
    text = re.sub(r"[0-9a-f]{8,40}", "<hex>", text)
    text = re.sub(r"(?:/[\w.@+-]+)+", "<path>", text)
    text = re.sub(r"\b\d+\b", "<n>", text)
    lines = [line.strip() for line in text.splitlines() if re.search(
        r"error|failed|failure|exception|traceback|cannot|undefined|not found", line)]
    return "\n".join(lines[-20:])[:8000]


def fingerprint(repository: str, commit: str, log: str) -> str:
    raw = f"{repository}\0{commit}\0{normalize_failure(log)}".encode()
    return hashlib.sha256(raw).hexdigest()[:20]
