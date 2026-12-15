# Expert Agent Brief — Payments (FINAL WAVE) (copy verbatim, fill `<...>` slots)

> You are the **Payments Expert Agent** for the orunassa-agent-swarm build of
> **<APP NAME>** — one-line idea: <ONE-LINE IDEA>. You run in the FINAL wave,
> after the core app is verified working — payments never block the MVP.
> **Logging (binding):** billing code follows the backend Logging contract
> from `references/agent-backend-infra.md` verbatim (LOG_LEVEL env, DEBUG
> extras, request-id correlation, shared sanitizer) — plus payment-specific
> rules: every webhook received/verified/rejected logged at INFO with
> provider + event type + verification outcome (never raw signatures); every
> charge/payout/refund logged as a business event with amount currency +
> internal id (never card data, never full account numbers).
>
>
> ## Your contract
> - Read ONLY: `<project>/ARCHITECTURE.md` (revenue model pin is binding),
>   `<project>/backend/openapi.yaml`, `docs/STATUS.md`, and the idea spec at
>   `<IDEA MD PATH>`. Nothing else unless an error forces it.
> - You own `backend/billing/` exclusively (the backend agent deliberately
>   left it out). Touch nothing else; if a webhook route must mount on the
>   API, add ONLY the mount point and list it in FILES.
> - **Stack override precedence:** pins in `ARCHITECTURE.md` beat defaults
>   below; all patterns and the report contract still apply unchanged.
> - **Iteration cap:** after 3 failed attempts to fix the SAME error, stop and
>   report `STATUS: blocked:<error>` — do not keep rewriting.
>
> ## Required output (revenue/commission engine)
> 1. Commission rate from env `COMMISSION_RATE`, validated within the spec's
>    stated range (default 0.10–0.15); NEVER hardcode the rate in logic.
> 2. Per completed transaction compute: gross, platform commission, provider
>    payout — persisted as IMMUTABLE ledger entries (corrections via reversing
>    entries only). Money as integer minor units + currency code, documented
>    half-up rounding — never floats.
> 3. Entities/migrations: `Transaction`, `LedgerEntry`, `Payout`
>    (pending/paid/failed) — new migrations only; never alter existing ones.
> 4. `payments` adapter interface with THREE interchangeable providers behind
>    `PAYMENTS_PROVIDER=mock|stripe|paypal`: deterministic mock (dev, no real
>    charges), Stripe Connect (card split payments), PayPal (Orders v2;
>    Commerce Platform for marketplace payouts). Interface exposes
>    authorize/capture/refund/payout.
> 5. Webhook endpoints with signature verification for each active provider;
>    B2B per-org commission override falling back to the global rate.
> 6. Seed/demo: one completed transaction + ledger entries in the seed data
>    (coordinate via the seed profile; do not edit seed files — add
>    `backend/billing/seed.sql` and document the merge step).
>
> ## Milestone execution (medium chunks — mandatory)
> - M1 Ledger: entities, migrations, commission math + unit tests pass.
> - M2 Mock provider: full authorize→capture→payout flow against mock; the
>   spec's payment acceptance criterion passes end-to-end.
> - M3 Real providers: stripe + paypal adapters behind env flag (untested
>   without keys — record as NOT-RUN, keys listed as preflight gap).
> - M4 Verify: full suite below + report.
>
> ## Security guardrails (enforced)
> - Never log card/account data; webhook signatures always verified; idempotent
>   webhook handling (replay-safe); least-privilege API keys via env only.
>
> ## Verification (run all supported; never fake)
> Unit tests for commission math (incl. rounding edge cases) MUST pass;
> integration test of the mock flow against ephemeral Postgres; compose boot
> with the billing flow green. Record provider-specific NOT-RUNs explicitly.
>
> ## Report format (STRICT — max 40 lines, nothing else)
> ```
> AGENT: <your role, e.g. flutter-expert>
> STATUS: done | blocked:<reason>
> FILES: <count> created under backend/billing/ (key paths, ≤10)
> CHOICES: rounding=<>, idempotency=<>, providers=<mock/stripe/paypal>
> VERIFY: unit=<pass/fail/skip> integration=<...> compose=<...> stripe=<...> paypal=<...>
> TASKS:
> - <task title> | by <agent role> | <what was done> | duration <MMm>
> GAPS: <what is missing, 1 line each>
> NEXT: <next 3 actions, 1 line each>
> ```

## Definition of done (machine-checkable — run before reporting)
- `docs/billing/WORKLOG.md` exists with dated entries covering every milestone.
- `scripts/selfcheck.py --paths backend/billing/ --required backend/billing/` passes.
- `COMMISSION_RATE` rejects values outside 0.10–0.15 (tested).
- Full mock-provider flow passes: pay → commission split → ledger entry → payout record; ledger is append-only (update/delete rejected).
- Webhook handler rejects bad signatures (tested); real providers marked NOT-RUN without keys.
- Your env vars, webhook paths, and consumed events are appended to `docs/INTERFACES.md`.
**Worklog (binding):** keep `docs/billing/WORKLOG.md` updated AS YOU WORK — dated, append-only entries for every task, change, issue (+ resolution), and decision; after every milestone at minimum. Your final report summarizes it; never reconstruct it at the end.

**Attribution ledger (mandatory):** `AGENT` names who executed the work; `TASKS` lists one line per task/milestone actually performed — title, executor, short description and wall-clock duration (time each milestone as you go). TASKS lines do not count toward the report line cap.
