import { execFileSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const dist = join(root, "dist");

const staticFiles = [
  "index.html",
  "404.html",
  "robots.txt",
  "sitemap.xml",
  "site.webmanifest",
  ".nojekyll",
  "assets/app.js",
  "assets/i18n.js",
  "assets/icon.svg"
];

rmSync(dist, { recursive: true, force: true });
mkdirSync(join(dist, "assets"), { recursive: true });

const tailwind = join(root, "node_modules", ".bin", "tailwindcss");
if (!existsSync(tailwind)) {
  console.error("tailwindcss is missing. Run `npm ci` inside site/ first.");
  process.exit(1);
}

execFileSync(
  tailwind,
  ["-i", join(root, "input.css"), "-o", join(dist, "assets", "app.css"), "--minify"],
  { cwd: root, stdio: "inherit" }
);

for (const file of staticFiles) {
  const source = join(root, file);
  if (!existsSync(source)) {
    console.error(`Missing required file: site/${file}`);
    process.exit(1);
  }
  const target = join(dist, file);
  mkdirSync(dirname(target), { recursive: true });
  cpSync(source, target);
}

const required = [
  "index.html",
  "404.html",
  "assets/app.css",
  "assets/app.js",
  "assets/i18n.js",
  "assets/icon.svg",
  "robots.txt",
  "sitemap.xml",
  "site.webmanifest",
  ".nojekyll"
];

for (const file of required) {
  const target = join(dist, file);
  const isEmptyAllowed = file === ".nojekyll";
  if (!existsSync(target) || (!isEmptyAllowed && statSync(target).size === 0)) {
    console.error(`Build artifact is missing or empty: dist/${file}`);
    process.exit(1);
  }
}

const html = readFileSync(join(dist, "index.html"), "utf8") + readFileSync(join(dist, "404.html"), "utf8");
const forbidden = ["cdn.tailwindcss.com", "fonts.googleapis.com/css2?family=Material", "material-symbols", "unpkg.com", "cdn.jsdelivr.net"];
const found = forbidden.filter((needle) => html.includes(needle));
if (found.length > 0) {
  console.error(`Build must be self-hosted, but found: ${found.join(", ")}`);
  process.exit(1);
}

const cssSize = statSync(join(dist, "assets", "app.css")).size;
const htmlSize = statSync(join(dist, "index.html")).size;
console.log(`Built site/dist — index.html ${(htmlSize / 1024).toFixed(1)} KB, app.css ${(cssSize / 1024).toFixed(1)} KB`);
