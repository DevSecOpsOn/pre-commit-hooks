#!/usr/bin/env python3
"""Send a signed CI failure to repaird without printing secrets or full logs."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import time
import urllib.request
from pathlib import Path


def post_repair(payload: dict) -> dict:
    """Sign and submit one bounded payload; never print credentials or logs."""
    raw = json.dumps(payload).encode()
    timestamp = str(int(time.time()))
    secret = os.environ["REPAIR_WEBHOOK_SECRET"].encode()
    signature = hmac.new(secret, timestamp.encode() + b"." + raw, hashlib.sha256).hexdigest()
    endpoint = os.environ["REPAIR_WEBHOOK_URL"].rstrip("/") + "/v1/repairs"
    request = urllib.request.Request(endpoint, data=raw, method="POST", headers={
        "Content-Type": "application/json", "X-Orunassa-Timestamp": timestamp,
        "X-Orunassa-Signature": signature})
    with urllib.request.urlopen(request, timeout=20) as response:
        body = response.read().decode()
    print(body)
    return json.loads(body)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, help="clone URL, not owner/name")
    parser.add_argument("--commit", required=True)
    parser.add_argument("--profile", default="")
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()
    post_repair({"repository": args.repository, "commit": args.commit,
                 "profile": args.profile, "source": "ci",
                 "log": Path(args.log_file).read_text(errors="replace")[-200000:]})


if __name__ == "__main__":
    main()
