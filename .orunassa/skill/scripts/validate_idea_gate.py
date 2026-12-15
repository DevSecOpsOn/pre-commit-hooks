#!/usr/bin/env python3
"""Validate the pre-Wave-0 MiroFish idea-validation gate.

This checks evidence and decision artifacts; it does not judge whether the
simulation is correct and never treats a simulation as market proof.
"""
import argparse
import re
import sys
from pathlib import Path

VALIDATION_HEADINGS = [
    "## Evidence and simulation boundary",
    "## Target users and problem",
    "## Value proposition and differentiation",
    "## User/customer acquisition",
    "## Monetization and pricing",
    "## MVP scope and acceptance criteria",
    "## Conflicts, risks, and unknowns",
    "## Real-world experiments",
]


def field(body, name):
    match = re.search(rf"(?im)^{re.escape(name)}:\s*(.+?)\s*$", body)
    return match.group(1).strip() if match else ""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", default=".", help="project root")
    args = parser.parse_args()
    root = Path(args.project).resolve()
    validation = root / "docs" / "validation"
    run_path = validation / "MIROFISH-RUN.md"
    decisions_path = validation / "IDEA-DECISIONS.md"
    errors = []

    for path in (run_path, decisions_path):
        if not path.is_file() or path.stat().st_size == 0:
            errors.append(f"missing or empty: {path.relative_to(root)}")
    if errors:
        print("IDEA GATE CLOSED")
        print("\n".join(f"- {error}" for error in errors))
        return 1

    run = run_path.read_text(encoding="utf-8")
    decisions = decisions_path.read_text(encoding="utf-8")
    run_status = field(run, "Status").upper()
    gate = field(decisions, "Gate").upper()

    if run_status not in {"COMPLETED", "NOT-RUN", "BYPASSED"}:
        errors.append("MIROFISH-RUN.md Status must be COMPLETED, NOT-RUN, or BYPASSED")
    if gate not in {"GO", "REVISE", "STOP", "BYPASSED"}:
        errors.append("IDEA-DECISIONS.md Gate must be GO, REVISE, STOP, or BYPASSED")

    if run_status == "COMPLETED":
        for name in ("Timestamp", "Source", "Version/commit", "Instance", "Limitations"):
            if not field(run, name):
                errors.append(f"MIROFISH-RUN.md missing field: {name}")
        raw_report = field(run, "Raw report")
        if not raw_report:
            errors.append("COMPLETED run missing Raw report")
        elif not (root / raw_report).is_file():
            errors.append(f"raw report not found: {raw_report}")
        findings_path = validation / "VALIDATION.md"
        if not findings_path.is_file():
            errors.append("missing: docs/validation/VALIDATION.md")
        else:
            findings = findings_path.read_text(encoding="utf-8")
            for heading in VALIDATION_HEADINGS:
                if heading not in findings:
                    errors.append(f"VALIDATION.md missing heading: {heading}")
        if not re.search(r"(?im)^\|\s*V\d+\s*\|", decisions):
            errors.append("IDEA-DECISIONS.md needs at least one V<n> decision row")
        if gate != "GO":
            errors.append(f"COMPLETED run requires Gate: GO to proceed (found {gate or 'missing'})")
    elif run_status == "BYPASSED" or gate == "BYPASSED":
        if run_status != "BYPASSED" or gate != "BYPASSED":
            errors.append("bypass requires both Status: BYPASSED and Gate: BYPASSED")
        for body, name, path in ((run, "User approval", run_path),
                                 (run, "Reason", run_path),
                                 (decisions, "User approval", decisions_path)):
            if not field(body, name):
                errors.append(f"{path.name} missing bypass field: {name}")
    else:
        errors.append(f"gate is closed: run={run_status or 'missing'}, gate={gate or 'missing'}")

    if errors:
        print("IDEA GATE CLOSED")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print(f"IDEA GATE OPEN — {gate}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
