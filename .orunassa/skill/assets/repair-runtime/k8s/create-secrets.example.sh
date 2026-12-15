#!/usr/bin/env bash
set -Eeuo pipefail
umask 077
# The external Agent Server administrator owns OH_SECRET_KEY separately.
: "${LLM_API_KEY:?required}"; : "${OH_SESSION_API_KEYS_0:?required}"
: "${REPAIR_WEBHOOK_SECRET:?required}"; : "${GH_TOKEN:?required}"; : "${FLAGSMITH_ENV_KEY:?required}"
kubectl -n orunassa-dev create secret generic openhands-llm \
  --from-literal=LLM_API_KEY="$LLM_API_KEY" \
  --from-literal=OH_SESSION_API_KEYS_0="$OH_SESSION_API_KEYS_0" \
  --dry-run=client -o yaml | kubectl apply -f -
kubectl -n orunassa-dev create secret generic orunassa-repair \
  --from-literal=REPAIR_WEBHOOK_SECRET="$REPAIR_WEBHOOK_SECRET" \
  --from-literal=GH_TOKEN="$GH_TOKEN" --from-literal=FLAGSMITH_ENV_KEY="$FLAGSMITH_ENV_KEY" \
  --from-literal=FLAGSMITH_API_URL="${FLAGSMITH_API_URL:-https://edge.api.flagsmith.com/api/v1}" \
  --from-literal=INNGEST_EVENT_KEY="${INNGEST_EVENT_KEY:-}" \
  --from-literal=INNGEST_BASE_URL="${INNGEST_BASE_URL:-}" \
  --dry-run=client -o yaml | kubectl apply -f -
