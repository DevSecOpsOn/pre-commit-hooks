# Mobile design references (pinned — the designer's source material)

The designer and mobile agents draw from THESE references, not from unaided
memory. Read only the sections relevant to the screen at hand.

## Authoritative baselines (always apply)
1. **Material 3** (m3.material.io) — default design language for Android and
   cross-platform: navigation patterns (bar/drawer/rail), component behavior,
   motion specs, elevation, color roles. Flutter implements it natively.
2. **Apple Human Interface Guidelines** (developer.apple.com/design) — iOS
   conventions: tab bars, modal sheets, navigation stacks, safe areas, gesture
   expectations (swipe-back, long-press), Dynamic Type. Mandatory because apps
   ship to iOS even when the design language is Material.
3. **Platform adaptation rule:** one design system, two platform dialects.
   Structure (screens, hierarchy, content) is shared; interaction chrome
   follows the host platform (e.g. back affordance top-left + swipe-back on
   iOS, navigation bar/system back on Android).

## Platform navigation matrix (designer MUST follow)
| Screen type | Mobile pattern | Notes |
|---|---|---|
| 3–5 top-level destinations | Bottom navigation bar (tabs) | icons + labels from `design/assets`; active tab tinted |
| >5 destinations or admin-ish | Navigation drawer | last resort — prefer restructuring to ≤5 tabs |
| Drill-in detail | Stack push with back affordance | iOS: swipe-back; Android: system back + up arrow |
| Create/edit flows | Modal sheet (iOS) / full-screen dialog (Android) | always cancelable, keyboard-aware |
| Onboarding / welcome | Paged carousel with skip | persisted "seen" flag |
| Secondary grouping inside a tab | Top tab bar or segmented control | 2–4 segments max |
Never invent a fifth pattern; every screen maps to one row.

## Component conventions
- **Flutter:** Material 3 widgets (`NavigationBar`, `Card`, `FilledButton`,
  `BottomSheet`) themed from `design/tokens.json` via `ThemeData`.
- **React Native:** themed components from the kit (`_kit.md`) built on
  NativeWind/Tamagui-style tokens — NEVER one-off styled `View`s; spacing,
  radii, and colors come from the shared tokens so RN matches Flutter/web.
- **Lists:** keyset-paginated, skeleton loaders, pull-to-refresh, empty state
  with illustration + CTA (from the designer's state matrix).
- **Touch:** targets ≥ 44pt (iOS) / 48dp (Android); destructive actions
  require confirmation; forms validate inline, never on submit only.

## Pattern library (compose, don't invent)
For common flows, start from proven patterns before improvising: onboarding,
auth (login/signup/reset), list→detail, search+filter, checkout/payment,
settings/profile, empty/error/offline states. Good public pattern
references: Mobbin (mobbin.com), Page Flows (pageflows.com),
pttrns.com. Extract the STRUCTURE (steps, hierarchy, states), never copy
visuals or branding.

## Optional: Stitch (stitch.withgoogle) via MCP
When a Stitch MCP server is available in the runtime, the designer MAY use it
to generate high-fidelity mobile screen designs from the screen specs —
especially effective for Flutter and React Native layouts. Rules:
- Input: the screen spec + style guide adjectives + tokens (colors/type) —
  never a bare prompt.
- Output handling: extract layout structure, spacing, and component
  composition into `design/screens/<screen>.md` (annotated "Stitch-assisted"),
  and store exported assets under `design/assets/stitch/`.
- Stitch designs are a STARTING POINT: verify against the navigation matrix,
  WCAG floor, and anti-bland rules before handing to frontend agents.
- Absence of the MCP server is NOT a blocker — the spec-first workflow above
  is the default and sufficient path. Record which path was used in the
  worklog.
