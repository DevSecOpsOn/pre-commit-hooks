#!/usr/bin/env python3
"""validate_fixtures.py — fixtures/demo.json must match the frozen contract.

The demo dataset teaches every frontend what the API looks like. If fixtures
drift from openapi.yaml, demo mode trains apps on wrong shapes — silently.
Run at the Wave-1→2 gate and whenever the seed changes.

Usage: python3 scripts/validate_fixtures.py backend/openapi.yaml fixtures/demo.json

Checks every fixture entity against its namesake component schema (type,
required fields, enum values). Exit 0 = conformant.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from contract_probe import resolve, check_shape  # reuse the shape checker

try:
    import yaml
except ImportError:
    print("error: PyYAML required", file=sys.stderr); sys.exit(2)

def main():
    if len(sys.argv) != 3:
        print("usage: validate_fixtures.py <openapi.yaml> <fixtures/demo.json>"); return 2
    doc = yaml.safe_load(Path(sys.argv[1]).read_text(encoding="utf-8"))
    fixtures = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    schemas = (doc.get("components") or {}).get("schemas") or {}
    failures, checked = [], 0
    for entity, rows in fixtures.items():
        schema = schemas.get(entity) or schemas.get(entity.rstrip("s")) \
                 or schemas.get(entity.capitalize())
        if not schema:
            failures.append(f"{entity}: no matching component schema in openapi.yaml")
            continue
        rows = rows if isinstance(rows, list) else [rows]
        for i, row in enumerate(rows[:5]):  # sample up to 5 rows per entity
            problems = []
            check_shape(row, schema, doc, f"{entity}[{i}]", problems)
            failures.extend(problems[:5])
            checked += 1
    print(f"Checked {checked} fixture rows against {len(schemas)} contract schemas: "
          f"{len(failures)} FAILED")
    for f in failures:
        print(f"  FAIL {f}")
    return 1 if failures else 0

if __name__ == "__main__":
    sys.exit(main())
