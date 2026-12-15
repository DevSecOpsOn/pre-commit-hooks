# Execution Flow — Agent Order and Outcomes

This is the canonical execution map of the swarm. Read it at intake; follow the
wave order exactly. A wave never starts before its gate condition is met.

## Diagram

```mermaid
flowchart TD
    A([Idea .md or plain-language idea]) --> B{Spec exists?}
    B -- no --> C[Generate spec.md from template<br/>quality gate: testable acceptance criteria]
    B -- yes --> C2[Validate spec quality]
    C --> V[PRE-WAVE 0: MIROFISH IDEA VALIDATION<br/>seed + scenarios + raw report + decisions<br/>users, acquisition, monetization, MVP scope]
    C2 --> V
    V --> VG{Idea gate:<br/>GO or explicit BYPASS?}
    VG -- no --> V
    VG -- yes --> D[Wave 0: PROJECT MANAGER<br/>docs/pm/plan.md — MoSCoW, risks, wave plan, Flagsmith rollout registry]
    D --> E[ORCHESTRATOR: contract freeze<br/>ARCHITECTURE.md + openapi.yaml + design/tokens.json<br/>INTERFACES.md seeded with Flagsmith keys + external telemetry seams<br/>validate_openapi.py must pass]
    E --> F{User confirms<br/>contract?}
    F -- no --> E
    F -- yes --> G[Wave 1, parallel:<br/>DATABASE ENGINEER + BACKEND API]
    G --> G1[DB M1 first: docs/db/SCHEMA-CONTRACT.md<br/>then schema, migrations, indexes, seed, docs/db/]
    G --> G2[Backend: endpoints matching frozen openapi.yaml<br/>auth, Inngest jobs, Flagsmith from M1, /metrics + OTLP<br/>store layer built against SCHEMA-CONTRACT.md]
    G1 --> H
    G2 --> H{GATE: contract_probe.py<br/>every operation probed}
    H -- CLOSED --> G2
    H -- OPEN --> I[Wave 2, parallel — infra takes priority slot]
    I --> I1[INFRA/DEVOPS: deploys the VALIDATED backend<br/>compose, dual CI GitHub+Gitea, GHCR images,<br/>Helm + helmfile on real k3d/vcluster]
    I --> I2[FLUTTER and/or REACT NATIVE<br/>placeholder skeleton, frozen-contract client,<br/>5-locale i18n, Flagsmith, E2E per role]
    I --> I3[WEB FRONTEND React+Vite+Tailwind+OG<br/>same guarantees + Playwright]
    I --> I4[EXTERNAL OBSERVABILITY ONLY<br/>existing OTLP/Prometheus/Grafana/Tempo/Loki/Mimir<br/>manual-import RED dashboards + alerts; NO deployments]
    I1 --> J
    I2 --> J
    I3 --> J
    I4 --> J{ORCHESTRATOR verify:<br/>integration boot, golden paths,<br/>Schemathesis fuzz, spot-checks}
    J -- gaps --> K[Targeted fix briefs<br/>3-strike cap per error]
    K --> J
    J -- pass --> L{Spec has<br/>Revenue model?}
    L -- yes --> M[Wave 3, FINAL: PAYMENTS<br/>immutable commission ledger 10–15%,<br/>mock/Stripe/PayPal, webhook verification]
    L -- no --> N[Note skip in STATUS.md]
    M --> O
    N --> O[FINAL REPORT<br/>CHANGELOG.md + docs/RUN-REPORT.md + docs/STATUS.md<br/>screenshots in docs/screenshots/]
```

## Wave summary

