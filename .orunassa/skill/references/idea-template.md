# idea.md — How to Describe Your Project So the Swarm Builds It Right First Try

> **Why this file matters:** the swarm builds *exactly* what you describe —
> correctly. The #1 cause of a wrong result is a vague idea, not a bad agent.
> Spending 20 focused minutes on this file is the cheapest quality lever that
> exists. Fill every section you can; mark unknowns as `TBD` rather than
> leaving them blank (blank = agent guesses; TBD = agent asks or states an
> assumption).
>
> **Writing rules that pay off:**
> 1. **Flows over features.** "A customer books a painter and pays after the
>    job" teaches agents more than a feature list ever will.
> 2. **Verifiable sentences.** Every "the app should…" must be checkable by a
>    human looking at the running app. Bad: "fast and friendly". Good: "the
>    customer sees confirmed bookings in a 'Upcoming' tab".
> 3. **Name things once.** Pick ONE word per concept (customer/provider/
>    booking) and use it everywhere — these names land in the database, API,
>    and every screen.
> 4. **Scope ruthlessly.** 5–7 MVP features maximum. Everything else goes to
>    "Later" — the swarm builds all of "MVP", so a bloated MVP = a slow,
>    shallow build.

---

## 1. The one-liner
One sentence: **who** does **what** with this app, and **why it's better**.
> Example: "Homeowners book vetted local tradespeople (painters, mechanics,
> electricians) and pay securely after the job is done."

## 2. The problem
2–4 sentences: what hurts today, for whom, and how they cope now. This is
what the PM agent uses to prioritize — make the pain concrete.

## 3. Users & roles
List every role with ONE canonical name and what they can do:
| Role (canonical name) | Description | Key permissions |
|---|---|---|
| `customer` | person requesting a service | browse, book, pay, review |
| `provider` | tradesperson offering services | manage profile, accept/decline bookings, receive payouts |
| `admin` | platform operator | moderate users, resolve disputes, see metrics |

> Tip: roles become login types, database enums, dashboard layouts, and E2E
> test personas. Three roles is plenty for an MVP.

## 4. Core flows (the most important section)
Describe 3–5 end-to-end journeys, step by step, using your canonical names:
> **Flow 1 — Booking:** customer browses providers → opens a provider profile
> → picks a date/time → confirms → provider accepts or declines → on accept,
> booking becomes `confirmed` → after the job, customer marks it `done` →
> payment is captured → both sides can review.

> Tip: every arrow in a flow becomes either an API endpoint or a screen.
> Name the STATES things pass through (`pending → confirmed → done`) — the
> database engineer and designer both build from them.

## 5. Platforms
Check what you need: ☐ Flutter app ☐ React Native app ☐ Web app ☐ Backend only
> Tip: fewer platforms = faster, higher-quality first build. Web + one mobile
> platform is a common MVP sweet spot. All frontends are web-viewable anyway.

## 6. MVP features (5–7 max, in priority order)
For each: one sentence of what + one of why it matters to a flow.
1. Provider discovery with search + filters (needed for Flow 1)
2. Booking lifecycle with state transitions (Flow 1 core)
3. …

## 7. Acceptance criteria (how you'll verify it works)
Write 3–7 testable statements, one per core flow at minimum:
> - GIVEN a seeded provider exists, WHEN a customer books an available slot,
>   THEN the booking appears as `pending` in the provider's dashboard.
> - WHEN a provider declines, THEN the customer is notified and the slot
>   becomes available again.

> Tip: these become the traceability matrix rows — every criterion will be
> traced to an endpoint, a screen, and a passing test. Vague criteria =
> untraceable = treated as gaps.

## 8. Revenue model (skip if none)
☐ B2C ☐ B2C2B ☐ B2B — commission ___% (default 10–15% for marketplaces)
Who pays whom, and when? (e.g. "customer pays platform at booking; provider
receives payout minus commission after `done`")
Payments provider for testing beyond mock: ☐ none (mock only) ☐ Stripe ☐ PayPal

## 8b. Beachhead, acquisition & evidence (hypotheses are welcome)
- Narrow first user/customer segment and geography; who pays (if different)?
- Current alternative and the strongest reason to switch.
- First 1–3 acquisition channels and the message to test.
- Dated customer/public evidence you already have; label everything else as an
  assumption. MiroFish will rehearse these hypotheses, not prove them.

## 9. Design inspiration (optional but powerful)
2–4 apps/sites whose look you like + WHAT you like (color energy, card style,
playful/serious mood). Brand colors/logo if you have them.
> Example: "Airbnb — warm, card-driven, big photography. Not Corporate Blue."

## 10. Technology pins, accounts & constraints
**Must-use technologies** — write them as plain sentences, one per line, saying
WHERE they apply (backend / mobile / web / infra). These become BINDING pins
in `ARCHITECTURE.md`: the agents swap the default for your choice without
changing how they work.
> Examples:
> - "Use the Web Push Protocol (VAPID) in the backend for notifications"
> - "Use MongoDB for the product catalog instead of PostgreSQL"
> - "Use WebSockets (Socket.IO) for the live order tracking"
> - "Deploy to my existing Docker host (shared-host mode)"

**Forbidden tech:** anything the agents must NOT use (e.g. "no Firebase").

**External accounts you'll provide keys for** (maps, SMS…), or write "none".
Other hard constraints: deadline, budget, team skills.

> Tip: pin the CAPABILITY, not just the brand — "Web Push Protocol (VAPID)"
> beats "push notifications" because it tells the backend exactly which
> mechanism to implement and which library family to pick.

## 11. Explicitly OUT of scope
What the app will NOT do in this version. Prevents the swarm from
"helpfully" building things you'll have to delete.
> Example: "No social login (Google/Apple). No chat. No multi-city."

## 12. Assumptions you're making
Anything you're unsure the swarm will infer correctly — say it here so it
becomes a decision, not a silent guess.

---

### Quick self-check before handing this file over
- [ ] Every role, entity, and state uses ONE consistent name
- [ ] Every core flow names its states explicitly
- [ ] MVP features ≤ 7, each tied to a flow
- [ ] Every acceptance criterion is testable by looking at the running app
- [ ] Out-of-scope section is non-empty
- [ ] No blank sections (TBD is fine; blank is not)
