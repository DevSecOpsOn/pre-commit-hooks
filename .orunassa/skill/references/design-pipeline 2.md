# Design pipeline — Stitch DESIGN.md → MASTER.md → ui-ux-pro-max per stack

Imported and adapted from **nextlevelbuilder/ui-ux-pro-max-skill** (MIT,
bundled at `vendor/ui-ux-pro-max/` — engine + catalogs, Python 3 stdlib
only, no network). Binding rule from the skill owner:

> **Stitch's DESIGN.md colors and typography must ALWAYS feed ui-ux-pro-max's
> MASTER.md; then ui-ux-pro-max handles the platform-specific generation
> across Web, React Native, and Flutter** — so the Flutter app gets the exact
> same UX polish as the React layers.

## The pipeline (binding)

1. **MASTER.md is mandatory.** The Wave-1 UI/UX designer writes
   `design/MASTER.md` before any frontend spawns. It is the single design
   source for every platform.
2. **Source precedence (always):**
   - If the project has a Stitch **`DESIGN.md`** (user-supplied or generated
     via Stitch MCP): extract its **colors and typography verbatim** into
     `design/MASTER.md` — never re-derive or "improve" them. Stitch wins.
   - Otherwise: derive `design/MASTER.md` from the frozen
     `design/tokens.json` (seed color + type scale from the contract freeze).
   - Either way, record the source in the file's header
     (`source: stitch DESIGN.md <path>` or `source: design/tokens.json`).
3. **MASTER.md minimum contents:** palette (primary/secondary/accent/
   background/foreground/muted/border + on-colors, hex values), font pairing
   (heading + body, with weights), spacing scale, radii, dark-mode variants
   when required by the spec, and the style keywords (e.g. "vibrant,
   block-based, playful").
4. **ui-ux-pro-max does the platform translation.** Frontend agents do NOT
   hand-port styles. Each one queries the bundled engine with ITS stack and
   applies the returned guidance on top of MASTER.md values:

   ```bash
   # system-wide direction check (Wave-1 designer, once)
   python3 vendor/ui-ux-pro-max/scripts/search.py "<style keywords>" --design-system
   # per-platform implementation rules (Wave-2 frontends)
   python3 vendor/ui-ux-pro-max/scripts/search.py "<concern>" --stack flutter        # Flutter app
   python3 vendor/ui-ux-pro-max/scripts/search.py "<concern>" --stack react-native   # RN app
   python3 vendor/ui-ux-pro-max/scripts/search.py "<concern>" --stack react          # React web
   python3 vendor/ui-ux-pro-max/scripts/search.py "<concern>" --stack html-tailwind  # Tailwind layers
   ```

   Available stacks: react, nextjs, vue, svelte, astro, swiftui,
   react-native, flutter, nuxtjs, nuxt-ui, html-tailwind, shadcn,
   jetpack-compose, threejs, angular, laravel, javafx, wpf, winui, avalonia,
   uno, uwp. Domains: style, color, chart, landing, product, ux, typography,
   icons, gsap, react, web, google-fonts.

## Token-efficiency rules (binding)

- **Query the CLI; never read the CSV/JSON catalogs** (`vendor/ui-ux-pro-max/data/`)
  into context. One targeted query per concern, 2–5 meaningful terms.
- Retry once with a narrower query or explicit domain/stack on empty or
  off-topic results; if it still misses, say so and use labeled general
  guidance — never persist unverified output.
- The engine is stdlib-only and offline: if `python3` is missing, STOP and
  tell the user — never install anything yourself.

## Consistency contract

- MASTER.md values are binding on every platform; stack guidance from
  ui-ux-pro-max adapts HOW they are expressed (dp vs px, elevation vs shadow,
  SafeArea vs viewport), never WHAT the values are.
- A platform that deviates from MASTER.md colors/typography without an ADR
  fails the visual review gate (§4).
- RTL: add `--rtl` to style/product searches when the spec includes RTL
  locales; respect the returned `rtl_level`.
- Charts, icons, motion, and UX guidelines come from the same engine
  (`--domain chart|icons|ux|gsap`) so all platforms share one design
  vocabulary.

## Attribution

`vendor/ui-ux-pro-max/` is vendored from
github.com/nextlevelbuilder/ui-ux-pro-max-skill (MIT license, kept at
`vendor/ui-ux-pro-max/LICENSE`). Do not modify the catalogs; report upstream
issues instead of patching data.
