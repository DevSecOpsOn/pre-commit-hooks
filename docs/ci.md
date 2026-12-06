# CI and the Pages site

## Workflows

| Workflow | File | Trigger | What it does |
| --- | --- | --- | --- |
| CI | `.github/workflows/ci.yml` | Push/PR to `master` or `main`, weekly, manual | Lints workflows, validates both hook manifests, builds the site, runs ShellCheck, scans for secrets and IaC misconfigurations |
| Pages | `.github/workflows/pages.yml` | Push touching `site/**`, manual | Builds `site/dist`, asserts the artifact is self-contained, deploys to GitHub Pages |

Both workflows use least-privilege permissions. The Pages workflow needs **Settings → Pages → Build and deployment → Source: GitHub Actions** enabled once in the repository.

The published URL is <https://devsecopson.github.io/pre-commit-hooks/>.

## Site structure

```text
site/
├── index.html            # English markup; other locales are applied at runtime
├── 404.html              # GitHub Pages 404 (absolute /pre-commit-hooks/ asset paths)
├── build.mjs             # compiles Tailwind and copies the static artifact into dist/
├── check.mjs             # validates anchors, locales, hook cards and self-hosted assets
├── input.css             # Tailwind layers, terminal/scanline/glitch/bruteforce styles
├── tailwind.config.js    # Terminal Sentinel palette and typography
├── assets/
│   ├── app.js            # language switch, reveal/decrypt, filters, copy, tabs, matrix rain
│   └── i18n.js           # pt-BR, de and es dictionaries (English is the HTML fallback)
└── dist/                 # generated, git-ignored
```

The design source is the Stitch project **pre-commit-hooks — Terminal Sentinel** (project `15088473325427807273`, design system `assets/1809828202865633092`). Phosphor `#00ff9c` on near-black `#05070a`, JetBrains Mono for terminal copy, Inter for body text.

## Local development

```shell
cd site
npm ci
npm run build
npm run check
python3 -m http.server 4173 -d dist
```

Open <http://127.0.0.1:4173/>. To test the 404 page with its real asset paths, serve `dist/` from a directory named `pre-commit-hooks/`.

## Languages

English is the default. The switcher persists the choice in `localStorage` (`pch.lang`) and accepts `?lang=pt-BR`, `?lang=de` or `?lang=es` for shareable links.

To add a locale:

1. Add `{ code, label, htmlLang }` to `SITE_I18N.locales` in `site/assets/i18n.js`.
2. Add the dictionary with every key used by `data-i18n*` attributes.
3. Add a `data-lang` button to the desktop and mobile switchers in `site/index.html`.
4. Run `npm run check`; it fails on missing or orphaned keys.

## CI notes

- `yamllint -d relaxed` checks the two hook manifests and `docker-compose.yml` without reformatting existing content.
- ShellCheck runs with `--severity=error` because the hook scripts carry pre-existing style warnings.
- Trivy skips intentional insecure fixtures: `tests/fixtures`, `local-test-case` and `hooks/pluto/test`.
- Gitleaks uses `.gitleaks.toml` to allow-list those fixtures plus generated site output and `.stitch/` design exports.

## Updating the site

Any push that changes `site/**` or `.github/workflows/pages.yml` rebuilds and redeploys Pages. Pull requests run the same build and checks without deploying.
