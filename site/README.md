# pre-commit-hooks landing page

Static, multilingual landing page for `DevSecOpsOn/pre-commit-hooks`. It is built with Tailwind CSS 3 and vanilla JavaScript; the production artifact has no CDN runtime and no client framework.

## Commands

```shell
npm ci
npm run build   # compiles Tailwind and writes dist/
npm run check   # validates anchors, locales, cards and self-hosted assets
npm run preview # builds and serves dist/ on :4173
```

## Editing copy

English strings live directly in `index.html` and double as the fallback. Portuguese, German and Spanish dictionaries live in `assets/i18n.js`; every translatable node uses a `data-i18n`, `data-i18n-aria`, `data-i18n-placeholder` or `data-i18n-title` attribute.

`npm run check` fails when:

- an in-page anchor has no matching `id`;
- a locale dictionary is missing a key used in the HTML or contains an orphaned key;
- the 404 page loses its absolute `/pre-commit-hooks/` asset paths;
- a CDN runtime sneaks back in;
- the hook catalog no longer renders nine cards.

## Visual language

Terminal Sentinel: phosphor green on near-black, JetBrains Mono for command surfaces, Inter for prose, hairline borders, scanlines, decrypt/glitch headline motion, typing terminal, bruteforce attempt console and matrix rain. Motion respects `prefers-reduced-motion`.

## Deployment

`.github/workflows/pages.yml` builds this directory and publishes `dist/` through GitHub Actions Pages. See `../docs/ci.md`.
