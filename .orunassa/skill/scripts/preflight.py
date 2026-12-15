#!/usr/bin/env python3
"""Environment doctor — run at intake, BEFORE spawning any agent.

Usage: python3 preflight.py [--components backend,flutter,rn] [--json]

Checks for the toolchains each component needs and prints GO / DEGRADED /
NO-GO per component. DEGRADED means the agent can produce code but local
verification will be limited (recorded as a gap, not a failure). Exit 0
unless every requested component is NO-GO.
"""
import argparse
import json
import shutil
import subprocess
import sys

CHECKS = {
    "backend": {
        "required": [],
        "any_of_go": ["go"],
        "any_of_py": ["python3"],
        "recommended": ["docker"],
    },
    "flutter": {
        "required": [],
        "any_of_sdk": ["flutter", "dart"],
        "recommended": ["java"],
    },
    "rn": {
        "required": ["node"],
        "recommended": ["java", "watchman"],
    },
    "infra": {
        "required": ["docker"],
        "recommended": [],
    },
    "k8s": {
        "required": ["docker"],
        "any_of_cluster": ["k3d", "vcluster"],
        "recommended": ["helm", "helmfile", "kubectl"],
    },
    "web": {
        "required": ["node"],
        "recommended": [],
    },
    "repair": {
        "required": ["python3", "git"],
        "recommended": ["docker", "gh"],
    },
}


def have(cmd):
    return shutil.which(cmd) is not None


def version(cmd, flag="--version"):
    try:
        out = subprocess.run([cmd, flag], capture_output=True, text=True, timeout=10)
        return (out.stdout or out.stderr).strip().splitlines()[0][:80]
    except Exception:
        return None


def check_component(name, spec):
    missing_req = [c for c in spec.get("required", []) if not have(c)]
    notes = []
    if missing_req:
        return "NO-GO", [f"missing required: {', '.join(missing_req)}"]
    for key, cmds in spec.items():
        if not key.startswith("any_of"):
            continue
        if not any(have(c) for c in cmds):
            if name == "backend" and key == "any_of_go":
                continue  # python fallback checked separately
            if name == "backend" and key == "any_of_py":
                if have("go"):
                    continue
                notes.append("neither go nor python3 found")
                return "NO-GO", notes
            notes.append(f"none of {cmds} found")
            return ("DEGRADED" if name in ("flutter", "k8s") else "NO-GO"), notes + [
                "code can be produced; local build verification unavailable"
            ]
    missing_rec = [c for c in spec.get("recommended", []) if not have(c)]
    if missing_rec:
        notes.append(f"missing recommended: {', '.join(missing_rec)}")
        return "DEGRADED", notes
    return "GO", notes


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--components", default="backend,flutter,infra")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv[1:])

    results = {}
    for comp in [c.strip() for c in args.components.split(",") if c.strip()]:
        spec = CHECKS.get(comp)
        if not spec:
            results[comp] = {"status": "NO-GO", "notes": ["unknown component"]}
            continue
        status, notes = check_component(comp, spec)
        results[comp] = {"status": status, "notes": notes}

    tool_versions = {}
    for cmd in ("docker", "go", "python3", "flutter", "dart", "node", "java",
                "helm", "helmfile", "kubectl", "k3d", "vcluster", "gh"):
        if have(cmd):
            tool_versions[cmd] = version(cmd)

    if args.json:
        print(json.dumps({"components": results, "tools": tool_versions}, indent=2))
    else:
        print("Preflight (run before spawning agents):")
        for comp, r in results.items():
            print(f"  {comp:10s} {r['status']}" + (f" — {'; '.join(r['notes'])}" if r["notes"] else ""))
        if tool_versions:
            print("Detected: " + "; ".join(f"{k}={v}" for k, v in tool_versions.items()))
        print("Action: DEGRADED → agent proceeds, verification gap recorded upfront; "
              "NO-GO → do not spawn that component's agent; record in STATUS.md Remaining.")

    return 1 if all(r["status"] == "NO-GO" for r in results.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
