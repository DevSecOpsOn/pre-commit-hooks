# OpenHands Autonomous Repair Runtime

Included in Orunassa Agent Swarm 1.18.2. It detects failures, reproduces them in an isolated clone, lets OpenHands edit through its Agent Server, verifies the final diff, and creates a PR only after fresh green verification.

## Prerequisites

- Linux x86-64 recommended for the full Flutter/Android image; Docker with Buildx and Compose.
- An existing Git repository with `scripts/verify.sh` as its canonical verification command.
- An existing external OpenHands Agent Server 1.66.0 Docker container, reachable by URL with a matching session key and the same workspace volume mounted at `/workspaces`.
- An LLM model/key supported by OpenHands SDK, a scoped development GitHub token, and existing Flagsmith.
- Existing Inngest only for durable dispatch mode. No external service, including OpenHands, is provisioned by this bundle.
- macOS/Xcode runner for iOS; Linux verifies Android/web/Linux only.

## 1. Unpack and bootstrap

```bash
unzip -q orunassa-agent-swarm.skill -d orunassa-skill
cd orunassa-skill/orunassa-agent-swarm
python3 assets/repair-runtime/bootstrap.py
```

Edit `assets/repair-runtime/.env`: set `OPENHANDS_SERVER_URL`, the external server's matching `OH_SESSION_API_KEYS_0`, `LLM_MODEL`, `LLM_API_KEY`, `FLAGSMITH_ENV_KEY`, and optional `GH_TOKEN`. For a same-host server on macOS/Linux, use `http://host.docker.internal:8000` when its port is published on host loopback. The bootstrap creates local session/webhook placeholders and never overwrites an existing `.env`. The external administrator owns `OH_SECRET_KEY`; never copy it into this file.

Create these Flagsmith boolean flags, initially disabled:

```text
openhands_repair_enabled
openhands_python_repair
openhands_go_repair
openhands_flutter_repair
openhands_react_native_repair
openhands_auto_pr
```

For the first supervised run, enable the master flag and the required stack flag, but leave `openhands_auto_pr` off. Enable it only after reviewing a successful local repair.

## 2. Build and start

From the unpacked skill root:

```bash
docker build -f assets/repair-runtime/Dockerfile --target full \
  -t orunassa-repair:1.18.2 .
docker compose -f assets/repair-runtime/docker-compose.yml up -d repaird
curl http://127.0.0.1:8787/health
```

For Python/Go-only infrastructure, build `--target runtime` to omit Flutter/Android. The Compose project contains only the repair daemon and optional CLI. It never deploys or starts OpenHands, Inngest, Flagsmith, observability, or a Docker daemon. The external Agent Server must mount the Compose project's `repair-workspaces` volume at `/workspaces`; its administrator must confirm `/health` and connectivity from repaird before repair.

## 3. Verify or repair a local repository

Put the repository at `assets/repair-runtime/workspace`, or set `REPO_HOST_PATH` in `.env` to its absolute path. The source is cloned before editing; the agent does not modify the original checkout.

Run canonical verification and repair only on failure:

```bash
docker compose -f assets/repair-runtime/docker-compose.yml --profile cli \
  run --rm repair-cli detect --repo /source
```

Run a repair explicitly:

```bash
docker compose -f assets/repair-runtime/docker-compose.yml --profile cli \
  run --rm repair-cli run --repo /source
```

Reports are in the `repair-state` volume. `COMPLETED_LOCAL` means the isolated fix passed verification but PR creation is disabled. `BLOCKED` means no PR was created. Exit code 3 means blocked; there is no automatic repair retry loop.

## 4. Install CI failure intake

```bash
python3 assets/repair-runtime/bootstrap.py --repo /path/to/your/repository
```

Review and commit `.orunassa/ci_trigger.py` and `.github/workflows/orunassa-repair.yml`. Add repository secrets `REPAIR_WEBHOOK_URL` and `REPAIR_WEBHOOK_SECRET`. The daemon must be reachable from CI through your existing HTTPS gateway; do not expose its unauthenticated port publicly. Every request is HMAC-SHA256 signed, timestamped, size-limited, and deduplicated by failure fingerprint.

The CI template deliberately runs the repository's canonical `scripts/verify.sh`. Add stack setup to that script or preceding CI steps. Built-in verification profiles are fallbacks, not substitutes for complete project checks.

## 5. GitHub PR findings, Docker logs, and scheduled review/fix

Set `REPAIR_WEBHOOK_URL`, `REPAIR_WEBHOOK_SECRET`, and a read-scoped `GH_TOKEN`
in the environment of the intake command. These credentials remain with the
trigger and controller; they are never forwarded to OpenHands.

