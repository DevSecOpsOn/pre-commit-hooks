# Interface Registry — template for `docs/INTERFACES.md`

The orchestrator creates `docs/INTERFACES.md` at contract freeze using this
template. Every agent APPENDS its public surface in this exact format before
finishing its wave. Other agents consume this file — never guess an env var
name, event name, flag key, or path that should be listed here.

```markdown
# Interface Registry — single source of truth for cross-agent surfaces

## Glossary (canonical names — use these everywhere, code included)
| Concept | Canonical term | Notes |
|---------|---------------|-------|
| (e.g. service provider role) | `provider` | never "pro", "vendor" |
| (e.g. booking states) | `pending\|confirmed\|done\|cancelled` | DB enum + API + UI |

## Env vars (naming: <APP>_<SERVICE>_<SETTING>, SCREAMING_SNAKE)
| Var | Owner agent | Purpose | Required? | Default |
|-----|-------------|---------|-----------|---------|
| APP_DATABASE_URL | database-engineer | App business Postgres DSN | yes | — |
| INNGEST_BASE_URL | backend | Existing external Inngest/Inngest Cloud base URL | when async | — |
| INNGEST_EVENT_KEY | backend | Shared event key injected as a secret | when async | — |
| INNGEST_SIGNING_KEY | backend | Shared signing key injected as a secret | when async | — |
| INNGEST_DEV | backend | Self-hosted SDK mode | when async | `0` |
| OPENHANDS_SERVER_URL | repair controller/external admin | Existing external OpenHands Agent Server Docker URL | when repair | —; never internal/provisioned |
| OH_SESSION_API_KEYS_0 | repair controller/external admin | Matching external Agent Server session key, injected as a secret | when repair | — |
| INNGEST_POSTGRES_URI | infra/external admin | EXTERNAL CONTAINER ONLY: PostgreSQL configuration/history DSN | external self-hosted Inngest | —; never inject into app/frontends |
| INNGEST_REDIS_URI | infra/external admin | EXTERNAL CONTAINER ONLY: Redis queue/run-state DSN | external self-hosted Inngest | —; never inject into app/frontends |

Application business data uses `DATABASE_URL` or the pinned `MONGODB_URI`/
`MYSQL_URL` adapter and normal repositories. Inngest persistence is separate:
PostgreSQL + Redis only. Never wire MongoDB/MySQL URLs into either
`INNGEST_POSTGRES_URI` or `INNGEST_REDIS_URI`, and never expose either
persistence DSN to frontend apps, logs, fixtures, or committed files.

## HTTP endpoints
Frozen in `backend/openapi.yaml` — this table only notes NON-contract
endpoints (health, metrics, inngest serve, webhooks).
| Path | Owner agent | Purpose |
|------|-------------|---------|
| /healthz, /readyz, /metrics | backend | probes + Prometheus |
| /api/inngest | backend | Signed SDK serve endpoint reachable by the existing external Inngest server through the gateway; record its non-secret sync URL |
| /billing/webhooks/{stripe,paypal} | payments | provider webhooks |

## Async events (Inngest)
| Event name | Emitted by | Consumed by | Payload keys |
|------------|-----------|-------------|--------------|
| (e.g. booking/completed) | backend | payments | booking_id, amount_minor |
| build.repair.requested | repaird/CI | external Inngest repair workflow | repair_id, repository, commit, profile, fingerprint, execute_url |
| repair.started | repaird | external Inngest/observability | repair_id, repository, commit, profile, fingerprint |
| repair.completed | repaird | external Inngest/observability | repair_id, repository, commit, branch, pr_url, verification |
| repair.blocked | repaird | external Inngest/observability | repair_id, repository, commit, fingerprint, reason, report_path |

## Feature flags (Flagsmith OSS — seeded at contract freeze, mandatory)
| Flag key | Owner agent | Safe offline default | Enabled behavior | Disabled behavior | Rollout/rollback |
|----------|-------------|----------------------|------------------|-------------------|------------------|
| (e.g. new_checkout) | web | off | new checkout flow | existing checkout | progressive / instant off |
| openhands_repair_enabled | repair controller | off | permit repair intake | reject repair intake | per repo / instant off |
| openhands_python_repair | repair controller | off | Python repair | reject Python repair | per repo / instant off |
| openhands_go_repair | repair controller | off | Go repair | reject Go repair | per repo / instant off |
| openhands_flutter_repair | repair controller | off | Flutter repair | reject Flutter repair | per repo / instant off |
| openhands_react_native_repair | repair controller | off | React Native repair | reject RN repair | per repo / instant off |
| openhands_auto_pr | repair controller | off | push verified branch + PR | keep local report/branch only | instant off |

Rules: stable `snake_case`; no code may consume an unregistered key. Defaults
must keep the app usable during a Flagsmith outage. Auth, authorization,
tenant isolation, audit logging, and payment integrity must remain fail-closed
and must never be disabled by a flag. Clients evaluate registered flags at
runtime and cache last-known values; changing a flag must not require a
redeploy. Add `FLAGSMITH_ENV_KEY` plus optional `FLAGSMITH_API_URL` (backend)
or the platform-prefixed equivalents (frontend) to the env table above.

## Compose/k8s services
| Service name | Owner agent | Port | Image |
|--------------|-------------|------|-------|
| gateway | infra | 8000 (public) | kong:<pinned> |
| api | infra | internal only | ghcr.io/<owner>/<app>-api |
```

## Rules
- Append-only during a wave; corrections get a dated note, never silent edits.
- A name used by two agents must appear here EXACTLY once.
- If you need a surface that isn't registered, add it here FIRST, then use it.
