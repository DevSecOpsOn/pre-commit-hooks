# Compose external-services contract and validated example (binding)

Active application configuration ALWAYS uses existing external services through
env seams. The DevOps agent also writes relevant OSS alternatives into the root
Compose file as COMMENTED reference blocks so the user can manually uncomment
them later. Agents never uncomment, start, or provision these alternatives.
Commented blocks are inert documentation, not active services or a Compose
profile. Images remain pinned, secrets remain env references, and no `:latest`
or literal credentials are allowed.

Traefik placeholders are substituted during generation, never left for the
user: derive `replace_me` from the Compose service key and `my_port` from the
service's internal container port. Generate per-service anchor pairs and both
label sections per `references/traefik-compose-labels.md`.

EVERY active or commented service uses the same deployment policy: one replica,
`replicated` mode, `vip` endpoint mode, update parallelism `1` with `10s` delay,
restart condition `any` with `5s` delay and `120s` window, and a `1G` memory
limit under `deploy`. Existing deploy labels remain intact. EVERY service also
has SERVICE-LEVEL `json-file` logging with `max-size: "200k"` and
`max-file: "10"`; `logging` is a sibling of `deploy`, never nested inside it.

The following example uses service `server`, internal port `8080`, and existing
external PostgreSQL, MinIO/S3, Inngest, Prometheus, Grafana, and OpenTelemetry.
The app receives only Inngest SDK connection settings. The external Inngest
container alone owns PostgreSQL history/configuration and Redis queue/run-state
DSNs; MongoDB/MySQL remain application-only databases and are not Inngest
persistence backends. The commented blocks are optional manual alternatives
only. Follow `references/inngest-external.md` whenever async work exists.

