#!/usr/bin/env python3
"""Generate CHANGELOG.md entry and docs/RUN-REPORT.md from agent reports.

Usage:
  python3 report.py --repo <repo_root> --app <name> \
      --reports <report1.txt> [report2.txt ...] [--guardrails <file>]

Each agent report must use the strict format:
  AGENT: <role that executed the work>
  STATUS: ...
  FILES: ...
  CHOICES: ...
  VERIFY: ...
  TASKS:
  - <task title> | by <agent role> | <what was done> | duration <MMm>
  GAPS: ...
  NEXT: ...
  REPORT END

TASKS is the per-task attribution ledger: every task/milestone the agent
executed, with who performed it and its wall-clock duration.

The script never invents content: it only merges what reports contain.
Missing fields are rendered as "(not reported)".
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

FIELDS = ["AGENT", "STATUS", "FILES", "CHOICES", "VERIFY", "TASKS", "GAPS", "NEXT"]


def parse_report(text: str) -> dict:
    out = {f: "" for f in FIELDS}
    current = None
    for ln in text.splitlines():
        if ln.strip() == "REPORT END":
            break
        m = re.match(r"^([A-Z]+):\s*(.*)$", ln)
        if m and m.group(1) in FIELDS:
            current = m.group(1)
            out[current] = m.group(2).strip()
        elif current:
            out[current] += ("\n" if out[current] else "") + ln.rstrip()
    return out


def bullets(field_text: str, prefix: str) -> list[str]:
    items = []
    for ln in field_text.splitlines():
        ln = ln.strip().lstrip("-•* ").strip()
        if ln and ln.lower() not in {"none", "n/a", "-"}:
            items.append(f"{prefix}{ln}")
    return items


def main(argv) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--app", required=True)
    ap.add_argument("--reports", nargs="+", required=True)
    ap.add_argument("--guardrails", default=None)
    ap.add_argument("--amend-last", action="store_true",
                    help="replace the most recent CHANGELOG entry instead of adding a new one "
                         "(use for iterative continuation runs)")
    ap.add_argument("--resolve", action="append", default=[], metavar="TEXT",
                    help="substring of a Remaining item closed this run; repeatable. "
                         "Matching items are dropped from docs/STATUS.md Remaining.")
    ap.add_argument("--spotcheck", action="append", default=[],
                    metavar="AGENT:TOTAL:REPRODUCED",
                    help="orchestrator spot-check outcome per agent; repeatable. "
                         "Accuracy = reproduced/total, rendered in RUN-REPORT and "
                         "accumulated in docs/STATUS.md.")
    args = ap.parse_args(argv[1:])

    repo = Path(args.repo)
    reports = []
    for rp in args.reports:
        p = Path(rp)
        name = p.stem
        reports.append((name, parse_report(p.read_text(encoding="utf-8"))))

    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    date = ts.split()[0]

    comp_lines, verify_lines, gaps, nexts, statuses = [], [], [], [], []
    task_rows = []
    for name, r in reports:
        status = r["STATUS"] or "(not reported)"
        statuses.append(status)
        agent = r["AGENT"] or name
        comp_lines.append(
            f"- **{name}** (executed by {agent}) — {status}: {r['FILES'] or '(files not reported)'}")
        for ln in (r["TASKS"] or "").splitlines():
            ln = ln.strip().lstrip("-•* ").strip()
            if not ln:
                continue
            parts = [x.strip() for x in ln.split("|")]
            title = parts[0]
            who = next((x[3:].strip() for x in parts[1:] if x.lower().startswith("by ")), agent)
            desc = next((x for x in parts[1:]
                         if not x.lower().startswith(("by ", "duration "))), "(not described)")
            dur = next((x[9:].strip() for x in parts[1:]
                        if x.lower().startswith("duration ")), "(not timed)")
            task_rows.append(f"| {title} | {who} | {desc} | {dur} |")
        if not (r["TASKS"] or "").strip():
            task_rows.append(f"| (tasks not itemized) | {agent} | — | — |")
        for ln in (r["VERIFY"] or "(not reported)").splitlines():
            if ln.strip():
                verify_lines.append(f"- [{name}] {ln.strip()}")
        gaps += bullets(r["GAPS"], f"[{name}] ")
        nexts += bullets(r["NEXT"], f"[{name}] ")

    if args.guardrails:
        guard = Path(args.guardrails).read_text(encoding="utf-8").strip()
    else:
        guard = "(guardrail checklist not provided — orchestrator must run references/guardrails.md)"

    overall = "DONE" if all(s == "DONE" for s in statuses) else "PARTIAL"
    dedupe = lambda xs: list(dict.fromkeys(xs)) or ["- none reported"]

    acc_lines, acc_status = [], []
    for sc in args.spotcheck:
        try:
            ag, tot, rep = sc.rsplit(":", 2)
            pct = round(100 * int(rep) / max(1, int(tot)))
            flag = " ⚠️ below 90% — narrow future briefs" if pct < 90 else ""
            acc_lines.append(f"| {ag} | {rep}/{tot} | {pct}% |{flag}")
            acc_status.append(f"- ({date}) {ag}: {rep}/{tot} = {pct}%")
        except ValueError:
            pass
    acc_table = ("| Agent | Claims reproduced | Accuracy |\n|---|---|---|\n"
                 + "\n".join(acc_lines)) if acc_lines else "(no spot-checks recorded)"

    report_md = f"""# Run Report — {args.app}
