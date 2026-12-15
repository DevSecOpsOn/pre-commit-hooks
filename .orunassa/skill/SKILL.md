---
name: orunassa-agent-swarm
description: >
  Token-efficient multi-agent swarm for contract-first multi-platform MVPs
  from an idea or spec. Orchestrates Flutter, React Native, React web,
  Python/Go backends, infra, and observability against a frozen OpenAPI
  contract. Includes MiroFish validation with managed Docker/Helm setup,
  Wave-0 Flagsmith OSS, external Inngest and observability, dual GitHub/Gitea CI, GHCR, Helm/helmfile,
  k3s/vcluster, i18n, and revenue engine. Stack overrides use ARCHITECTURE.md.
  Includes OpenHands SDK/Agent Server autonomous repair for Python, Go, API,
  Flutter, and React Native with signed CI intake, safe-off flags, isolated
  clones, bounded fixes, final verification, and PR-only delivery. Use to
  build a cloud-swappable MVP, override its stack, or automate build repair.
---

# Orunassa Agent Swarm

Orchestrate expert subagents to turn one idea `.md` into a functional,
multi-platform MVP (mobile, web, backend, observability) — open-source-first,
cloud-swappable, secure by default, and always closing with a documented
report. **Every step is designed to spend the fewest tokens possible: read
only what is needed, brief agents once, get structured short reports back.**

**Skill version:** see `VERSION` (semver) and `CHANGELOG.md`. Any edit to
this skill MUST bump VERSION and add a dated CHANGELOG.md entry — this is how
you track what changed between downloads.

## Version banner (binding — first action on EVERY activation)

Read the bundled `VERSION` file first; apart from that read, before any task
analysis, repository inspection, planning, tool execution, agent spawn, or file
edit, emit exactly one short
user-visible line: `Orunassa Agent Swarm v<X.Y.Z>`. This applies to new builds,
continuation/maintenance runs, repair, reviews, and questions about the skill.
The banner is the current local bundle version only: never call it latest,
compatible, or up to date without separate fresh evidence. Do not repeat it for
every stage. Also record the same version in `docs/STATUS.md` and the final
`docs/RUN-REPORT.md` whenever a project run produces those files, so later
continuation runs can identify which workflow/rules generated the result.

## Token-efficiency rules (binding)

1. Never re-read a file you already have; never read a whole reference when a
   section suffices. `grep`/`sed -n` for targeted reads.
2. Agent briefs are **one-shot**: copy the expert brief from `references/`,
   fill the `<...>` slots from the parsed idea, spawn **in background**, do
   not message again unless the agent reports a blocker.
3. Agent reports are capped by contract: agent / status / files / verification /
   task ledger / gaps — max ~40 lines each (TASKS lines excluded). Enforce this
   in the brief (it is already written in).
