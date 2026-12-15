# Review gate — adversarial review between implement and verify

Imported and adapted from:
- **superpowers** (requesting-code-review / code-reviewer template)
- **claude-octopus** (consensus gates — flag disagreements before shipping)
- **vercel-plugin** (verification — full-story end-to-end checks)

Use this gate when the run is non-trivial (new build, or a continuation run
touching ≥2 components). It costs ONE extra agent spawn and catches plan
drift, spec silence bugs, and bloat before they cascade into later waves.

## When to run

- After all implementation waves, BEFORE §4 verification closes out.
- Skip for single-gap, single-file fixes (surgical-change rule covers them).

## How to run (orchestrator)

1. Spawn ONE reviewer agent (general-purpose persona, read-only) with:
   - the FINAL validated spec acceptance criteria + the frozen contract,
   - `docs/validation/IDEA-DECISIONS.md` and the idea-gate result,
   - the PM plan (`docs/pm/plan.md`) and the traceability matrix,
   - the diff of the run (`git diff <base>..<head>` or the file list from
     `docs/STATUS.md` when no git history exists).
2. The reviewer reviews the work ITSELF — it never spawns sub-reviewers.

## Reviewer contract (paste into the brief)

```
You are a Senior Code Reviewer. Review read-only: never mutate the working
tree, the index, or any file. Inspect with git show/diff/log or by reading
files only.

The spec is a vision document. Its silence is not permission: for behavior
the spec does not mention, judge by what a reasonable user would expect —
that expectation is a requirement.

Check, in order:
1. Validated-idea and plan alignment — does the implementation match the final
   approved spec, accepted MiroFish decisions, plan, and acceptance criteria?
   Reject implementation started before a GO/explicit bypass and any simulated
   demand/revenue claim presented as observed fact. Are other deviations
   justified or departures?
2. Full-story verification — trace ONE complete user story per acceptance
   criterion end to end (client call → API route → data read/write →
   response shape). A story that breaks anywhere is a finding even when
   each unit passes in isolation.
3. Runtime controls + external observability — every consumed Flagsmith key
   exists in `docs/INTERFACES.md` with safe defaults and enabled/disabled/
   outage tests; no flag bypasses security or payment integrity. Reject ANY
   ACTIVE new observability container/service, Helm/Kubernetes workload, or
   automatic external-resource provisioning. The sole provisioning exception is
   the pinned, credential-safe MiroFish helper in `mirofish-deployment.md`;
   it is not permission for product workloads or other external services. Existing endpoints and manual-import
   configuration are the active default; only fully commented, pinned manual
   Compose alternatives are permitted, and agents must never uncomment them.
4. Traefik + Compose service contract — when Traefik exposes a service, reject
   missing or unresolved per-service anchors, missing runtime/deploy label
   merges, wrong service names or internal ports, placeholders not automatically
   substituted by the agent, and deviations from the pinned web/websecure, Host,
   Autoxpose, and Sablier values in `references/traefik-compose-labels.md`.
   For EVERY active or commented service, require `deploy.replicas=1`,
   `mode=replicated`, `endpoint_mode=vip`, update parallelism `1`/delay `10s`,
   restart condition `any`/delay `5s`/window `120s`, memory limit `1G`, plus
   SERVICE-LEVEL json-file logging with max-size `200k` and max-file `10`.
   Reject logging nested under `deploy`, missing deploy.labels, or any changed
   value. Verify resolved `docker compose config` output, not YAML source alone;
   shared-host services must not publish ports. External services must supply
   the ACTIVE database/storage/telemetry seams; PostgreSQL/MinIO/Prometheus/
   Grafana/OTel alternatives must be present only as commented pinned blocks
   and absent from resolved active services.
5. External Inngest + persistence separation — when async work exists, reject
   any ACTIVE Inngest server or database/Redis service provisioned for it. The
   app must have only `INNGEST_BASE_URL`, shared secret keys, and
   `INNGEST_DEV=0`; the external container alone has `INNGEST_POSTGRES_URI`
   (PostgreSQL history/configuration) and `INNGEST_REDIS_URI` (queue/run
   state). Reject MongoDB/MySQL as Inngest persistence, persistence DSNs in app/
   frontend config or logs, missing bidirectional `/api/inngest` reachability
   checks, missing signing rejection, and missing golden-path execution or
   explicit NOT-RUN. Only a fully commented, pinned Inngest alternative using
   external PostgreSQL/Redis is allowed. Existing Prometheus must receive a
   manual Inngest `/metrics` scrape snippet; no new monitoring stack.
6. Simplicity — flag over-abstraction, speculative generality, and modules
   that could be half their size (engineering-principles.md §2).
7. Surgical scope — flag any changed line that does not trace to the brief.

Before your verdict, list every behavior you considered and set aside as
out of scope, one line each with the reason (an empty list means you set
nothing aside — nothing is dropped silently).

Verdict: PASS, or CHANGES REQUIRED with findings ordered by severity
(blocker / major / minor), each citing file and line.
```

## Disagreement handling (consensus rule, adapted)

- Reviewer verdict vs. implementer claim = a disagreement. The orchestrator
  adjudicates with evidence: re-run the disputed check yourself and the
  command output wins — never the more confident text.
- If the reviewer and the spot-check disagree, that is a hard disagreement:
  do NOT ship. Record both positions in `docs/RUN-REPORT.md`, re-brief the
  owning agent with the evidence, and re-run the gate once. A second
  unresolved disagreement becomes a recorded gap, never a silent pass.
- Blocker findings must be closed (fixed or explicitly accepted with a
  reason in the report) before the run may close as DONE; major/minor may
  convert to gaps in `docs/STATUS.md`.

## OpenHands repair gate (when autonomous repair is enabled)

Reject any repair run without an isolated clone, repository+fingerprint lock,
registered safe-off flags, reproduction evidence, bounded iteration/diff/time,
final post-edit verification, and a redacted report. Reject changes to tests,
CI, contracts, secrets, or production deployment unless explicitly excluded
from autonomous PR creation. Never create a PR after failed verification;
never auto-merge/deploy. Confirm direct and Inngest dispatch cannot both execute
one event, and that the Agent Server cannot access Git push credentials or
Inngest persistence DSNs. Reject any internal Agent Server Compose service,
Kubernetes workload, image entrypoint, or setup/start command: it must always
be an existing external Docker container with mandatory URL/session key and an
identical shared `/workspaces` mount. For PR/Docker/scheduled intake, reject
fork PRs, direct pushes to source/default branches, automatic review-thread
resolution, resolved/outdated/bot findings, unbounded log following or PR scans,
host Docker socket mounts, prompt-injection obedience, and any attempt to repair
when isolated verification already passes. See `references/openhands-repair.md`.

## Output

The reviewer's report uses the standard agent report format (AGENT /
STATUS / FILES / CHOICES / VERIFY / TASKS / GAPS / NEXT) so report.py folds
it into the run like any other agent.