Run: {ts} | Orchestrator skill: orunassa-agent-swarm | Overall: {overall}

## What was built
{chr(10).join(comp_lines)}

## Task ledger (who did what)
| Task | Executed by | Description | Duration |
|---|---|---|---|
{chr(10).join(task_rows) or '| — | — | — | — |'}

## Verification evidence
{chr(10).join(verify_lines) or '- (no verification reported)'}

## Agent accuracy (orchestrator spot-checks)
{acc_table}

## Security & compliance
{guard}

## Gaps to functional MVP
{chr(10).join('- ' + g for g in dedupe(gaps))}

## Next steps (ordered)
{chr(10).join(f'{i}. {n}' for i, n in enumerate(dedupe(nexts)[:10], 1))}

## Cloud-swap readiness
See ARCHITECTURE.md mapping table (OSS component → provider swap seam).

## Token-efficiency notes
Agent reports consumed: {sum(len(Path(r).read_text().splitlines()) for r in args.reports)} lines total.
"""

    docs = repo / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    (docs / "RUN-REPORT.md").write_text(report_md, encoding="utf-8")

    # --- docs/STATUS.md: the persistent source of truth for work tracking ---
    # Sections: Implemented / Remaining / Next steps. Carries state forward
    # across runs; continuation runs read it first (see SKILL.md §4b).
    status_path = docs / "STATUS.md"
    prev_implemented, prev_remaining, prev_acc = [], [], []
    if status_path.exists():
        section = None
        for ln in status_path.read_text(encoding="utf-8").splitlines():
            low = ln.strip().lower()
            if low.startswith("## implemented"):
                section = "impl"
            elif low.startswith("## remaining"):
                section = "rem"
            elif low.startswith("## agent accuracy"):
                section = "acc"
            elif ln.strip().startswith("- ") and section == "acc":
                prev_acc.append(ln.strip())
            elif low.startswith("## "):
                section = None
            elif ln.strip().startswith("- ") and section == "impl":
                prev_implemented.append(ln.strip())
            elif ln.strip().startswith("- ") and section == "rem":
                prev_remaining.append(ln.strip())

    def resolved(item: str) -> bool:
        return any(r.lower() in item.lower() for r in args.resolve)

    implemented = prev_implemented + [f"- ({date}) {name}: {r['FILES'] or 'updated'}"
                                      for name, r in reports]
    gap_items = ["- " + x for x in dict.fromkeys(gaps)]
    remaining = [g for g in dict.fromkeys(prev_remaining + gap_items)
                 if not resolved(g)]
    next_items = list(dict.fromkeys(nexts))[:10]
    next_steps = [f"- {n}" for n in next_items]

    acc_section = chr(10).join(acc_status + prev_acc) or '- none recorded yet'
    status_md = f"""# Project Status — {args.app}
Source of truth for work tracking. Updated every run by scripts/report.py — never edit by hand; close items with --resolve.
Last run: {ts} | Overall: {overall}

## Implemented
{chr(10).join(implemented) or '- nothing yet'}

## Remaining to implement
{chr(10).join(remaining) or '- nothing — all reported gaps closed'}

## Next steps / stages
{chr(10).join(next_steps) or '- none reported'}

## Agent accuracy (accumulated)
{acc_section}
"""
    status_path.write_text(status_md, encoding="utf-8")

    changelog = repo / "CHANGELOG.md"
    entry = f"## [{date}] orunassa-agent-swarm run — {overall}\n\n" + "\n".join(comp_lines) + "\n\n"
    if changelog.exists():
        old = changelog.read_text(encoding="utf-8")
        body = old if old.startswith("# ") else "# Changelog\n\n" + old
        head, _, rest = body.partition("\n\n")
        if args.amend_last and rest.startswith("## ["):
            # drop the previous top entry (up to the next "## [" or EOF)
            nxt = rest.find("\n## [", 1)
            rest = rest[nxt + 1:] if nxt != -1 else ""
        changelog.write_text(head + "\n\n" + entry + rest, encoding="utf-8")
    else:
        changelog.write_text("# Changelog\n\n" + entry, encoding="utf-8")

    print(f"wrote {docs/'RUN-REPORT.md'} + {status_path} and updated {changelog} (overall: {overall})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