Submit one same-repository PR's failing checks and unresolved human findings:

```bash
python3 assets/repair-runtime/automation_trigger.py github-pr \
  --repository owner/repository --pr 123
```

Capture a bounded container log on the Docker host (or use `--log-file`):

```bash
python3 assets/repair-runtime/automation_trigger.py docker-log \
  --repository https://github.com/owner/repository.git --commit COMMIT_SHA \
  --container existing-container --tail 500
```

Run a one-shot review/fix scan of up to 20 open PRs:

```bash
python3 assets/repair-runtime/automation_trigger.py scheduled-review \
  --repository owner/repository --max-prs 20
```

Schedule that one-shot command with an existing cron or scheduled CI job; load
the protected environment in the scheduler wrapper without printing it. Example
(crontab, with the absolute unpacked skill path substituted):

```cron
*/15 * * * * cd /absolute/orunassa-agent-swarm && /bin/bash -c 'set -a; . assets/repair-runtime/.env; set +a; python3 assets/repair-runtime/automation_trigger.py scheduled-review --repository owner/repository --max-prs 20'
```

Inside the repair image, the same adapters are available through entrypoint mode
`automation`, for example `repair-cli automation github-pr ...`. Container log
capture requires running the trigger on the Docker host; never mount the host
Docker socket into repaird. There is no continuous follower or second writer.

All three paths still require a failing isolated verification. A source PR fix
is delivered as a NEW repair PR targeting the source PR branch, never a direct
push to that branch. Fork PRs are blocked. Resolved/outdated/bot review findings
are ignored, and Docker captures without failure indicators are skipped.

## 6. External Inngest dispatch

Direct mode is the default and requires no Inngest. For durable dispatch, set:

```dotenv
INNGEST_REPAIR_MODE=dispatch
INNGEST_BASE_URL=https://your-existing-inngest
INNGEST_EVENT_KEY=...
REPAIR_PUBLIC_EXECUTE_URL=https://your-gateway/v1/repairs/execute
```

Consume `build.repair.requested` in the existing Inngest application. The function signs the original payload with `REPAIR_WEBHOOK_SECRET` using the same `X-Orunassa-Timestamp` and `X-Orunassa-Signature` scheme as `ci_trigger.py`, then POSTs it to the `execute_url`. Execution events are `repair.started`, `repair.completed`, and `repair.blocked`. Never enable direct execution and an Inngest callback for the same request.

Inngest PostgreSQL/Redis DSNs remain exclusively on the existing Inngest container and are never sent to the Agent Server.

## Kubernetes

Build and push the full `linux/amd64` image, replace `ghcr.io/replace-owner/...` and `https://openhands.internal` with the existing external server URL, and set an RWX-capable StorageClass for the workspace shared with that server at `/workspaces`. The manifest contains no Agent Server Service or Deployment. Create client secrets using `k8s/create-secrets.example.sh`, then:

```bash
kubectl apply -f k8s/orunassa-repair.yaml
kubectl -n orunassa-dev get pods
kubectl -n orunassa-dev logs deployment/repaird
```

No Ingress is created. Expose `repaird` only through your existing authenticated TLS gateway. The pods run as UID/GID 10001, drop all capabilities, use seccomp, disable service-account tokens, and have read-only root filesystems.

## Guarantees and boundaries

- One queue worker and one isolated clone per repair; duplicate fingerprints are rejected.
- OpenHands receives no Git push token, Flagsmith key, webhook secret, or Inngest persistence DSN.
- Maximum iterations, time, changed files, and diff lines are enforced. Repeated blockers stop.
- Tests, CI workflows, OpenAPI, deployment/production configuration, environment files, and keys are denied by autonomous policy.
- No automatic merge, production deployment, payment activation, or direct push to the default branch.
- Provider outage uses cached flag values; missing cache fails closed.
- All LLM, Docker, Kubernetes, GitHub, Flagsmith, Inngest, and mobile live checks remain NOT-RUN until executed against your services.

## Offline validation

```bash
cd assets/repair-runtime
python3 -m unittest discover -s tests -v
```

The 36-test suite exercises safe-off/outage flags, failure fingerprints, canonical verification, a simulated end-to-end fix, blocked test modification, signed/replayed webhooks, duplicate rejection, mandatory external OpenHands configuration, external-only Compose, macOS target/path behavior, temporary host-trigger logs, GitHub PR evidence/metadata, source-branch PR targeting, bounded scheduled scans, Docker-log filtering, resolved/outdated review exclusion, prompt-injection resistance, and unconfigured Inngest behavior. It does not claim a physical-mac run, live GitHub/Docker/scheduler/OpenHands execution, real PR creation, or mobile build.
