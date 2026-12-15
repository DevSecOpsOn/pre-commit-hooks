
> **DEFAULT TARGET (external-services-first; observability external-only):** the
> managed/external column is the DEFAULT deployment target — configured via
> env seams (`DATABASE_URL`, `S3_ENDPOINT`, `OIDC_ISSUER`,
> `FLAGSMITH_ENV_KEY`, `OTEL_EXPORTER_OTLP_ENDPOINT`), never as default local
> containers. Relevant OSS alternatives are included as COMMENTED, pinned
> Compose blocks for manual user activation; agents never uncomment/start them.
> ACTIVE observability remains external-only: use existing external services
> and provide dashboards/rules for manual import; missing services are created
> manually by the user, never by an agent.

# OSS → Cloud swap mapping (pin in ARCHITECTURE.md)

Rule: default to external services through thin adapters/interfaces so cloud swaps are configuration changes, not rewrites. OSS containers are commented manual alternatives only; ACTIVE observability is always an existing external endpoint and agents never provision it. Pick per spec constraints; deviate only with a recorded reason.

| Concern | OSS default (dev/MVP) | AWS | Azure | GCP | Adapter seam |
|---|---|---|---|---|---|
| Object storage | MinIO (primary) or **SeaweedFS** (secondary — Apache 2.0, single binary, lighter footprint) | S3 | Blob Storage | Cloud Storage | `storage` pkg, S3 API (both speak S3 — swap is the endpoint URL + credentials only) |
| Relational DB | PostgreSQL | RDS/Aurora | Azure Database | Cloud SQL | stdlib/sqlalchemy DSN |
| AuthN/AuthZ | Keycloak (OIDC) | Cognito | Entra ID | Identity Platform | OIDC issuer URL + JWKS |
| Cache | Redis | ElastiCache | Azure Cache | Memorystore | `cache` iface |
| Queue/pub-sub | NATS (or Redis streams) for messaging; existing EXTERNAL self-hosted **Inngest** container or Inngest Cloud for durable jobs/queues; its own persistence is external PostgreSQL + Redis (never app MongoDB/MySQL), and agents never activate an Inngest server | SQS/SNS (+ Inngest Cloud) | Service Bus | Pub/Sub | `queue` iface / `jobs` module + app `INNGEST_BASE_URL`/keys; container-only `INNGEST_POSTGRES_URI`/`INNGEST_REDIS_URI` |
| Secrets | env vars / Vault dev | Secrets Manager | Key Vault | Secret Manager | env indirection |
| Observability | Existing external OTel + Prometheus/Grafana/Tempo/Loki/Mimir/GlitchTip (never deployed by agents) | CloudWatch/X-Ray | Monitor/App Insights | Cloud Ops | OTLP exporter + manual-import dashboards/rules under `deploy/observability/` |
| Email | Mailpit (dev) | SES | Communication Svcs | (3rd-party) | `mailer` iface |
| Push notifications | ntfy / FCM direct (default for NATIVE mobile: FCM → Android + APNs; Web Push Protocol/VAPID only for the web/PWA layer or when pinned — never for native apps) | SNS | Notification Hubs | FCM | `push` iface — channel per platform: native=FCM, web/PWA=Web Push |
| Container registry | GHCR (ghcr.io — free, never Docker Hub) | ECR | ACR | Artifact Registry | image name `ghcr.io/<owner>/<img>` → per-provider swap |
| Container runtime | Docker Compose; k3s/k3d or vcluster for local K8s validation | ECS/EKS | AKS/Container Apps | GKE/Cloud Run | Dockerfile + Helm chart + helmfile |
| IaC | Terraform OSS | same | same | same | tf modules per provider |
| Git hosting + CI | Gitea + Gitea Actions (self-hosted OSS) AND GitHub + GitHub Actions — ALWAYS both pipelines | CodeCommit + CodePipeline | Azure Repos + DevOps | Cloud Source + Cloud Build | `.gitea/workflows/` + `.github/workflows/` kept semantically identical |
| API gateway | **Kong** (OSS, db-less declarative mode; alternative: Apache APISIX) | API Gateway (+ Konnect SaaS) | API Management | Apigee | `deploy/gateway/kong.yaml` declarative routes/plugins — provider swap re-points routing, auth, rate-limit policies |
| CDN/static | Caddy/Nginx | CloudFront | Front Door | Cloud CDN | reverse-proxy config |
| SMS/OTP | (mock) | SNS | Communication Svcs | (3rd-party/Twilio) | `sms` iface |
| Payments/split payouts | mock provider (dev) | Stripe Connect / PayPal Commerce | Stripe Connect / PayPal Commerce | Stripe Connect / PayPal Commerce | `payments` iface (`PAYMENTS_PROVIDER=mock\|stripe\|paypal`) |
| Feature flags | Flagsmith OSS (existing self-hosted instance or Flagsmith Cloud; mandatory from Wave 0) | AppConfig | App Configuration | (3rd-party) | `flags` iface + Flagsmith SDKs + `FLAGSMITH_ENV_KEY`/optional `FLAGSMITH_API_URL` |

Non-negotiables: no vendor SDK imports outside the listed adapter seam; no vendor-specific SQL; OIDC (not proprietary) auth flows everywhere; mobile clients authenticate with PKCE against whatever issuer URL is configured.
