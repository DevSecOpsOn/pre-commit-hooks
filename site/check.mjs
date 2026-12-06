import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const dist = join(root, "dist");

const read = (file) => readFileSync(join(dist, file), "utf8");
const index = read("index.html");
const notFound = read("404.html");

const fail = (message) => {
  console.error(`check failed: ${message}`);
  process.exitCode = 1;
};

/* Every in-page anchor must resolve to a real id. */
const ids = new Set([...index.matchAll(/\sid="([^"]+)"/g)].map((match) => match[1]));
for (const [, href] of index.matchAll(/href="#([^"]+)"/g)) {
  if (!ids.has(href)) fail(`missing anchor target #${href}`);
}

/* The 404 page is served from arbitrary paths, so its assets must be absolute. */
if (!notFound.includes("/pre-commit-hooks/assets/app.css")) {
  fail("404.html must reference /pre-commit-hooks/assets/app.css");
}

/* No runtime JavaScript may come from a CDN. */
for (const [name, html] of [["index.html", index], ["404.html", notFound]]) {
  if (/<script[^>]+src="https?:/.test(html)) {
    fail(`${name} loads a remote script`);
  }
  if (/cdn\.tailwindcss\.com|unpkg\.com|cdn\.jsdelivr\.net/.test(html)) {
    fail(`${name} still references a CDN runtime`);
  }
}

/* Load the locale dictionaries the same way the browser does. */
const sandbox = {};
new Function("window", read("assets/i18n.js"))(sandbox);
const i18n = sandbox.SITE_I18N;
if (!i18n || !Array.isArray(i18n.locales)) fail("assets/i18n.js does not export SITE_I18N");

const requiredLocales = ["en", "pt-BR", "de", "es"];
const localeCodes = (i18n?.locales || []).map((locale) => locale.code);
for (const locale of requiredLocales) {
  if (!localeCodes.includes(locale)) fail(`missing locale ${locale}`);
}

const keys = new Set();
for (const match of index.matchAll(/data-i18n(?:-aria|-placeholder|-title)?="([^"]+)"/g)) {
  keys.add(match[1]);
}
for (const locale of ["pt-BR", "de", "es"]) {
  const dict = i18n?.[locale] || {};
  const missing = [...keys].filter((key) => !(key in dict));
  if (missing.length > 0) fail(`${locale} is missing: ${missing.join(", ")}`);
}

/* Fail if a dictionary key was orphaned by an HTML edit. */
const htmlKeys = new Set([...keys]);
for (const locale of ["pt-BR", "de", "es"]) {
  const dict = i18n?.[locale] || {};
  const orphaned = Object.keys(dict).filter((key) => !htmlKeys.has(key) && !key.startsWith("meta."));
  if (orphaned.length > 0) fail(`${locale} has unused keys: ${orphaned.join(", ")}`);
}

if (!index.includes("data-lang=\"pt-BR\"") || !index.includes("data-lang=\"de\"") || !index.includes("data-lang=\"es\"")) {
  fail("language switcher is missing a locale button");
}

const cards = [...index.matchAll(/data-hook\b/g)].length;
if (cards !== 9) fail(`expected 9 hook cards, found ${cards}`);

if (process.exitCode) process.exit(process.exitCode);
console.log(`checks passed — ${keys.size} translation keys, ${cards} hook cards, ${requiredLocales.length} locales`);
