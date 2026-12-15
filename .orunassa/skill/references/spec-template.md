# Spec template (orchestrator generates this when the user gives no .md)

Fill from the user's plain-language idea; apply defaults in [brackets] silently.
Keep it under 80 lines — this file is the input to `scripts/parse_idea.py` and
the ONLY product description the expert agents will ever read. Precision here
is what keeps agents fast and unconfused.

## How to expand a one-line idea (orchestrator guidance)

1. **User roles**: derive every actor implied by the business model (e.g. a
   marketplace idea implies at minimum: customer, provider, admin).
2. **Core flows**: for each role, write the 1–3 journeys the MVP must support
   end-to-end, as numbered steps ("customer searches → views profile → books").
3. **Features**: convert flows into concrete features with nouns and verbs —
   "provider sets weekly availability", never "manage availability stuff".
4. **Entities**: name the data model nouns (User, ProviderProfile, Booking,
   Review) — the backend agent builds its schema from this list.
5. **Assumptions**: every interpretation you invented goes in the Assumptions
   section. Agents treat the spec as truth; the report surfaces assumptions to
   the user. Never leave an ambiguity unrecorded.
6. **Out of scope**: push everything non-MVP to "Later" so agents don't build it.

```markdown
# <App Name>

<One paragraph: what it is, who pays, who uses, business model (B2C/B2B/etc.).>

## Market and acquisition hypotheses
- Beachhead segment + geography: <initial narrow customer/user group>
- Problem and current alternative: <pain + how users solve it today>
- Value proposition/differentiation: <observable reason to switch>
- Acquisition channels/message: <initial hypotheses, not proven results>
- Evidence: <dated user/public sources, or "unvalidated assumption">

## User roles
- <role 1>: <what they do in the app, one line>
- <role 2>: <...>

## Core flows
- <role>: <step 1> → <step 2> → <step 3>
- <role>: <...>

## Platforms
- [flutter | react-native | web | any combination]   # default: flutter
- Backend: [yes | no]               # default: yes

## Tech stack
- Mobile: <override or "default">
- Backend: <override or "default">
- Database: <override or "default (PostgreSQL)">
- Auth: <override or "default (OIDC/Keycloak)">
- Storage: <override or "default (MinIO/S3)">
- Cloud target: <aws | azure | gcp | none-yet>   # default: none-yet
- Deployment mode: <self-contained (default) | shared-host>
- **Technology pins (must-use, binding):** <verbatim list from the idea —
  e.g. "Web Push Protocol (VAPID) for backend notifications"> — each pin
  lands in ARCHITECTURE.md and overrides the matching default/adapter>

## Design inspiration (optional but recommended)
2-4 apps/sites whose look & feel you like + one line each on WHAT you like
(color energy, card style, playful/serious mood, navigation pattern). The
designer extracts patterns — it never copies. Brand colors/logo if you have them.


## Features (MVP scope only, max 7)
- <concrete feature 1>
- <concrete feature 2>

## Revenue model
- Business model: <B2C | B2B | B2C2B | marketplace | subscription | none>
- Platform commission: <NN>%   # default for marketplaces: 10–15%, pick one value
- Money flow: <who pays whom for what, one line — e.g. "customer pays platform; platform pays provider minus commission">
- Payout cadence: <per-job | weekly | monthly>   # default: weekly

## Entities
- <Entity1>: <2–4 key fields>
- <Entity2>: <...>

## Acceptance criteria (MVP is "functional" when)
# Machine-checkable format — the orchestrator executes these verbatim in the
# integration check. Use EITHER:
#   GIVEN <state> WHEN <action> THEN <observable result>
# OR:
#   <curl command> → <expected status + key field>
- <criterion 1, e.g. "curl -X POST localhost:8080/bookings -d '{...}' → 201, body has booking id">
- <criterion 2>

## Assumptions (orchestrator-invented, user should verify)
- <assumption 1>
- <assumption 2>

## External accounts needed (agent cannot create these — record as preflight gaps)
- <e.g. Firebase/FCM project for push, Stripe and/or PayPal business account
  for real payments, Apple Developer / Google Play for store signing, OIDC
  tenant for production auth — or "none for MVP; all mocked">

## Payments
- Providers: <mock-only | stripe | paypal | stripe+paypal>   # default: mock-only for MVP
- <note any regional constraints, e.g. "PayPal required for EU customers">

## Constraints
- <compliance, offline, budget, timeline — or "none stated">

## Later (out of MVP scope)
- <deferred features>
```
