#!/usr/bin/env python3
"""Run canonical/fallback verification and optionally trigger a signed repair."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from repair_common import verify


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default=".")
    parser.add_argument("--profile", default="")
    parser.add_argument("--trigger", action="store_true")
    args = parser.parse_args()
    result = verify(Path(args.repo).resolve(), args.profile or None)
    print(json.dumps({k: v for k, v in result.to_dict().items() if k != "log"}, indent=2))
    if result.status == "FAIL" and args.trigger:
        try:
            repository = subprocess.check_output(["git", "remote", "get-url", "origin"], cwd=args.repo, text=True).strip()
            commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.repo, text=True).strip()
            with tempfile.TemporaryDirectory(prefix="orunassa-verify-") as temp_dir:
                log_path = Path(temp_dir) / "verification.log"
                log_path.write_text(result.log)
                subprocess.run([sys.executable, str(Path(__file__).with_name("ci_trigger.py")),
                                "--repository", repository, "--commit", commit,
                                "--profile", args.profile, "--log-file", str(log_path)], check=True)
        except (subprocess.CalledProcessError, OSError) as exc:
            print(f"ERROR: could not submit repair intake: {exc}; verify Git origin/HEAD and repair webhook configuration", file=sys.stderr)
            return 2
    return 0 if result.status == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
