#!/usr/bin/env bash
# smoke.sh — canonical "does it actually work" check for the whole project.
# Every wave EXTENDS this script; every verification runs it. One shared
# definition of "working" — no per-agent boot rituals.
# Usage: BASE_URL=http://localhost:8080 ./scripts/smoke.sh
set -euo pipefail
BASE="${BASE_URL:-http://localhost:8080}"
fail() { echo "SMOKE FAIL: $1"; exit 1; }

echo "1/4 health"
curl -sf "$BASE/healthz" >/dev/null || fail "/healthz unreachable at $BASE"

echo "2/4 readiness"
curl -sf "$BASE/readyz" >/dev/null || fail "/readyz failing (dependency down?)"

echo "3/4 contract reachable"
curl -sf -o /dev/null -w '%{http_code}' "$BASE/" | grep -Eq '^[23]' \
  || fail "root endpoint not serving (API or SPA seam broken)"

echo "4/4 golden path"
# Agents append role-specific golden-path steps below this line as the project
# grows (e.g. seeded demo login, create-listing, book-service). Keep each step
# idempotent and safe to re-run.
# --- BEGIN agent extensions ---

# --- END agent extensions ---

echo "SMOKE PASS ($BASE)"
