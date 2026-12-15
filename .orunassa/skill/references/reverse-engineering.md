# Reverse-engineering pipeline (conditional — ONLY on explicit RE request)

Imported and adapted from **zhaoxuya520/reverse-skill** (MIT) — routing
contract, scope gate, and the triage→static→dynamic→synthesis workflow,
re-targeted from exploit/CTF work to one goal: **produce the `spec.md` +
`ARCHITECTURE.md` the swarm consumes at intake** to rebuild the target as a
clean-room implementation.

## Trigger (binding — never invoked otherwise)

Invoke ONLY when the user explicitly asks to reverse engineer, decompile,
rebuild, clone, or re-create an existing app/binary/APK/web system they do
not have the spec for. Ordinary "build me X" requests go straight to normal
intake — this pipeline NEVER runs for them.

## Stage 0 — Scope contract (mandatory BEFORE any analysis)

Write `docs/re/scope.md`: target (path/URL/package), what is authorized
(static analysis, dynamic execution, network capture), what is OFF-limits
(credentials, personal data, third-party systems, anti-tamper circumvention
for redistribution), and the legal basis (own app, licensed, interoperability
research). **No analysis action before this file exists.** Circumventing DRM/
license checks to redistribute is never in scope; understanding behavior to
re-implement interoperably is.

## Stage 1 — Triage (≤30 min, cheap)

Identify the target type and pick the tool row — never load all tools:

| Target | Static tools | Dynamic tools | What to extract |
|---|---|---|---|
| APK/Android app | jadx/apktool, androguard | emulator + logcat, mitmproxy | screens/flows, API endpoints, local storage keys, permissions |
| iOS binary | class-dump, Hopper/IDA free | jailbroken sim or frida (authorized only) | view hierarchy, endpoints, entitlements |
| Web app/JS bundle | source maps, js-beautify, AST grep | browser devtools + network HAR | routes, API calls, state shape, feature list |
| Desktop/native bin | strings, Ghidra/IDA/radare2 | strace/ltrace, procmon | protocols, file formats, feature inventory |
| API/protocol | openapi if exposed, packet capture | mitmproxy, Wireshark | endpoints, payloads, auth scheme, error shapes |
| Database/system | schema dump, config files | query logs | entities, relationships, business rules |

Missing tool → report the gap and proceed with the strongest available
method (preflight rule); never fake analysis depth.

## Stage 2 — Static analysis

Map structure WITHOUT executing: modules, screens/routes, data models,
dependencies, hardcoded config (record, never exfiltrate secrets — note
`secret of type X present at Y` and move on). Output: `docs/re/static-map.md`.

## Stage 3 — Dynamic analysis (only if scope authorizes)

Run the target in an isolated environment (emulator/container/sandbox — the
CTF-Sandbox-Orchestrator pattern from the source repo: disposable, no host
access). Capture: golden-path flows per user role, real request/response
pairs (sanitized), state transitions. Output: `docs/re/dynamic-log.md`.

## Stage 4 — Synthesis (THE deliverable)

Convert findings into swarm intake artifacts, using the swarm's own
templates — never invent new formats:

1. **`spec.md`** per `references/spec-template.md`: user roles, core flows
   per role (from dynamic golden paths), MVP features (observed features
   minus deliberate exclusions), data entities (from static models), and
   acceptance criteria phrased as OBSERVABLE behavior ("given X, the system
   responds Y"), not implementation details.
2. **`ARCHITECTURE.md` draft**: module boundaries + data model sketch inferred
   from the target, with a `## Reverse-engineered` section recording source
   target, analysis depth, coverage estimate (% of flows observed), and
   open questions — these become HIGH-impact entries in `docs/ASSUMPTIONS.md`
   at Wave 0.
3. Everything NOT observed is marked `UNVERIFIED` in the spec — the spec
   quality gate treats it as missing and fills from defaults with explicit
   assumption entries. Never present guesses as observed behavior.

## Clean-room rule (binding)

The synthesis describes WHAT the system does, never copies HOW: no decompiled
code, no copied assets/strings beyond factual identifiers (endpoint names,
field names — facts needed for interoperability). The swarm then builds an
original implementation from the spec.
