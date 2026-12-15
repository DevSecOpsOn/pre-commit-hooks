#!/usr/bin/env python3
"""Create protected local configuration and optionally install CI intake files."""
import argparse
import os
import secrets
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", help="optional existing repository for CI intake installation")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    env = here / ".env"
    if not env.exists():
        text = (here / ".env.example").read_text()
        text = text.replace("replace_with_long_random_value", secrets.token_urlsafe(36), 1)
        text = text.replace("replace_with_long_random_value", secrets.token_urlsafe(36), 1)
        env.write_text(text)
        os.chmod(env, 0o600)
        print(f"Created {env}; set OPENHANDS_SERVER_URL, its matching OH_SESSION_API_KEYS_0, LLM_API_KEY, FLAGSMITH_ENV_KEY, and optional GH_TOKEN")
    else:
        print(f"Kept existing {env}")
    (here / "workspace").mkdir(exist_ok=True)
    if args.repo:
        repo = Path(args.repo).resolve()
        target = repo / ".orunassa"
        target.mkdir(exist_ok=True)
        shutil.copy2(here / "ci_trigger.py", target / "ci_trigger.py")
        workflow = repo / ".github" / "workflows" / "orunassa-repair.yml"
        workflow.parent.mkdir(parents=True, exist_ok=True)
        source = here / "ci" / "github-actions-repair.yml"
        if workflow.exists():
            if workflow.read_bytes() != source.read_bytes():
                raise SystemExit(f"Refusing to overwrite different existing file: {workflow}")
            print(f"Kept identical existing {workflow}")
        else:
            shutil.copy2(source, workflow)
            print(f"Installed CI intake in {repo}")
        if not (repo / "scripts" / "verify.sh").is_file():
            print("ACTION REQUIRED: create scripts/verify.sh with the repository's real checks")


if __name__ == "__main__":
    main()
