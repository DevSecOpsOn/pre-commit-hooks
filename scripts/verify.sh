#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

while IFS= read -r -d '' script; do
    bash -n "$script"
done < <(find hooks docker-hooks scripts tests -type f -name '*.sh' -print0)

bash tests/run_all_tests.sh