```yaml
x-traefik-labels: &traefik-labels-server
  traefik.enable: "true"
  traefik.http.routers.server.entrypoints: "web,websecure"
  traefik.http.routers.server.rule: "Host(`server.docker.local`)"
  traefik.http.services.server.loadbalancer.server.port: "8080"
  traefik.consulcatalog.connect: "false"

x-traefik-deploy-labels: &traefik-deploy-labels-server
  <<: *traefik-labels-server

services:
  server:
    image: ghcr.io/example/server:1.0.0
    environment:
      DATABASE_URL: ${DATABASE_URL:?set existing application PostgreSQL DSN}
      S3_ENDPOINT: ${S3_ENDPOINT:?set existing MinIO/S3 endpoint}
      S3_ACCESS_KEY: ${S3_ACCESS_KEY:?set existing S3 access key}
      S3_SECRET_KEY: ${S3_SECRET_KEY:?set existing S3 secret key}
      INNGEST_BASE_URL: ${INNGEST_BASE_URL:?set existing Inngest base URL}
      INNGEST_EVENT_KEY: ${INNGEST_EVENT_KEY:?set shared event key}
      INNGEST_SIGNING_KEY: ${INNGEST_SIGNING_KEY:?set shared signing key}
      INNGEST_DEV: "0"
      OTEL_EXPORTER_OTLP_ENDPOINT: ${OTEL_EXPORTER_OTLP_ENDPOINT:-}
      PROMETHEUS_URL: ${PROMETHEUS_URL:-}
      GRAFANA_URL: ${GRAFANA_URL:-}
    networks:
      - compose2swarm
    labels:
      <<: *traefik-labels-server
      autoxpose.enable: "auto"
      sablier.enable: "true"
    deploy:
      replicas: 1
      mode: replicated
      endpoint_mode: vip
      update_config:
        parallelism: 1
        delay: 10s
      restart_policy:
        condition: any
        delay: 5s
        window: 120s
      resources:
        limits:
          memory: 1G
      labels:
        <<: *traefik-deploy-labels-server
        sablier.enable: "false"
        sablier.group: "cicd"
    logging:
      driver: "json-file"
      options:
        max-size: "200k"
        max-file: "10"

  # OPTIONAL MANUAL INNGEST ALTERNATIVE — agent must leave commented.
  # Even when the user activates this container, PostgreSQL/Redis stay EXTERNAL.
  # No host ports; the administrator manually syncs the app's /api/inngest URL.
  # inngest:
  #   image: inngest/inngest:v1.50.0
  #   command: ["inngest", "start"]
  #   environment:
  #     INNGEST_EVENT_KEY: ${INNGEST_EVENT_KEY:?from secret store}
  #     INNGEST_SIGNING_KEY: ${INNGEST_SIGNING_KEY:?from secret store}
  #     INNGEST_POSTGRES_URI: ${INNGEST_POSTGRES_URI:?existing separate PostgreSQL inngest DB}
  #     INNGEST_REDIS_URI: ${INNGEST_REDIS_URI:?existing Redis queue/run state}
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"

  # OPTIONAL MANUAL ALTERNATIVE — agent must leave commented.
  # Uncomment only when you intentionally replace the external PostgreSQL.
  # postgres:
  #   image: postgres:16-alpine
  #   environment:
  #     POSTGRES_DB: app
  #     POSTGRES_USER: app
  #     POSTGRES_PASSWORD: ${DOCKER_SECRET_DB:?set secret in host environment}
  #   volumes:
  #     - postgres-data:/var/lib/postgresql/data
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"

  # OPTIONAL MANUAL ALTERNATIVE — internal S3 API; no host ports published.
  # minio:
  #   image: minio/minio:RELEASE.2025-09-07T16-13-09Z
  #   command: server /data --console-address ":9001"
  #   environment:
  #     MINIO_ROOT_USER: ${MINIO_ROOT_USER:?set manually}
  #     MINIO_ROOT_PASSWORD: ${MINIO_ROOT_PASSWORD:?set manually}
  #   volumes:
  #     - minio-data:/data
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"

  # OPTIONAL MANUAL OBSERVABILITY ALTERNATIVES — agents never uncomment/start.
  # External OTel/Prometheus/Grafana remain the active default above.
  # otel-collector:
  #   image: otel/opentelemetry-collector-contrib:0.114.0
  #   command: ["--config=/etc/otelcol/config.yaml"]
  #   volumes:
  #     - ./deploy/observability/otelcol.yaml:/etc/otelcol/config.yaml:ro
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"

  # prometheus:
  #   image: prom/prometheus:v2.55.1
  #   command: ["--config.file=/etc/prometheus/prometheus.yml"]
  #   volumes:
  #     - ./deploy/observability/prometheus.yml:/etc/prometheus/prometheus.yml:ro
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"

  # grafana:
  #   image: grafana/grafana:11.3.0
  #   environment:
  #     GF_SECURITY_ADMIN_PASSWORD: ${GF_SECURITY_ADMIN_PASSWORD:?set manually}
  #   volumes:
  #     - ./deploy/observability/grafana/provisioning:/etc/grafana/provisioning:ro
  #   networks:
  #     - compose2swarm
  #   deploy:
  #     replicas: 1
  #     mode: replicated
  #     endpoint_mode: vip
  #     update_config:
  #       parallelism: 1
  #       delay: 10s
  #     restart_policy:
  #       condition: any
  #       delay: 5s
  #       window: 120s
  #     resources:
  #       limits:
  #         memory: 1G
  #   logging:
  #     driver: "json-file"
  #     options:
  #       max-size: "200k"
  #       max-file: "10"
  # Before exposing any optional UI through Traefik, generate its own complete
  # per-service anchors and both label blocks; never publish its port directly.

networks:
  compose2swarm:
    external: true

# Uncomment the matching volumes only with their optional services.
# volumes:
#   postgres-data:
#   minio-data:
```

## Validation contract

- Parse the file and run `docker compose config -q`; resolved output MUST list
  only application services. Commented services do not count as active config.
- Confirm active env values point to existing external endpoints through env
  indirection and no secrets are literal. The app has `INNGEST_BASE_URL`,
  shared keys, and `INNGEST_DEV=0`, but NOT `INNGEST_POSTGRES_URI` or
  `INNGEST_REDIS_URI`.
- Confirm the commented Inngest block is pinned, has no published ports, and
  points only to external PostgreSQL/Redis. Reject any MongoDB/MySQL URI used
  as Inngest persistence and any active Inngest/database service in resolved
  Compose.
- Confirm all Traefik names/ports were automatically substituted, both label
  sections resolve, and no `replace_me` or `my_port` remains anywhere ACTIVE.
- Confirm EVERY active/commented service has the exact required `deploy`
  replicas, mode, endpoint, update, restart, and `1G` memory settings. Existing
  deploy labels must remain present. Confirm SERVICE-LEVEL `json-file` logging
  with `200k` max size and `10` files on every service; reject missing settings,
  altered values, or logging nested under `deploy`.
- Confirm each optional block is commented and pinned, and the agent made no
  attempt to uncomment/start it. Manual uncommenting is a user decision and
  must be followed by corresponding endpoint/env changes by the user.
- CI rejects ACTIVE unexpected database/storage/observability services, while
  allowing the documented commented alternatives. It never greps raw text and
  mistakes comments for deployed services; inspect parsed/resolved Compose.
