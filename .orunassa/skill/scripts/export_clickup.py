#!/usr/bin/env python3
"""export_clickup.py — push the swarm's task state to ClickUp.

Sources of truth (already maintained by the swarm):
  docs/pm/plan.md   — work items + MoSCoW priority (PM agent, Wave 0)
  docs/STATUS.md    — Implemented / Remaining / Next (report.py, every wave)

Two modes:
  CSV (default, zero credentials): writes clickup-import.csv for
    ClickUp → Workspace Settings → Import/Export → CSV.
  API sync (optional): token from the shell env var CLICKUP_API_TOKEN
    (secret — never stored in the repo), list id from the PROJECT file
    `clickup.config.json` ({"list_id": "..."} — not secret, committed so the
    only manual step per project is setting it once). Creates new tasks and
    updates statuses of existing ones (matched by name).

Usage:
  python3 scripts/export_clickup.py                 # CSV only
  CLICKUP_TOKEN=pk_... CLICKUP_LIST_ID=9012... \\
      python3 scripts/export_clickup.py --sync      # CSV + live sync

Status mapping: Implemented → complete, Remaining → to do,
Next → in progress (in ClickUp: map "complete"→your Closed status on import;
API mode uses native statuses: 'to do' / 'in progress' / 'complete').
"""
import csv, json, os, re, sys, urllib.request
from pathlib import Path

PRIORITY_MAP = {"must": "urgent", "should": "high", "could": "normal", "won't": "low"}
STATUS_MAP = {"implemented": "complete", "remaining": "to do", "next": "in progress"}


def parse_status(path="docs/STATUS.md"):
    """Return [(task, status, section)] from STATUS.md sections."""
    items, section = [], None
    p = Path(path)
    if not p.exists():
        return items
    for line in p.read_text(encoding="utf-8").splitlines():
        h = re.match(r"^#{1,3}\s*(.+)", line)
        if h:
            head = h.group(1).lower()
            section = next((k for k in STATUS_MAP if k in head), section)
            continue
        m = re.match(r"^[-*]\s+(?:\[[ xX]\]\s*)?(.+)", line)
        if m and section:
            task = re.sub(r"\s*—.*$", "", m.group(1)).strip()
            items.append((task, STATUS_MAP[section], section.capitalize()))
    return items


def parse_plan(path="docs/pm/plan.md"):
    """MoSCoW items not already covered by STATUS (new work not yet started)."""
    p = Path(path)
    if not p.exists():
        return []
    items, in_scope = [], False
    for line in p.read_text(encoding="utf-8").splitlines():
        if re.match(r"^#{1,3}.*(moscow|scope|priority)", line, re.I):
            in_scope = True
            continue
        if in_scope and line.startswith("#"):
            in_scope = False
        if in_scope:
            m = re.match(r"^[-*]\s+\*\*(Must|Should|Could|Won'?t)[^*]*\*\*[:\s]+(.+)", line, re.I)
            if not m:
                m2 = re.match(r"^[-*]\s+(.+?)\s*\((must|should|could|won'?t)[^)]*\)", line, re.I)
                if m2:
                    items.append((m2.group(1).strip(), m2.group(2).lower()))
                continue
            items.append((m.group(2).strip(), m.group(1).lower()))
    return items


def build_rows():
    rows, seen = [], set()
    for task, status, tag in parse_status():
        seen.add(task.lower())
        rows.append({"name": task, "status": status, "priority": "high" if tag == "Remaining" else "normal", "tags": f"swarm,{tag}"})
    for task, moscow in parse_plan():
        if task.lower() not in seen and "won" not in moscow:
            rows.append({"name": task, "status": "to do",
                         "priority": PRIORITY_MAP.get(moscow.replace("’", "'"), "normal"),
                         "tags": f"swarm,moscow-{moscow}"})
    return rows


def write_csv(rows, out="clickup-import.csv"):
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Task Name", "Status", "Priority", "Tags"])
        for r in rows:
            w.writerow([r["name"], r["status"], r["priority"], r["tags"]])
    return out


def api(method, path, token, payload=None):
    req = urllib.request.Request(
        f"https://api.clickup.com/api/v2{path}",
        method=method,
        headers={"Authorization": token, "Content-Type": "application/json"},
        data=json.dumps(payload).encode() if payload else None)
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read() or b"{}")


def sync(rows, token, list_id):
    existing = {}
    page = 0
    while True:
        data = api("GET", f"/list/{list_id}/task?include_closed=true&page={page}", token)
        for t in data.get("tasks", []):
            existing[t["name"].strip().lower()] = t["id"]
        if data.get("last_page", True):
            break
        page += 1
    created = updated = 0
    for r in rows:
        key = r["name"].lower()
        if key in existing:
            api("PUT", f"/task/{existing[key]}", token, {"status": r["status"]})
            updated += 1
        else:
            api("POST", f"/list/{list_id}/task", token,
                {"name": r["name"], "status": r["status"], "tags": r["tags"].split(",")})
            created += 1
    return created, updated


def main():
    rows = build_rows()
    if not rows:
        print("No tasks found — run the PM agent / a wave first (docs/pm/plan.md, docs/STATUS.md).")
        return 1
    out = write_csv(rows)
    done = sum(1 for r in rows if r["status"] == "complete")
    print(f"{len(rows)} tasks exported to {out} ({done} complete, {len(rows)-done} open)")
    if "--sync" in sys.argv:
        token = os.environ.get("CLICKUP_API_TOKEN")
        list_id = None
        cfg = Path("clickup.config.json")
        if cfg.exists():
            list_id = json.loads(cfg.read_text(encoding="utf-8")).get("list_id")
        if not token:
            print("sync skipped: export CLICKUP_API_TOKEN in your shell"); return 0
        if not list_id:
            print('sync skipped: create clickup.config.json with {"list_id": "<your list id>"}'); return 0
        c, u = sync(rows, token, list_id)
        print(f"ClickUp sync: {c} created, {u} updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
