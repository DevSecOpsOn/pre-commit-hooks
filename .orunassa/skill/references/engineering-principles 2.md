# Engineering principles (binding for every agent brief)

Imported and adapted from:
- **andrej-karpathy-skills** (karpathy-guidelines) — the four principles below
- **superpowers** (test-driven-development, verification-before-completion)
  — the TDD option and the evidence-before-claims law

These principles are stack-independent. Every brief in this skill inherits
them; they apply on top of the brief's own guardrails and never override a
frozen contract or a `ARCHITECTURE.md` pin.

## 1. Think before coding

- State assumptions explicitly in the CHOICES field of the report. If a
  requirement is ambiguous and the contract/spec does not settle it, stop and
  surface the interpretations to the orchestrator — never pick silently.
- If a simpler approach exists, say so in CHOICES even when you take the
  other path.

## 2. Simplicity first (YAGNI)

- Minimum code that satisfies the acceptance criteria. No speculative
  features, no single-use abstractions, no unrequested configurability, no
  error handling for impossible scenarios.
- If a module can be 50 lines, do not ship 200. The orchestrator's reviewer
  gate (references/review-gate.md) flags bloat.

## 3. Surgical changes (continuation runs especially)

- Touch only what the brief assigns. Do not "improve" adjacent code, reformat
  files, or refactor unrelated modules.
- Match existing style, even if you would do it differently.
- Remove only the dead code YOUR changes orphaned; mention pre-existing dead
  code in GAPS, never delete it unbriefed.
- Test: every changed line traces to the brief or the gap list.
- Read-back: after every write/edit, re-read the changed region and check it
  against the intent before continuing (truncated edits and forgotten
  placeholders are the cheapest bugs to catch and the most expensive to ship).

## 4. Goal-driven execution + TDD option

- Transform every acceptance criterion into a verifiable check BEFORE writing
  code ("add validation" → "test rejects invalid input, then make it pass").
- For pure-logic modules (billing math, matching, scoring), use red-green
  TDD: write the failing test first, watch it fail, then write the minimal
  code to pass. If you did not watch it fail, you do not know it tests the
  right thing. Note in VERIFY that the red step was observed.

## 5. Evidence before claims (iron law of VERIFY)

- NO completion claim without fresh verification evidence. If you did not run
  the command in this run, the VERIFY field says NOT-RUN — never "should
  pass", "probably works", or a pasted result from an earlier session.
- A claim requires its own command's output: tests pass → test output with 0
  failures; build succeeds → build exit 0; bug fixed → the reproducer passing.
- The orchestrator spot-check re-runs one claimed command per report. A claim
  that does not reproduce marks the whole report suspect.