| Wave | Agent(s) | Gate to enter | Outcome |
|------|----------|---------------|---------|
| pre-0 | Orchestrator + existing MiroFish instance or managed Docker/Helm setup | Spec quality gate passed; existing runtime and credentials available | Raw simulation report, normalized validation, decision ledger, final approved spec; simulated claims remain hypotheses |
| 0 | Project Manager | Idea gate GO or explicit BYPASSED | `docs/pm/plan.md` — scope, risks, wave plan, Flagsmith rollout registry, scrum alignment |
| — | Orchestrator (contract freeze) | PM plan | Frozen `openapi.yaml` + `ARCHITECTURE.md` + `design/tokens.json`; user-confirmed |
| 1 | Database Engineer ∥ Backend API ∥ UI/UX Designer | Contract frozen | Working API matching the contract; schema/migrations/seed documented in `docs/db/` |
| gate | `scripts/contract_probe.py` | Wave 1 reports API reachable | OPEN → Wave 2; CLOSED → backend fix brief |
| 2 | Infra/DevOps (first slot) ∥ Flutter ∥ React Native ∥ Web ∥ Observability | Gate OPEN + design system ready | Deployed validated backend, dual CI, GHCR images, k8s-validated Helm; apps with skeleton screens, i18n, registered Flagsmith controls, E2E; existing external observability configuration only |
| — | Orchestrator verification | Wave 2 reports in | Golden paths per role, Schemathesis fuzz, spot-checks; gaps → fix briefs |
| 3 (FINAL) | Payments | Core verified + Revenue model in spec | Commission ledger, mock/Stripe/PayPal, webhooks; skipped otherwise |
| — | Final report | Always | `CHANGELOG.md`, `docs/RUN-REPORT.md`, `docs/STATUS.md` |

## Wave handoff checklist (what must exist before the next step)

- **Spec → Wave 0:** `validate_idea_gate.py` prints `IDEA GATE OPEN`; raw MiroFish report + provenance + normalized findings + decision ledger exist for COMPLETED runs, or an explicit user-approved bypass exists; final spec reflects accepted changes and non-trivial approvals.
- **Wave 0 → freeze:** `docs/pm/plan.md` complete; every spec feature has a MoSCoW row and every runtime-controllable component/flow has a Flagsmith rollout row.
- **Freeze → Wave 1:** `validate_openapi.py` prints OK; `ARCHITECTURE.md`, `design/tokens.json`, `docs/INTERFACES.md` (glossary + Flagsmith registry + external telemetry seams filled), and `scripts/smoke.sh` committed; user confirm gate passed when required.
- **Wave 1 → Wave 2:** `contract_probe.py` prints `Gate: OPEN`; `docs/db/SCHEMA-CONTRACT.md` published; both Wave-1 agents passed their Definition of done.
- **Wave 2 → verification:** every Wave-2 agent passed its Definition of done; `scripts/smoke.sh` passes against the compose stack; `docs/INTERFACES.md` has no duplicate names; every flag has enabled/disabled/outage tests; no observability deployment artifact exists.
- **Verification → Wave 3:** golden paths green per role; Schemathesis fuzz clean; spot-checks done; Revenue model section exists (else record the skip).
- **Any wave → report:** `scripts/report.py` run; STATUS.md shows implemented/remaining/next; user saw the ≤5-line status.

## Invariants (never violated)

1. **Stage-gate status after EVERY wave** — report.py refreshes CHANGELOG /
   RUN-REPORT / STATUS.md and the user sees a ≤5-line status. No silent waves.
2. **Payments never block the MVP** — Wave 3 is always last.
3. **Exclusive ownership** — no two agents write the same path:
   PM→`docs/pm/`, DB→`backend/db/`+`docs/db/`, Backend→`backend/` (minus
   billing/db), Infra→`deploy/` (minus observability)+compose+CI+root `Makefile`+`docs/infra/`,
   Flutter→`app_flutter/`, RN→`app_rn/`, Web→`web/`,
   Observability→`deploy/observability/`, Payments→`backend/billing/`,
   Designer→`design/`.
4. **Iteration cap** — 3 failed attempts on the same error → `STATUS: BLOCKED`.
5. **Never fake verification** — un-runnable checks are marked NOT-RUN with the
   reason.
