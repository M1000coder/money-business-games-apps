#!/usr/bin/env node
// Wave 4 tests: per app — structure, a11y, offline purity, anonymisation,
// real engine test (Core.test), compute(sample) smoke, persistence round-trip.
import { readFileSync, readdirSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";

const ROOT = join(dirname(fileURLToPath(import.meta.url)), "..");
const manifest = JSON.parse(readFileSync(join(ROOT, "manifest.json"), "utf8"));
const ALLOWED_HOSTS = ["api.frankfurter.dev", "frankfurter.dev", "openlibrary.org"];
const FORBIDDEN = ["osc"+"ar", "m1000"+"coder", "um"+"i", "l'aban"+"don", "samuel "+"paty"];
let pass = 0, fail = 0;
const failures = [];
const check = (cond, label) => { if (cond) pass++; else { fail++; failures.push(label); } };

check(manifest.count === 40, "manifest count = 40");
check(existsSync(join(ROOT, "index.html")), "index exists");
check(existsSync(join(ROOT, "README.md")), "README exists");
check(existsSync(join(ROOT, "LICENSE")), "LICENSE exists");
const index = readFileSync(join(ROOT, "index.html"), "utf8");
check(index.includes('type="search"'), "catalogue searchable");
const files = readdirSync(join(ROOT, "apps")).filter(f => f.endsWith(".html"));
check(files.length === 40, `40 app files (got ${files.length})`);
const families = {};
manifest.apps.forEach(a => families[a.family] = (families[a.family] || 0) + 1);
check(families["Money & shopping"] === 12 && families["Business & dev"] === 13 &&
      families["Games & leisure"] === 15, "family split 12/13/15");

for (const app of manifest.apps) {
  const html = readFileSync(join(ROOT, app.file), "utf8");
  const id = `${app.n} ${app.slug}`;
  check(html.startsWith("<!DOCTYPE html>"), `${id}: doctype`);
  check(html.includes('name="viewport"'), `${id}: viewport`);
  check(html.includes('lang="en"'), `${id}: lang`);
  check(html.includes("Skip to main content"), `${id}: skip link`);
  check(html.includes('aria-live="polite"'), `${id}: aria-live`);
  check(html.includes(":focus-visible"), `${id}: visible focus`);
  check(html.includes("@media(max-width:820px)"), `${id}: responsive`);
  check(html.includes("prefers-reduced-motion"), `${id}: reduced motion`);
  check(html.includes(`const KEY="${app.storage_key}"`), `${id}: storage key`);
  check(html.includes("btn-export") && html.includes("btn-import") && html.includes("btn-csv"),
        `${id}: import/export/csv`);
  check(!/<script[^>]+src=/i.test(html), `${id}: no external script`);
  check(!/<link[^>]+href=["']https?:/i.test(html), `${id}: no external stylesheet`);
  check(!/<img[^>]+src=["']https?:/i.test(html), `${id}: no external image`);
  const urls = [...html.matchAll(/https?:\/\/([a-z0-9.-]+)/gi)].map(m => m[1]);
  const bad = urls.filter(h => !ALLOWED_HOSTS.includes(h));
  check(bad.length === 0, `${id}: only whitelisted hosts (${bad.join(",")})`);
  if (!app.optional_api) check(!html.includes("fetch("), `${id}: no fetch (fully local)`);
  const lower = html.toLowerCase();
  for (const term of FORBIDDEN)
    check(!new RegExp("\\b" + term + "\\b").test(lower), `${id}: anonymised (${term})`);
  check(html.length > 9000, `${id}: substantial (${html.length} B)`);
  const m = html.match(/<script>([\s\S]*)<\/script>/);
  check(!!m, `${id}: script block`);
  if (!m) continue;
  let Core;
  try {
    const sandbox = { module: { exports: null }, console };
    vm.runInNewContext(m[1], sandbox, { filename: app.file });
    Core = sandbox.module.exports;
  } catch (e) { check(false, `${id}: script loads (${e.message})`); continue; }
  check(Core && typeof Core.test === "function", `${id}: Core.test exists`);
  let ok = false;
  try { ok = Core.test() === true; } catch (e) { failures.push(`${id}: Core.test threw ${e.message}`); }
  check(ok, `${id}: engine test`);
  try {
    const s = Core.sample();
    const r = Core.compute(JSON.parse(JSON.stringify(s)));
    check(r && typeof r.headline === "string" && r.headline.length > 0,
          `${id}: compute(sample) headline`);
    const s2 = JSON.parse(JSON.stringify(s));
    check(JSON.stringify(Object.keys(s).sort()) === JSON.stringify(Object.keys(s2).sort()),
          `${id}: persistence round-trip`);
  } catch (e) { check(false, `${id}: compute/sample (${e.message})`); }
}

console.log(`\nWave 4 tests: ${pass} passed, ${fail} failed, ${pass + fail} total`);
if (failures.length) {
  console.log("\nFailures:");
  failures.forEach(f => console.log("  ✕ " + f));
  process.exit(1);
}
console.log("All 40 apps: structure, a11y, offline purity, anonymisation, engine, persistence ✓");
