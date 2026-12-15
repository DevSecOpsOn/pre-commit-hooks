# External Inngest integration (binding when async work exists)

Inngest runs in an EXISTING dedicated external Docker container (or Inngest
Cloud). The generated application's ACTIVE Compose never starts Inngest,
PostgreSQL, Redis, MongoDB, or MySQL for it. Follow the same rule as external
observability: connect through env seams, keep optional OSS blocks commented,
and never provision/reconfigure the external instance automatically.

## Separate application data from Inngest persistence

1. **Application database:** the API owns its business data through
   `DATABASE_URL` or the pinned `MONGODB_URI`/`MYSQL_URL` adapter. Inngest jobs
   call application code, which uses the normal repositories/services. Inngest
   does NOT connect directly to the application's MongoDB/MySQL database.
2. **Inngest configuration/history persistence:** the external Inngest server
   supports PostgreSQL through ITS OWN `INNGEST_POSTGRES_URI`. This is a
   separate logical database (for example `inngest`) in an existing PostgreSQL
   instance, not the app's business tables and not MongoDB/MySQL.
3. **Inngest queue and run state:** the external Inngest server uses ITS OWN
   `INNGEST_REDIS_URI` pointing to an existing Redis instance. Use a dedicated
   logical namespace/database per host policy; never flush or reconfigure it.
4. Do not set `INNGEST_POSTGRES_URI` to MongoDB/MySQL URLs. Do not copy either
   persistence DSN into frontend apps, logs, fixtures, or committed files.

Official configuration baseline: `INNGEST_POSTGRES_URI` and
`INNGEST_REDIS_URI` map to Inngest `--postgres-uri` and `--redis-uri`. The app
SDK uses `INNGEST_BASE_URL`, `INNGEST_EVENT_KEY`, `INNGEST_SIGNING_KEY`, and
`INNGEST_DEV=0` for a self-hosted server. Recheck the deployed version's
`inngest start --help` and official self-hosting docs when versions differ.

## Application-side contract (backend)

- Serve the SDK at the frozen `/api/inngest` endpoint through the normal API
  gateway; verify signatures and never make this endpoint public without the
  configured signing-key validation.
- Set only app-facing variables in the ACTIVE app service:

```yaml
    environment:
      INNGEST_BASE_URL: ${INNGEST_BASE_URL:?set existing Inngest base URL}
      INNGEST_EVENT_KEY: ${INNGEST_EVENT_KEY:?set shared event key}
      INNGEST_SIGNING_KEY: ${INNGEST_SIGNING_KEY:?set shared signing key}
      INNGEST_DEV: "0"
```

- The Inngest administrator registers/syncs the app's externally reachable
  `/api/inngest` URL. The external container must be able to reach that URL;
  test this explicitly. Record the non-secret route in `docs/INTERFACES.md`.
- `INNGEST_EVENT_KEY` and `INNGEST_SIGNING_KEY` must match the existing server
  through secret injection; never generate competing values or print them.
- Business events use canonical names/payloads from `docs/INTERFACES.md`;
  idempotency keys, retries, and PII minimization remain mandatory.

## External-container configuration (document, do not deploy)

Give the administrator this env-only contract for the ALREADY-RUNNING container:

```yaml
# Documentation for the external Inngest container — NOT an active app service.
# INNGEST_EVENT_KEY: ${INNGEST_EVENT_KEY:?from secret store}
# INNGEST_SIGNING_KEY: ${INNGEST_SIGNING_KEY:?from secret store}
# INNGEST_POSTGRES_URI: ${INNGEST_POSTGRES_URI:?existing PostgreSQL inngest DB}
# INNGEST_REDIS_URI: ${INNGEST_REDIS_URI:?existing Redis queue/state}
```

If the user explicitly chooses to uncomment an optional Inngest reference block
in Compose, it must still point to EXTERNAL PostgreSQL/Redis and use a pinned
`inngest/inngest:<version>` image. The agent never performs that uncommenting.
MongoDB/MySQL commented blocks, when relevant to the application, remain app
alternatives only and are never wired into Inngest persistence.

## Shared-host mode

The existing Inngest, PostgreSQL, and Redis containers join `compose2swarm`.
Confirm actual container/host names at runtime and record non-secret values in
`docs/infra/DEPLOY.md`; never guess them or restart/reconfigure shared services.
The app and Inngest communicate over that existing network or an approved
external HTTPS URL. No host ports are published by the generated app stack.

## Verification and observability

- Verify app SDK configuration, signing rejection, and one golden-path function
  against the existing server when credentials/network access are authorized;
  otherwise `NOT-RUN` with exact manual setup/sync steps.
- Verify the external server can reach `/api/inngest` and the app can reach
  `INNGEST_BASE_URL`; do not claim success from local SDK tests alone.
- Ask the administrator to confirm the external container has PostgreSQL/Redis
  persistence; absence is a deployment gap, not permission to start containers.
- Scrape the existing Inngest `/metrics` endpoint from existing Prometheus via
  a manual snippet where supported. Queue depth, failures, and latency go to
  existing observability; no new monitoring stack. Protect unauthenticated
  dashboard/API/metrics exposure through existing network/gateway controls.
