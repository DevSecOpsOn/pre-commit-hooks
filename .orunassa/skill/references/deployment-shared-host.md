# Shared-host deployment mode (binding when pinned in ARCHITECTURE.md)

The project deploys onto an EXISTING Docker host instead of bringing up its
own infrastructure. Do not start duplicate infra containers; connect to what
is already running.

## Topology (fixed)
- **External network:** all project compose files attach to the pre-existing
  external network `compose2swarm` (`networks: { compose2swarm: { external: true } }`).
  Never create a replacement network; never publish service ports to the host.
- **Reverse proxy / load balancer:** a **Traefik** instance is already running
  on that network. Every web-accessible service (landing page, web app, API
  via gateway) is exposed ONLY through Traefik labels. Follow
  `references/traefik-compose-labels.md` EXACTLY: service-specific Traefik
  anchors, `web,websecure`, ``Host(`<service>.docker.local`)``, the INTERNAL
  container port, `traefik.consulcatalog.connect: "false"`, and merged anchors
  in BOTH `labels` and `deploy.labels`. Container labels add
  `autoxpose.enable: "auto"` and `sablier.enable: "true"`; deploy labels add
  `sablier.enable: "false"` and `sablier.group: "cicd"`. No new proxy gets
  deployed and no service ports are published.
- **Deployment + logging policy (every service):** each active or commented
  Compose service has one replica in `replicated` mode with `endpoint_mode:
  vip`, one-at-a-time updates delayed by `10s`, restart policy `any` delayed by
  `5s` within a `120s` window, and a `1G` memory limit under `deploy`. Keep the
  existing deploy labels. At service level, configure `json-file` logging with
  `max-size: "200k"` and `max-file: "10"`; never nest logging under `deploy`.
  Follow `references/compose-external-services-example.md` exactly.
- **Shared data services (already running, reachable on `compose2swarm`):**
  PostgreSQL, Redis, MongoDB, MySQL, ClickHouse, MinIO. The project creates
  its OWN logical database/bucket/keys inside the shared instance
  (e.g. `CREATE DATABASE <app>`), never a new container. Service hostnames are
  the running container names — confirm them at runtime
  (`docker ps --filter network=compose2swarm`) and record them in
  `docs/infra/DEPLOY.md`; do not guess. Relevant OSS alternatives may appear
  ONLY as commented manual reference blocks per
  `references/compose-external-services-example.md`; agents never uncomment or
  start them, and resolved Compose still uses the shared external instances.
- **Existing external Inngest (when async work exists):** follow
  `references/inngest-external.md`. The app connects with `INNGEST_BASE_URL`,
  shared secret keys, and `INNGEST_DEV=0`; its signed `/api/inngest` route must
  be reachable from the existing Inngest container. The external container uses
  a separate logical PostgreSQL database via `INNGEST_POSTGRES_URI` and Redis
  queue/run state via `INNGEST_REDIS_URI`. These DSNs are container-only
  secrets, not app/frontend env vars. MongoDB/MySQL may hold app business data
  but are never Inngest persistence. Do not add an active Inngest/PostgreSQL/
  Redis service for it; only a pinned, fully commented manual alternative is
  allowed, still using external PostgreSQL/Redis.
- **Secrets:** database/service passwords come from the host environment
  variable **`DOCKER_SECRET_DB`** (injected into containers via
  `environment:` from the host shell — never committed, never written to any
  file in the repo). If a service needs a distinct password, derive
  per-service secrets from it via env indirection; document which services
  use it in `docs/infra/DEPLOY.md` without printing values. Inngest signing/
  event keys and persistence DSNs likewise remain secret env references.

## What changes vs the default self-contained mode
| Concern | Default (external-services) | Shared-host mode |
|---|---|---|
| Compose data services | external endpoints; pinned OSS alternatives commented only | OMITTED from active config — use shared instances on `compose2swarm` |
| Durable execution | existing external Inngest or Inngest Cloud through SDK env vars | existing Inngest on `compose2swarm`; separate external PostgreSQL/Redis persistence; no active project container |
| Network | project-local bridge | external `compose2swarm` |
| Public access | gateway publishes :8000 | Traefik labels only; nothing published directly |
| Observability | existing external endpoints only; no project deployment | identical — send OTLP/metrics/logs to existing external services and supply manual-import dashboards/rules, including the existing Inngest `/metrics` target; NEVER join or deploy a new observability stack |
| Secrets | `.env` from `.env.example` | `DOCKER_SECRET_DB` from the host environment plus secret env references for Inngest keys/DSNs |
| Makefile | `make up` boots application services against external dependencies | `make up` boots ONLY project services; `make doctor` verifies `compose2swarm` exists and the shared containers are reachable |

## Guardrails (extra, on top of the global ones)
- Never stop, restart, or reconfigure the shared containers or Traefik.
- Namespaces: prefix project databases/buckets/keys with the app slug to
  avoid colliding with other tenants of the shared services.
- The k3d/vcluster validation still applies for Helm delivery, but the
  shared-host compose path is validated by actually joining `compose2swarm`
  and curling through Traefik.
- If `compose2swarm` or a required shared container is absent at runtime,
  report `STATUS: BLOCKED` with what is missing — never silently fall back to
  self-contained mode.