4. Reuse templates verbatim instead of regenerating boilerplate.
5. No web research unless the idea file names an unfamiliar required tool.
6. Verification = build/analyze/test commands only — no exploratory QA.
7. Sync the user at stage boundaries with one line each ("scaffold done,
   2 experts running") — not per tool call.
8. **Iteration cap (binding on every agent):** after 3 failed attempts to fix
   the SAME build/test error, the agent stops, reports `BLOCKED` with the
   error, and waits. Retry loops are the #1 token sink — never let an agent
   grind. The orchestrator decides: fix the contract, re-brief, or record a
   gap.
9. **Medium chunks, never big-bang:** every agent works in milestones
   (M1 scaffold → M2 core → M3 features → M4 verify), committing and
   self-verifying after EACH milestone — errors surface in small diffs, not
   in a 200-file landslide. The orchestrator splits work the same way: more
   than 5 MVP features or a report of BLOCKED → decompose into sequential
   continuation runs (§4b) instead of one overloaded brief.
10. **Self-check before reporting (binding on every agent):** run
    `scripts/selfcheck.py --paths <owned dirs> --required <key deliverables>`
    and only report DONE when it prints `SELFCHECK PASS`. A FAIL means fix —
    never report around it.
11. **Interface registry (binding):** `docs/INTERFACES.md` is the single
    source for cross-agent names — env vars (`<APP>_<SERVICE>_<SETTING>`),
    non-contract endpoints, Inngest events, Flagsmith keys, glossary terms.
    Register a name there BEFORE using it; never invent one ad hoc.
12. **One shared smoke test:** `scripts/smoke.sh` is the canonical boot check.
    Beyond boot, it runs 1 E2E request PER USER ROLE (e.g. customer + vendor)
    against the real API — auth/serialization breaks surface in seconds, not
    at the end of a wave.
    Each agent appends its golden-path step in the marked block; verification
    runs this one script — no per-agent boot rituals.
    Demo data is part of testability: `fixtures/demo.json` (exported from the
    seed) covers every entity/state plus populated and zero-data personas, and
    every frontend ships an offline `DEMO_MODE` that runs the full screen flow
    against it.
13. **ADRs for shared decisions:** any cross-agent or hard-to-reverse call
    (auth model, money representation, tenancy, deploy target, state library)
    gets an ADR in `docs/adr/` per `references/adr-template.md` — immutable
    once accepted; per-agent choices stay in that agent's DECISIONS.md.
14. **Worklog (binding on every agent):** each agent keeps a running
    `docs/<agent>/WORKLOG.md` — dated, append-only entries for every task
    started/finished, change made, issue hit (with resolution), and decision
    taken, updated AS IT WORKS (after every milestone at minimum), not
    reconstructed at the end. Format: `## YYYY-MM-DD` → `- [task] done:
    <what>` / `issue: <what> → <fix>` / `decision: <what> (why)`. **First
    entry is a compliance anchor:** restate your owned paths, the contract
    files you read (with versions — e.g. openapi.yaml commit, schema-contract
    v2), and your binding constraints in 3-5 lines. The orchestrator spot-
    checks this entry; a missing/wrong anchor means the agent is working from
    wrong inputs — stop it early, not after M4. The final report summarizes
    the worklog; the worklog is the audit trail.
15. **Engineering principles (binding on every agent):** every brief inherits
    `references/engineering-principles.md` — think before coding (surface
    assumptions in CHOICES), simplicity first (YAGNI), surgical changes
    (every changed line traces to the brief), goal-driven execution with the
    red-green TDD option for pure-logic modules, and the iron law of VERIFY:
    no completion claim without fresh evidence from THIS run.
16. **Error once (binding):** every NEW integration error found becomes a
17. **Assumption registry with gate (binding):** `docs/ASSUMPTIONS.md` is the
    single registry for assumptions. EVERY agent logs each assumption BEFORE
    implementing on top of it: `| date | agent | assumption | impact
    high/low | status open/resolved | resolution |`. An assumption with
    impact HIGH blocks its wave until the orchestrator resolves it (ask the
    user, or apply an explicit default recorded with the reason) — agents
    never build on an open HIGH assumption. The PM seeds the file from the
    spec's Assumptions section in Wave 0; the orchestrator re-checks it at
    every stage gate.
18. **Read-back rule (binding):** after writing or editing a file, re-read
    the changed region and check it against the intent BEFORE moving on —
    catches truncated edits, forgotten placeholders, orphaned imports.
    Seconds per file; cheaper than debugging a bad write downstream.

    `references/troubleshooting.md`-style entry in the same run (symptom →
    cause → fix), appended to the project's `docs/<agent>/WORKLOG.md` AND to
    the project troubleshooting notes; consult those notes BEFORE fix attempt
    #2 on any integration error.

## Workflow

### 0. Reverse-engineering branch (CONDITIONAL — only on explicit RE request)

If and ONLY if the user asks to reverse engineer, decompile, rebuild, clone,
or re-create an existing app/binary/APK/web system they have no spec for:
spawn the **reverse engineer agent** (`references/agent-reverse-engineer.md`)
BEFORE Wave 0. It runs the pipeline in `references/reverse-engineering.md`
(scope contract → triage → static → dynamic → synthesis) and delivers
`spec.md` + a draft `ARCHITECTURE.md`. Then continue at §1 treating those as
user-supplied intake — the contract freeze validates and amends the drafted
ARCHITECTURE.md as usual, and the RE coverage gaps enter
`docs/ASSUMPTIONS.md` as HIGH-impact items. This branch NEVER activates for
ordinary "build me X" requests.

### 1. Intake (cheap)

**No `.md` provided?** First offer `references/idea-template.md` — the
guided idea file (12 sections + self-check) that maximizes first-try
accuracy; a user who can fill it produces a near-optimal spec. If the user
prefers to just describe the idea in plain language, write `spec.md` at the
project root using
`references/spec-template.md` (≤80 lines, defaults applied silently, expansion
guidance inside the template), tell the user in one line that it was created,
then proceed with it as the spec.

**Spec quality gate (mandatory before spawning ANY agent).** Whether the spec
was user-supplied or generated, verify it answers all five: (1) who are the
user roles, (2) what are the core flows per role, (3) what are the concrete
MVP features, (4) what are the data entities, (5) what acceptance criteria
define "functional". Conditional sixth: if the idea involves payments or a
marketplace (B2C/B2B/B2C2B), the spec MUST also state the revenue model —
business model type, platform commission (default range 10–15%, one value),
money flow, payout cadence. If any answer is missing, fix the spec FIRST — fill gaps
from the template's expansion guidance and record every invented detail under
Assumptions. Never spawn an agent against a spec that fails this gate: agents
treat the spec as ground truth, so every ambiguity you leave in becomes
wasted agent tokens and divergent output. List the assumptions in your
stage-boundary sync so the user can correct course cheaply.

Read the idea `.md` **once** with `scripts/parse_idea.py` (prints the
section map; ~50 lines of output) instead of loading the raw file when it is
long. Confirm: app name, target platforms (`flutter`, `react-native`, `web`,
or any combination — default `flutter`), backend needed (default yes), deploy
target (default local+k8s).

**Preflight (mandatory, before any spawn):** run
`scripts/preflight.py --components backend,flutter,infra` (adjust to the
target platforms; add `web` when a web app is in scope, `k8s` when the deploy
target includes Kubernetes). GO → proceed; DEGRADED → proceed but record the
verification gap UPFRONT in STATUS.md Remaining (not as a surprise at M4);
NO-GO → do not spawn that component's agent at all. Never discover a missing
toolchain mid-run — that wastes a full agent's tokens.

If unsure how the phases fit together end-to-end, read
`references/example-run.md` (one condensed golden-path run) — imitate it.

If the file lacks a required field, apply the default and note it in the
report — do NOT interrupt the user unless the idea itself is unintelligible.

### 1b. MiroFish idea validation (mandatory for new ideas, BEFORE Wave 0)

Follow `references/idea-validation-mirofish.md` before PM planning,
architecture, design, or implementation. Reuse an approved MiroFish instance or
run `scripts/mirofish_setup.py setup --target auto` for managed setup on an
existing Docker host or explicitly selected Kubernetes context; follow
`references/mirofish-deployment.md`. Never create cloud infrastructure or
LLM/Zep accounts. Rehearse the target users, value proposition, acquisition,
monetization/pricing, and MVP scope. Produce the evidence seed, simulation brief, run provenance,
raw report, normalized findings, and a decision ledger. Apply accepted changes
to `spec.md`; non-trivial changes require explicit user approval. Simulated
feedback is hypothesis generation, not proof of demand or revenue.

Run `scripts/validate_idea_gate.py --project <project-root>`. Only `GO` opens
Wave 0. `NOT-RUN`/`REVISE`/`STOP` leaves the gate closed with manual next steps;
an explicit user-approved `BYPASSED` decision is the only alternative. Reuse the
gate for implementation-only continuations, but re-run it when users, value
proposition, acquisition, monetization, core scope, or acceptance criteria
materially change. Reverse-engineered specs also pass through this gate.

### 2. Wave 0 — Project Manager (mandatory, runs FIRST after idea validation)

Spawn the PM agent from `references/agent-project-manager.md` before ANY
other work: it decomposes the spec into prioritized work items (MoSCoW),
assigns each to a wave+agent, writes the risk register, and drafts the
scrum-master alignment note in `docs/pm/plan.md`. It runs FIRST on every new
idea and FIRST again whenever a new feature/task/issue enters scope. It owns
`docs/pm/` only — zero code, zero contract files — so it can never conflict
with other agents. Its plan MUST include the Flagsmith rollout registry:
every runtime-controllable component/flow gets a stable key, owner, safe
offline default, enabled/disabled behavior, and rollout/rollback intent before
implementation starts. Proceed to the contract freeze only after its report says
the plan covers every spec feature and the flag plan is present.

### 2b. Contract freeze (orchestrator, ≤1 page + OpenAPI + tokens)

Write ALL of these files in the project root before any agent spawns:

- `ARCHITECTURE.md` — module boundaries, data model sketch, the
  **deployment mode pin** (`external-services` DEFAULT — database, storage,
  auth, Flagsmith, and OpenHands Agent Server are EXTERNAL services via
  `DATABASE_URL`, `S3_ENDPOINT`, `OIDC_ISSUER`, `FLAGSMITH_ENV_KEY`, optional
  `FLAGSMITH_API_URL`, and mandatory `OPENHANDS_SERVER_URL`. OpenHands always
  runs in an existing external Docker container with a shared `/workspaces`
  mount; agents never provision, start, stop, or reconfigure it.
  When async work exists, pin an existing EXTERNAL Inngest container or
  Inngest Cloud per `references/inngest-external.md`: the app uses
  `INNGEST_BASE_URL`, shared secret keys, and `INNGEST_DEV=0`; the external
  container alone uses its own PostgreSQL `INNGEST_POSTGRES_URI` and Redis
  `INNGEST_REDIS_URI`. App business repositories may use PostgreSQL, MongoDB,
  or MySQL, but MongoDB/MySQL are NEVER Inngest persistence backends.
  Relevant OSS alternatives (PostgreSQL, MinIO/S3, Inngest, Prometheus,
  Grafana, OTel Collector, etc.) are written as COMMENTED, pinned Compose
  reference blocks for the user to uncomment manually later; agents never
  activate them. Even a manually activated Inngest block must use EXTERNAL
  PostgreSQL/Redis.
  **Compose deployment + logging policy (mandatory for EVERY service in EVERY
  Compose file/override, including commented manual alternatives):** under
  `deploy`, pin one replica, `replicated` mode, `vip` endpoint mode, update
  parallelism `1` with `10s` delay, restart condition `any` with `5s` delay and
  `120s` window, and memory limit `1G`; preserve `deploy.labels`. At SERVICE
  level, configure `json-file` logging with `max-size: "200k"` and
  `max-file: "10"`. Never nest `logging` under `deploy`. Use
  `references/compose-external-services-example.md` as the exact expanded YAML.
  **Observability is EXTERNAL-ONLY in ACTIVE agent-generated configuration:**
  send data through `OTEL_EXPORTER_OTLP_ENDPOINT` and integrate existing
  `PROMETHEUS_URL`, `GRAFANA_URL`, and `GLITCHTIP_DSN`. Agents NEVER activate
  observability containers, Helm releases, accounts, projects, or servers;
  missing resources get manual setup instructions only. See
  `references/compose-external-services-example.md`.
  Register all seams in `docs/INTERFACES.md`; preflight warns which are unset.
  Or `shared-host` →
  `references/deployment-shared-host.md`: existing `compose2swarm` network,
  Traefik LB, shared DB containers, `DOCKER_SECRET_DB` secrets), and the
  **OSS→cloud mapping table** actually used (`grep` only the relevant rows
  from `references/oss-cloud-map.md` — never load the whole table into
  context; delete unselected rows from the copy you write). If the spec has a
  Revenue model section, pin it here too: business model, commission rate
  (single value within the spec's range, default 10–15% for marketplaces),
  money flow, and payout cadence — agents treat this pin as binding.
  Copy every **Technology pin** from the spec verbatim into a `## Technology
  pins` section here — each pin names WHERE it applies (backend/mobile/web/
  infra) and overrides the matching default or adapter; for capabilities with
  no existing adapter (e.g. Web Push/VAPID), pin the library family to use
  (e.g. `web-push` for Node, `pywebpush` for Python, Go `webpush-go`) so the
  agent never researches at build time. Pin **Flagsmith OSS** as the default
  feature-flag provider for backend and every frontend, with runtime
  evaluation, cached last-known values, and per-flag safe outage defaults.
- `backend/openapi.yaml` — the **complete API contract**: every endpoint,
  request/response schema, auth scheme, error shape. This is the single
  source of truth for client and server alike; a sketch is NOT sufficient.
  Derive it directly from the spec's flows, features, and entities.
  **Mandatory API conventions (identical across ALL endpoints):** list
  endpoints use one cursor-pagination envelope — `{ "items": [...],
  "next_cursor": string|null }` with `?cursor=` + `?limit=` params; errors
  use one envelope — `{ "error": { "code": string, "message": string,
  "details": object|null } }` on every non-2xx; filtering/sorting params are
  named `?status=`, `?q=`, `?sort=` consistently; all enums are declared in
  component schemas (frontends switch on them; no free-text states).
- `design/tokens.json` — **design tokens** (colors incl. seed, spacing scale,
  typography, radii) that EVERY frontend layer consumes, eliminating
  cross-platform visual drift. Derive from the spec's branding hints; default
  to one seed color + Material 3 tonal scale when unspecified.
- `docs/INTERFACES.md` — the **interface registry**, created from
  `references/interface-registry.md`. Fill the glossary NOW with canonical
  entity/role/state names from the spec (kills cross-platform naming drift).
  Copy the PM's Flagsmith plan into the flag table NOW: key, owner, safe
  offline default, enabled/disabled behavior, and rollout/rollback. No agent
  may consume an unregistered key or invent one mid-wave. Add the Flagsmith
  and external-observability env seams. When async work exists, register the
  signed `/api/inngest` route and app-facing `INNGEST_BASE_URL`, event/signing
  keys, and `INNGEST_DEV=0`; register `INNGEST_POSTGRES_URI` and
  `INNGEST_REDIS_URI` separately as EXTERNAL-CONTAINER-ONLY settings, never
  app/frontend configuration. Agents append only NEW env vars and events;
  flag changes require an orchestrator-approved dated registry note.
  Also copy `scripts/smoke.sh` into the project here so every wave extends one
  script.

**Validate before freezing (mandatory):** run
`scripts/validate_openapi.py backend/openapi.yaml`. It must print `OK` —
a broken contract poisons every downstream agent at once. Fix and re-run
until it passes; only then commit all freeze files as read-only for the agents.

**Confirm gate:** if the spec was generated from a plain-language idea AND its
Assumptions section is non-trivial, show the user the assumptions + contract
summary and wait for "go" before spawning. If the spec was user-supplied or
assumptions are trivial, proceed without waiting.

### 3. Scaffold + implement (TWO WAVES, contract-first)

**Pre-spawn slot check (mandatory):** after filling a brief's `<...>` slots,
verify no `<` placeholder remains (`grep -n '<[A-Z]' brief.txt` must be
empty). A mis-filled slot fails the agent confusingly and wastes a full run.

**Wave 1 — backend/data layer FIRST.** Spawn the backend agent together with
the database engineer (they run in parallel; the DB engineer publishes
`docs/db/SCHEMA-CONTRACT.md` in their M1 so the backend is never blocked, and
the backend builds its store layer against that contract). The UI/UX
designer also runs in Wave 1: it expands `design/tokens.json` into a full
design system, writes the screen specs (`design/screens/*.md`) that Wave-2
frontends must implement — no frontend starts without them — and writes
`design/MASTER.md` per `references/design-pipeline.md` (**mandatory:** a
Stitch `DESIGN.md`'s colors + typography ALWAYS feed MASTER.md verbatim when
one exists; otherwise MASTER.md derives from the frozen tokens). Data persistence
(schema, migrations, entities) and endpoints implementing the frozen
`openapi.yaml` must exist before anything consumes them. Backend M1 also wires
the Flagsmith adapter and its offline defaults; feature work implements the
frozen flag registry rather than adding flags ad hoc.

**Contract-conformance probe (mandatory before Wave 2):** when Wave 1 reports
the API reachable, boot the stack (the compose file may not exist yet — infra
lands in Wave 2 — so run Postgres plus the API binary per `docs/db/RUNBOOK.md`
and `backend/.env.example` if needed) and run
`scripts/contract_probe.py backend/openapi.yaml --base-url http://localhost:8080`
— it mechanically probes EVERY operation against the contract (no judgment
calls). Then validate the demo data teaches the right shapes:
`scripts/validate_fixtures.py backend/openapi.yaml fixtures/demo.json` must
also exit 0. `Gate: OPEN` only when BOTH pass → spawn Wave 2. `Gate: CLOSED`
→ send the backend/DB agent a targeted fix brief with the FAIL lines FIRST —
never let mobile agents implement against a non-conformant server or drifted
fixtures.

**Wave 2 — infra deploys first, then frontend apps in parallel, only after the probe passes.**
Spawn the infra/DevOps agent to wire compose/CI/Helm and deploy the validated
backend, plus one background subagent per target platform (mobile and/or web). All frontend
agents build their API clients against the committed `backend/openapi.yaml`
ONLY — never invent an endpoint. If they need an endpoint that doesn't exist,
they report it as a gap; they do not improvise. Every frontend wires its
Flagsmith provider in M1 and implements only registered flags with runtime
updates, cached values, and safe outage defaults. Styling follows
`references/design-pipeline.md`: each frontend queries the vendored
ui-ux-pro-max engine with ITS stack (`--stack flutter` / `react-native` /
`react` / `html-tailwind`) against `design/MASTER.md` values, so Web, React
Native, and Flutter ship the same UX polish — never hand-port styles. If the runtime limits
parallelism (e.g. 2 agent slots), prioritize: infra first (it unblocks real
deploys), then mobile platform(s), web next — or follow the user's stated
priority.

The full execution map (mermaid diagram, gates, ownership invariants) lives in
`references/execution-flow.md` — consult it whenever wave order is in doubt.

Use the brief templates **verbatim** (fill slots only):

| Wave | Need | Brief template |
|------|------|----------------|
| −1 (CONDITIONAL) | Reverse engineer (only on explicit RE request; produces spec.md + ARCHITECTURE.md draft) | `references/agent-reverse-engineer.md` |
| 0 (FIRST) | Project manager (scope, MoSCoW, risks, Flagsmith rollout plan, scrum alignment) | `references/agent-project-manager.md` |
| 1 | Backend API | `references/agent-backend-infra.md` |
| 1 | Database engineer (schema, migrations, indexes, seed) | `references/agent-database-engineer.md` |
| 1 | UI/UX designer (design system, screen specs, assets) | `references/agent-uiux-designer.md` |
| 2 | Infra/DevOps (compose, dual CI, GHCR, Helm — deploys the validated backend) | `references/agent-infra-devops.md` |
| 2 | Flutter app | `references/agent-flutter-expert.md` |
| 2 | React Native app | `references/agent-react-native-expert.md` |
| 2 | Web app (React+Vite+Tailwind+OG) | `references/agent-web-frontend.md` |
| 2 | External observability (existing OTel/Prometheus/Grafana/Tempo/Loki/Mimir; manual-import config only) | `references/agent-observability-expert.md` |
| 3 (FINAL) | Payments/commission engine | `references/agent-payments-expert.md` |

Wave 3 runs LAST, after the core app is verified — payments never block the
MVP. It is skipped entirely when the spec has no Revenue model section (note
the skip in STATUS.md).

**Stage-gate status (mandatory at the end of EVERY wave, not just the final
report):** after each wave completes, (1) collect that wave's agent reports
(each MUST include AGENT + TASKS attribution — title, executor, description,
duration per task; reject and re-request reports missing them),
(2) run `scripts/report.py` to refresh `CHANGELOG.md`, `docs/RUN-REPORT.md`,
and `docs/STATUS.md`, (3) when the user tracks work in ClickUp, run
`scripts/export_clickup.py` (CSV always; `--sync` when the shell has
`CLICKUP_API_TOKEN` and the project root has `clickup.config.json` with the
List ID) so external task tracking mirrors STATUS.md,
(4) show the user a ≤5-line status: what is now
implemented, what remains, what the next wave/step is. No wave ends silently.

The observability agent runs in Wave 2 (it needs the API's `/metrics` and
OTLP exporter to exist). It integrates ONLY existing external services and
produces manual-import dashboards/rules; it never deploys or auto-provisions
observability. If runtime parallelism is limited, priority order:
mobile platform(s) → web → observability — or follow the user's priority.

**Offline-decoupling option (Wave 2 productivity):** frontend agents may run a
Prism mock server from the frozen contract (`npx @stoplight/prism-cli mock
backend/openapi.yaml`) when the real API is unreachable — mismatches surface
as mock-vs-real diffs at the integration check.

Worktree isolation per the swarm-workspace skill when a shared git repo is in
play; otherwise each agent owns a top-level directory (`app_flutter/`,
`app_rn/`, `web/`, `backend/`) to avoid conflicts. When a web app is in scope,
pin the serving seam in ARCHITECTURE.md: backend-served SPA (Go `embed` /
FastAPI StaticFiles) for local dev — default — vs. separate static hosting
for production.

**Review gate (adversarial, before verify closes out):** for non-trivial runs
(new build, or a continuation touching ≥2 components), run ONE read-only
reviewer agent per `references/review-gate.md` — it checks plan alignment,
traces each acceptance criterion as a full user story end to end (client →
API → data → response), and flags bloat and out-of-scope edits. Reviewer vs.
implementer disagreements are adjudicated with evidence (re-run the check;
output wins), never by confidence. Blockers must close before the run may be
DONE; majors/minors may convert to STATUS.md gaps. The reviewer also rejects
unregistered Flagsmith keys, missing enabled/disabled/outage tests, any flag
that bypasses security/payment integrity, ANY observability deployment artifact
or automatic external-resource provisioning (except only the pinned MiroFish
helper in `references/mirofish-deployment.md`), and any ACTIVE Inngest or
persistence service provisioned for it. It also rejects MongoDB/MySQL Inngest
persistence, leaked container-only DSNs, and missing bidirectional connectivity,
signing-rejection, or golden-path evidence/NOT-RUN.

### 4. Verify (deterministic + spot-checked)

**Determinism (binding):** tests must be reproducible — fixed random seeds,
frozen clock (freezegun or equivalent), no dependence on dict/loop ordering
or wall-clock time. CI runs the test suite TWICE in the same job; any
difference between the two rounds is a FAILURE (flaky = bug, fix or quarantine
with a recorded reason — never ignore).

Evidence before claims (iron law, from
`references/engineering-principles.md` §5): every PASS in this section comes
from a command run in THIS run — anything not executed is recorded NOT-RUN,
never inferred. First run `scripts/smoke.sh` against the booted stack — it is the shared
boot gate every wave extended; a FAIL stops verification here. When `k6` is
available, follow with `k6 run scripts/k6-smoke.js` (p95 < 800ms, errors < 1%). Then, per
platform, run only: format check, static analyze, unit/widget tests,
release-mode build for **both** Android and iOS where the toolchain exists
(note skipped targets in the report — never fake a result). Backend: tests +
container build. **Flagsmith gate (mandatory):** for every registered flag,
run enabled, disabled, and Flagsmith-unreachable tests; verify runtime changes
need no redeploy, last-known/safe defaults work, and no auth, authorization,
tenant-isolation, audit, or payment-integrity control can be disabled. Record
PASS/FAIL/NOT-RUN per owning component. **External Inngest gate (when async
work exists):** resolved Compose/Helm/Kubernetes contains no ACTIVE Inngest or
PostgreSQL/Redis service provisioned for it. Verify app→`INNGEST_BASE_URL`,
external Inngest→signed `/api/inngest`, invalid-signature rejection, and one
golden-path function; each is PASS with evidence or NOT-RUN with exact network/
credential/sync gaps. Confirm the external administrator's separate PostgreSQL
history/configuration and Redis queue/run-state persistence, never MongoDB/
MySQL, and keep both DSNs out of app/frontends/logs. Supply an Inngest
`/metrics` scrape snippet for existing Prometheus. **External observability
gate:** scan Compose/Helm/Kubernetes and CI changes for any new observability
workload or automatic provisioning — any hit is a BLOCKER. Only read-only
checks against existing services count as live verification; otherwise record
NOT-RUN and the manual setup/import action. Confirm every agent report shows
its Definition-of-done checks passing (rerun `scripts/selfcheck.py` yourself
on one agent's paths as the spot-check).

**Visual review gate (mandatory when a UI exists):** open the golden-path
screenshots in `docs/screenshots/` and COMPARE them against
`design/screens/*.md` + the anti-bland rules. Reject screens that are
default-styled flat lists with no hero element, and send the offending
frontend a targeted design-fix brief citing the screen spec it violated.
What gets inspected gets done — never accept "functional but bland".

**Design QA pass (quality ceiling):** after the visual gate passes, spawn the
UI/UX designer ONE more time with the screenshots + `design/STYLE-GUIDE.md`:
it scores each screen against its own spec (hierarchy, spacing rhythm, color
energy, state coverage), writes `design/QA-REVIEW.md`, and issues at most ONE
polish brief per frontend with the top-3 highest-impact fixes (never a
rewrite list). This is a polish pass, not a redesign — one iteration only. If a toolchain (Flutter SDK/Xcode/Gradle) is absent, run the
strongest available static check and record the gap.

**Integration check (orchestrator):** boot the compose stack and execute one
**full user story** per acceptance criterion from the spec, traced end to end
(client call → API route → data read/write → response shape) — a story that
breaks anywhere is a failure even when each unit passes in isolation (curl
against the running API; a mobile-side check if a runnable build exists).
Then run
**Schemathesis** contract fuzzing against the API if the backend agent did
not already (`schemathesis run backend/openapi.yaml --base-url
http://localhost:8080 --checks all --max-examples 50`) — record findings.
**Mock-vs-real parity (mandatory when the API is reachable):** run a Prism
mock from the frozen contract and diff N golden endpoints (one per role)
mock-vs-real; a divergence is a CONTRACT bug — fix it in the backend BEFORE
any frontend continues against the mock.
Confirm each frontend delivered its **E2E golden-path test per user role**
(integration_test/Maestro/Playwright) with a PASS/FAIL/NOT-RUN per role.
Record each as PASS/FAIL/NOT-RUN.

**Spot-check (anti-hallucination, mandatory):** for each agent report claiming
a PASS, re-run ONE of the claimed commands yourself and compare. If a claim
does not reproduce, mark the whole report suspect, re-verify its remaining
claims, and note the discrepancy in `docs/RUN-REPORT.md`. Never forward an
unverified claim as fact.

**Feature coverage (anti-under-reporting):** agents can under-report gaps, so
cross-check yourself: one line per spec feature — implemented / partial /
absent — based on the delivered tree, not on agent claims. Include this list
in `docs/RUN-REPORT.md`.

**Traceability matrix (anti-wrong-thing, mandatory):** the PM creates
`docs/pm/traceability.md` in Wave 0 — one row per spec acceptance criterion:
`| criterion | endpoint(s) | screen(s) | test/E2E | status |`. The
orchestrator fills endpoint columns at contract freeze; frontend agents fill
screen columns; verification fills test columns and status. A criterion with
an EMPTY endpoint column at freeze means the contract misread the spec — fix
the contract, not the code. At final verification, every criterion must trace
to a passing test or an explicitly recorded gap: nothing ships untraced.

### 4b. Continuation + maintenance runs (diff-based, cheapest path to DONE)

This skill works on EXISTING projects too — bug fixes, troubleshooting, new
features, and gap-closing on anything it built (or any repo that has the
docs). Classify the request first:

- **Bug fix / troubleshooting:** read `docs/STATUS.md` + the owning agent's
  `docs/<agent>/WORKLOG.md` (the issue may already be logged with context) +
  `references/troubleshooting.md` (match the error pattern BEFORE fix attempt
  #2). Reproduce minimally, spawn ONE targeted fix brief to the owning agent
  of the affected path only. After the fix: the agent logs it in its worklog
  (`issue: <what> → <fix>`) and `scripts/report.py --resolve <term>` clears it.
- **New feature:** same as a new idea but scoped — the PM agent re-runs
  (Wave 0) to place it in MoSCoW + the traceability matrix AND registers its
  Flagsmith key/default/owner/rollout before implementation, the contract gets
  a versioned delta (openapi.yaml additions validated again), then only the
  waves the feature touches run (a UI-only feature never respawns infra).
- **Gap closing / continue build:** proceed per the numbered flow below.

When the user asks to continue a previous run (gaps exist in
`docs/RUN-REPORT.md`), do NOT respawn everything:

1. Read `docs/STATUS.md` FIRST — it is the source of truth for what is
   implemented, what remains, and what is next (never re-derive from code or
   chat history). Cross-reference with the previous report's GAPS/NEXT.
2. **Re-run the PM agent FIRST** (Wave 0) with the new feature/task/issue
   text: it re-plans `docs/pm/plan.md`, refreshes the scrum-master alignment
   note, and re-prioritizes. Only then dispatch work.
3. For each gap, decide the owning agent; re-brief ONLY that agent with the
   gap list + pointer to the frozen contract. Unchanged components are not
   touched.
4. If a gap requires a contract change, amend `openapi.yaml`, re-validate
   with `scripts/validate_openapi.py`, then re-brief every consumer of the
   changed endpoints only.
5. Re-run §4 verification only for touched components, then close out with
   `scripts/report.py --amend-last --resolve "<gap text closed this run>"`
   (repeat `--resolve` per closed gap) so STATUS.md and CHANGELOG stay clean.

### 5. Security & compliance pass (orchestrator, checklist)

Apply `references/guardrails.md` as a checklist against the produced code
(secrets scan, auth model, transport security, dependency pinning, storage,
logging PII). Fix trivial violations inline; record the rest as gaps.

### 6. Report (ALWAYS — non-negotiable close-out)

Run `scripts/report.py` with the collected per-agent results to (re)generate:

- `CHANGELOG.md` — every change this run, grouped by agent.
- `docs/RUN-REPORT.md` — from `references/report-template.md`: what was
  built (with per-component "executed by"), **task ledger** (one row per
  task/milestone: title, who executed, description, wall-clock duration —
  merged verbatim from each agent's TASKS block, never invented),
  verification matrix (incl. skipped/failed with reasons), security
  checklist outcome, **gaps**, and **next steps to a functional MVP**
  (ordered, actionable).
- `docs/STATUS.md` — **the source of truth for work tracking**, regenerated
  every run with three sections: **Implemented** (accumulates across runs,
  dated per run), **Remaining to implement** (merged open gaps), **Next
  steps / stages**. Never edit it by hand: close items by re-running
  `report.py --resolve "<gap text>"` when a gap is verified done. Any human or
  agent asking "where is the project?" reads THIS file — not chat history,
  not CHANGELOG.

Present the report summary to the user in ≤15 lines + file links, following
`references/communication-style.md`: lead with the outcome/action, number
multi-step asks, restate run state, end with ONE concrete next action — and
never celebrate an unverified claim.

## Stack overrides (binding)

Users may override any stack choice (framework, language, DB, auth, storage,
cloud target) in the spec's "Tech stack" section or in the chat request.
Overrides flow through **exactly one channel**: the orchestrator records them
in `ARCHITECTURE.md` and fills the brief `<...>` slots accordingly.

**Never edit the expert briefs to change the stack.** The briefs' behavior —
architecture patterns, security guardrails, verification contract, report
format — is stack-independent and must stay verbatim. Each brief already
contains an override-precedence clause: a pin in `ARCHITECTURE.md` beats the
brief's stated defaults, while every pattern and guardrail still applies. This
keeps agent behavior identical across stacks; only the technology choices
change. Record every accepted override (and any rejected one + reason) in
`docs/RUN-REPORT.md`.

## Autonomous build repair (OpenHands SDK + Agent Server)

For autonomous failure detection and repair across Python, Go, APIs, Flutter,
and React Native, follow `references/openhands-repair.md` and use the complete
`assets/repair-runtime/` bundle. Detection is event-driven (local verify, CI
webhook, one-shot GitHub PR review findings, bounded Docker-log capture, or a
scheduler-invoked one-shot PR scan), never an unbounded file-watching/write loop.
Use `automation_trigger.py` for `github-pr`, `docker-log`, and `scheduled-review`
intake. PR findings create a separate verified PR targeting the source PR branch,
never a direct push or automatic review resolution. Fork PRs, resolved/outdated
threads, and log captures without failure indicators are rejected/skipped. All
sources still require isolated reproduction and final verification. OpenHands edits only
an isolated clone; the controller reproduces the failure, enforces Flagsmith
and diff policy, reruns canonical verification after the last edit, and only
then opens a PR. OpenHands Agent Server is ALWAYS an existing EXTERNAL Docker
container reached through `OPENHANDS_SERVER_URL`; agents and setup NEVER create,
start, stop, or reconfigure it. It must share the repair workspace volume at the
identical `/workspaces` path. No auto-merge/deploy or host Docker socket.
Register the six `openhands_*` flags and repair Inngest events before use; all flags default OFF.
Direct mode works locally; external Inngest dispatch is optional and must never
duplicate direct execution. Live integrations are NOT-RUN until fresh evidence
exists. iOS still requires a macOS/Xcode runner.

## Stack doctrine

Open-source-first, every component chosen from `references/oss-cloud-map.md`
so it swaps to a managed cloud equivalent by config only (e.g. MinIO→S3,
PostgreSQL→RDS/Cloud SQL, Keycloak/OIDC→Cognito/Entra, Redis→ElastiCache,
Flagsmith→AWS AppConfig/Azure App Configuration, OpenTelemetry→existing vendor
backends, Docker/K8s→EKS/AKS/GKE). Flagsmith OSS is the default runtime control
plane from Wave 0 through verification. Durable execution uses an existing
external Inngest container or Inngest Cloud; its own PostgreSQL/Redis
persistence stays external and separate from app business data, and agents
never provision it. Observability is external-only: agents send telemetry and
supply configuration/manual-import assets but never deploy or auto-provision
observability services. Multi-arch: mobile targets Android+iOS;
all application container images documented for
`docker buildx --platform linux/amd64,linux/arm64`.
