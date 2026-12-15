# Pre-implementation idea validation with MiroFish (binding for new ideas)

Use MiroFish (https://github.com/666ghj/MiroFish) to rehearse product,
customer, acquisition, and monetization hypotheses BEFORE Wave 0. Its output
is simulated decision support, not customer research, market sizing, a demand
forecast, or proof of willingness to pay. Never present simulated agents as
real people or simulated conversion/revenue as observed results.

Integration baseline inspected: upstream commit
`7657031ac01184afe2cb220f5ee3545573b5e843`. MiroFish accepts PDF/Markdown/
TXT seed material and a natural-language prediction request, runs a multi-agent
simulation, and generates a report. It is AGPL-3.0. Its documented setup needs
Node.js 18+, Python 3.11–3.12, uv, an OpenAI-SDK-compatible LLM, and Zep Cloud.
Recheck the upstream README/API at run time; do not invent commands or fields.

## Activation and reuse

- Run for every NEW product idea before PM planning, architecture, design, or
  implementation. Reverse-engineering intake also passes through this gate
  after its spec is synthesized.
- On continuation runs, reuse the previous gate for bug fixes and implementation
  details. Re-run when target users, value proposition, acquisition, pricing/
  revenue, core scope, or acceptance criteria materially change.
- A user may explicitly bypass the gate. Record who approved, why, date, and
  the resulting risk; never silently convert NOT-RUN into success.

## Privacy, licensing, and runtime boundary

- Prefer an existing user-approved MiroFish instance. If none is configured,
  run `python3 scripts/mirofish_setup.py setup --target auto` to deploy the
  pinned image on an existing Docker host or an explicitly selected Kubernetes
  context. Read `references/mirofish-deployment.md` first. This limited managed
  deployment never creates a cloud cluster/account, LLM account, or Zep account.
  If no supported runtime or existing credentials are available, produce the
  seed and simulation brief, mark the run NOT-RUN, give exact setup instructions,
  and stop at the gate. Installation alone never makes a run COMPLETED.
- Credentials stay in the environment or the user's protected MiroFish `.env`
  (mode `0600`); never copy keys into the product repository, reports, prompts,
  logs, Helm values, command arguments, or the skill. The setup helper passes
  Kubernetes Secret data only through stdin.
- Submit only user-authorized material. Remove secrets, personal data, customer
  records, confidential credentials, and unnecessary proprietary detail. Do not
  use the public demo for non-public ideas. Record the destination instance and
  applicable retention/deletion action without printing credentials.
- Using an unmodified separate MiroFish service does not mean copying its code
  into the product. If code is copied, modified, or exposed as a modified network
  service, flag AGPL-3.0 obligations for human review before distribution.

## Procedure

1. **Build the evidence packet.** Write `docs/validation/mirofish-seed.md` from
   the current spec plus user-provided or public, dated market evidence. Clearly
   label `Observed evidence`, `User assumptions`, and `Open questions`; include
   source URLs/documents and dates for external facts. Never invent evidence to
   make the simulation look realistic.
2. **Write the simulation brief.** Write
   `docs/validation/mirofish-brief.md` with target geography and time horizon,
   initial personas, current alternatives, value proposition, channels, pricing,
   and the decisions the run must inform. Ask for a baseline plus 2–4 bounded
   scenarios, as appropriate: narrower beachhead segment, alternative onboarding/
   MVP scope, acquisition message/channel, and pricing/packaging. Start with a
   small run; MiroFish warns that simulations can consume significant LLM usage.
3. **Execute through the instance's current UI or documented API.** Health check
   only when authorized (`GET /health` in the inspected baseline). Preserve the
   actual prediction request and generated report. No fabricated run IDs,
   personas, rounds, confidence values, or results.
4. **Record provenance.** Write `docs/validation/MIROFISH-RUN.md` with status,
   timestamp, MiroFish source URL and version/commit, instance identifier (no
   secrets), model, simulation/round configuration, seed/brief paths, raw report
   path, and limitations. Save the raw report under `docs/validation/`.
5. **Normalize feedback.** Write `docs/validation/VALIDATION.md` separating
   simulated observations from evidence-backed facts. Cover: problem severity,
   beachhead users/personas and jobs-to-be-done, differentiation, adoption and
   switching barriers, acquisition channels/messages, payer and willingness-to-
   pay hypotheses, monetization/pricing, scope to keep/defer/remove, conflicting
   signals, and real-world experiments with pass/fail thresholds. Link every
   material claim to the raw report or an external source.
6. **Turn findings into decisions.** Write
   `docs/validation/IDEA-DECISIONS.md` with one row per material recommendation:
   `| ID | recommendation | accept/modify/reject | rationale | exact spec change |
   validation experiment |`. Apply accepted/modified changes to `spec.md`:
   users, flows, value proposition, acquisition, revenue, features, acceptance
   criteria, Later, and Assumptions. Preserve the original as
   `docs/validation/spec-before-validation.md`.
7. **Close the gate.** Set `Gate: GO`, `REVISE`, or `STOP` in IDEA-DECISIONS.
   Non-trivial changes to payer, target user, core problem, revenue model,
   platforms, or MVP scope require explicit user approval before GO. REVISE
   loops through steps 1–6; STOP prevents implementation. PM starts only after
   GO (or an explicitly recorded BYPASSED decision).
8. **Verify mechanically.** Run
   `python3 scripts/validate_idea_gate.py --project <project-root>`. A completed
   MiroFish run needs a raw report, provenance, normalized findings, decisions,
   and GO. A bypass needs explicit user approval and reason. NOT-RUN, REVISE,
   and STOP are closed gates, not failures of the validator itself.

## Required file skeletons

`MIROFISH-RUN.md`:

```markdown
# MiroFish run
Status: COMPLETED | NOT-RUN | BYPASSED
Timestamp: <ISO-8601>
Source: https://github.com/666ghj/MiroFish
Version/commit: <actual value or unknown>
Instance: <non-secret identifier>
Model/configuration: <actual values or unknown>
Seed: docs/validation/mirofish-seed.md
Brief: docs/validation/mirofish-brief.md
Raw report: docs/validation/<actual-report>.md
Privacy/retention: <what was sent and retention/deletion action>
Limitations: <simulation and evidence limitations>
User approval: <required only for BYPASSED>
Reason: <required for NOT-RUN/BYPASSED>
```

`VALIDATION.md` must contain these exact headings:

```markdown
# Idea validation
## Evidence and simulation boundary
## Target users and problem
## Value proposition and differentiation
## User/customer acquisition
## Monetization and pricing
## MVP scope and acceptance criteria
## Conflicts, risks, and unknowns
## Real-world experiments
```

`IDEA-DECISIONS.md`:

```markdown
# Idea decisions
Gate: GO | REVISE | STOP | BYPASSED
User approval: <approval reference/date for non-trivial changes or bypass>

| ID | Recommendation | Decision | Rationale | Exact spec change | Experiment |
|----|----------------|----------|-----------|-------------------|------------|
| V1 | <finding> | accept/modify/reject | <why> | <change or none> | <real test> |
```

## Handoff to PM and architecture

The PM reads the final spec, IDEA-DECISIONS, and unresolved real-world
experiments; it carries accepted scope into MoSCoW/traceability and unresolved
assumptions into `docs/ASSUMPTIONS.md`. The contract freeze uses only the final
approved spec. Acquisition and monetization hypotheses stay measurable in
STATUS/RUN-REPORT; they are not silently converted into factual market claims.
