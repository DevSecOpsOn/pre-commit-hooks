# Golden path — one condensed example run (read when unsure how phases fit)

Idea: "Service marketplace, B2C2B and B2B, 12% commission, Flutter + Go."

## 1. Intake → spec.md (generated, gate passed)

```markdown
# FixLocal
Marketplace connecting households/businesses to local service pros. B2C2B+B2B.
## User roles
- Customer: searches, books, pays, reviews
- Provider: profile, availability, accepts jobs, receives payouts
- Business/admin: org accounts, per-org commission override
## Core flows
- Customer: search → view profile → book → pay → review
- Provider: onboard → set availability → accept → complete → payout
## Platforms: flutter; Backend: yes
## Tech stack: all defaults (Go, PostgreSQL, Keycloak, MinIO, none-yet cloud)
## Features: auth, provider profiles, search/filter, booking, quotes,
  reviews, notifications(mock)
## Revenue model: B2C2B+B2B; commission 12%; customer pays platform,
  platform pays provider weekly
## Entities: User, ProviderProfile, Service, Booking, Quote, Review,
  Transaction, LedgerEntry, Payout
## Acceptance criteria
- curl -X POST :8080/bookings -d '{...}' → 201, body has booking id
- curl :8080/providers?trade=painter → 200, array ≥ 0
## Assumptions: single city; English only; push mocked
## External accounts: none for MVP (all mocked)
## Payments: mock-only
```

## 2. Contract freeze

- `ARCHITECTURE.md`: modules (api, domain, store, billing, storage), OSS rows
  (Postgres/MinIO/Keycloak/Redis only), revenue pin (12%, weekly payouts).
- `backend/openapi.yaml`: 14 endpoints (auth, providers, bookings, quotes,
  reviews, billing). `validate_openapi.py` → `OK: 14 paths, 11 schemas`.
- Assumptions trivial → no confirm-gate wait.

## 3. Waves

- Preflight: `preflight.py --components backend,flutter,infra` → backend GO,
  flutter DEGRADED (no SDK — recorded upfront as verification gap), infra GO.
- Wave 1 brief: backend template verbatim, slots filled (app=FixLocal,
  spec=spec.md). Agent runs M1→M4, report:
  `STATUS: DONE | FILES: 38 | VERIFY: go build PASS, go test PASS (14),
  compose healthz 200 | GAPS: FCM mocked | NEXT: real FCM keys`
- Probe: `contract_probe.py backend/openapi.yaml --base-url :8080` →
  `14 probed, 13 conformant, 1 skipped, 0 FAILED → Gate: OPEN`.
- Wave 2 brief: flutter template verbatim. Agent report:
  `STATUS: DONE | FILES: 52 | VERIFY: dart analyze PASS, flutter test PASS
  (9), apk NOT-RUN(no SDK — preflight predicted) | GAPS: app icon placeholder`

## 4. Verify + 5. Guardrails

- Integration: both acceptance criteria PASS via curl.
- Spot-check: re-ran `go test ./...` → PASS reproduced; re-ran
  `dart analyze` → reproduced.
- Feature coverage: 7/7 implemented (notifications = mock, per spec).
- Guardrails: 18 PASS, 1 FAIL (`.env.example` missing DB port) → fixed inline.

## 6. Close-out

`report.py --repo . --app FixLocal --reports backend.txt flutter.txt`
→ CHANGELOG.md, docs/RUN-REPORT.md, docs/STATUS.md (Implemented: 2 dated
entries; Remaining: FCM keys, app icon; Next: obtain FCM account, design icon).
User summary: 12 lines + links. Total agent reports consumed: 61 lines.
